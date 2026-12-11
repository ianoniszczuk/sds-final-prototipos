package ss.hormigas;

import java.io.BufferedWriter;
import java.io.FileWriter;
import java.io.IOException;
import java.io.PrintWriter;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Locale;
import java.util.SplittableRandom;

/**
 * Colonia de hormigas off-lattice con feromonas puntuales.
 *
 * Paso temporal fijo dt. En cada paso, para cada hormiga y con el estado en t:
 * 1. cada τ deposita una marca (R a la ida, φ con la calidad de su fuente a la vuelta);
 * 2. si está a menos del radio de visión de su destino, llega: en la fuente carga y da media
 *    vuelta; en el hormiguero entrega, sortea de nuevo e/E y sale según la regla de salida;
 * 3. si su tramo duró más que la autonomía, vuelve en línea recta al hormiguero;
 * 4. calcula θ(t+dt): ruido U[−α, α] si es exploradora a la ida o si no ve marcas, ángulo de K
 *    si sigue un rastro;
 * 5. avanza r(t+dt) = r(t) + v (cos θ(t), sen θ(t)) dt y rebota en las paredes.
 *
 * El motor no calcula observables: escribe el estado de las hormigas cada dt2, las marcas
 * vivas cada dtFeromonas (si se pide) y un registro de eventos (salidas, llegadas a fuente,
 * entregas, abandonos) con su instante.
 */
public final class Simulacion {
    static final int IDA = 0, VUELTA = 1, REGRESO = 2;

    private final Parametros p;
    private final SplittableRandom azar;
    private final int n;
    private final double[] x, y, th;
    private final boolean[] exploradora;
    private final int[] modo, carga;
    private final double[] inicioTramo;
    private final double[][] fuentes;   // {x, y} de F1 y F2 (F2 ausente en el control)
    private final Feromonas retorno, fuente;
    private final double cosSemi, tRef, mitad;
    private final double[] tablaExp;
    private final double[] alcanceFuente;   // alcance de la emisión de cada fuente (0 si no emiten)
    private final double alcanceNido;
    private final double pasoTabla, rCerca;
    // Validación de la suma agregada (-Dhormigas.validar=true): calcula K de las dos formas y compara.
    private final boolean validar = Boolean.getBoolean("hormigas.validar");
    private long valN, valDistinta;
    private double valSuma, valMax;

    public Simulacion(Parametros p) {
        this.p = p;
        this.azar = new SplittableRandom(p.semilla);
        this.n = p.n;
        x = new double[n]; y = new double[n]; th = new double[n];
        exploradora = new boolean[n];
        modo = new int[n]; carga = new int[n];
        inicioTramo = new double[n];
        double d = p.distancia;
        double d1 = Double.isNaN(p.distancia1) ? d : p.distancia1;
        switch (p.disposicion) {
            case "A" -> fuentes = new double[][]{{d1, 0}, {0, d}};
            case "B" -> fuentes = new double[][]{{-d1, 0}, {d, 0}};
            case "U" -> fuentes = new double[][]{{d, 0}};
            default -> throw new IllegalArgumentException("Disposición desconocida: " + p.disposicion);
        }
        retorno = new Feromonas(p.lado, p.celda);
        fuente = new Feromonas(p.lado, p.celda);
        cosSemi = Math.cos(Math.toRadians(p.aperturaGrados / 2));
        mitad = p.lado / 2;
        tRef = p.tSim / 2;
        alcanceFuente = new double[fuentes.length];
        for (int f = 0; f < fuentes.length; f++) alcanceFuente[f] = alcanceEmision(p.q(f + 1));
        alcanceNido = alcanceEmision(1.0);
        if (p.lambda * tRef > 600) throw new IllegalArgumentException("λ·T_sim/2 demasiado grande para los pesos");
        rCerca = p.olfatoExacto || p.alcanceOlfato <= p.radioVision ? Double.POSITIVE_INFINITY : p.radioVision;
        int bins = 4096;
        pasoTabla = p.alcanceOlfato / bins;
        tablaExp = new double[bins + 2];
        for (int i = 0; i < tablaExp.length; i++) tablaExp[i] = Math.exp(-p.lambdaTilde * (i + 0.5) * pasoTabla);
    }

    public void correr() throws IOException {
        Path dir = Path.of(p.salida);
        Files.createDirectories(dir);
        try (PrintWriter w = new PrintWriter(new FileWriter(dir.resolve("estatico.txt").toFile()))) {
            p.escribir(w);
            for (int i = 0; i < fuentes.length; i++)
                w.printf(Locale.ROOT, "fuente %d %.4f %.4f %s%n", i + 1, fuentes[i][0], fuentes[i][1], Parametros.fmt(p.q(i + 1)));
            w.printf(Locale.ROOT, "celdas_por_lado %d%nlado_celda %.6f%n", retorno.celdasPorLado(), retorno.ladoCelda());
        }
        long t0 = System.nanoTime();
        int maxMarcas = 0;
        try (PrintWriter ev = new PrintWriter(new BufferedWriter(new FileWriter(dir.resolve("eventos.txt").toFile()), 1 << 16));
             PrintWriter es = new PrintWriter(new BufferedWriter(new FileWriter(dir.resolve("estados.txt").toFile()), 1 << 16));
             PrintWriter fe = p.dtFeromonas > 0
                     ? new PrintWriter(new BufferedWriter(new FileWriter(dir.resolve("feromonas.txt").toFile()), 1 << 20))
                     : null) {
            ev.println("# t evento hormiga dato   (S: sale, dato e/E; F: llega a la fuente dato; "
                    + "E: entrega de la fuente dato; A: abandona por autonomía, dato tramo; V: vuelve sin comida)");
            for (int i = 0; i < n; i++) {
                th[i] = -Math.PI + 2 * Math.PI * azar.nextDouble();
                salir(i, 0.0, ev);
            }
            long pasos = Math.round(p.tSim / p.dt);
            long cadaEstado = Math.max(1, Math.round(p.dt2 / p.dt));
            long cadaFeromonas = p.dtFeromonas > 0 ? Math.max(1, Math.round(p.dtFeromonas / p.dt)) : 0;
            long cadaDeposito = Math.max(1, Math.round(p.tau / p.dt));
            long cadaLimpieza = Math.max(1, Math.round(10.0 / p.dt));
            double[] k = new double[2];
            double[] nuevo = new double[n];
            for (long paso = 0; paso <= pasos; paso++) {
                double t = paso * p.dt;
                if (paso % cadaLimpieza == 0) {
                    retorno.limpiar(t);
                    fuente.limpiar(t);
                }
                if (paso % cadaDeposito == 0) depositar(t);
                if (paso % cadaEstado == 0) escribirEstado(es, t);
                if (cadaFeromonas > 0 && paso % cadaFeromonas == 0) {
                    fe.printf(Locale.ROOT, "%.4f %d %d%n", t, retorno.contarVivas(t), fuente.contarVivas(t));
                    retorno.escribir(fe, t, "R");
                    fuente.escribir(fe, t, "F");
                }
                int vivas = retorno.vivas() + fuente.vivas();
                if (vivas > maxMarcas) maxMarcas = vivas;
                if (paso == pasos) break;
                for (int i = 0; i < n; i++) {
                    llegadas(i, t, ev);
                    nuevo[i] = direccion(i, t, k);
                }
                for (int i = 0; i < n; i++) {
                    x[i] += p.v * Math.cos(th[i]) * p.dt;
                    y[i] += p.v * Math.sin(th[i]) * p.dt;
                    th[i] = nuevo[i];
                    rebotar(i);
                }
            }
        }
        long ms = (System.nanoTime() - t0) / 1_000_000;
        try (PrintWriter w = new PrintWriter(new FileWriter(dir.resolve("resumen.txt").toFile()))) {
            w.printf(Locale.ROOT, "walltime_ms %d%nmarcas_max %d%nmarcas_final %d%n", ms, maxMarcas,
                    retorno.contarVivas(p.tSim) + fuente.contarVivas(p.tSim));
            if (validar) w.printf(Locale.ROOT, "validacion_sumas %d%nvalidacion_distinta_presencia %d%n"
                    + "validacion_dif_media_rad %.6f%nvalidacion_dif_max_rad %.6f%n", valN, valDistinta,
                    valN > 0 ? valSuma / valN : 0, valMax);
        }
    }

    private void salir(int i, double t, PrintWriter ev) {
        exploradora[i] = azar.nextDouble() < p.pe;
        modo[i] = IDA;
        carga[i] = 0;
        inicioTramo[i] = t;
        ev.printf(Locale.ROOT, "%.2f S %d %s%n", t, i, exploradora[i] ? "e" : "E");
    }

    private void depositar(double t) {
        for (int i = 0; i < n; i++) {
            if (modo[i] == IDA) agregar(retorno, i, 1.0, t);
            else if (modo[i] == VUELTA) agregar(fuente, i, p.q(carga[i]), t);
        }
    }

    /**
     * Marca con I_F(t) = I0·q·e^(−λ·(t − t0)). Por defecto t0 es el instante del depósito
     * (consigna). Con --t0-marca tramo, t0 es el instante en que la hormiga empezó el tramo
     * (variante probada, ver docs/DECISIONES.md). Si ya nace bajo el corte, no se deposita.
     */
    private void agregar(Feromonas f, int i, double q, double t) {
        double t0 = p.t0Deposito ? t : inicioTramo[i];
        double muerte = t0 + Math.log(q / p.corte) / p.lambda;
        if (muerte <= t) return;
        double peso = q * Math.exp(p.lambda * (t0 - tRef));
        f.depositar(x[i], y[i], q, peso, t0, muerte);
    }

    private void llegadas(int i, double t, PrintWriter ev) {
        double hx = Math.cos(th[i]), hy = Math.sin(th[i]);
        if (modo[i] == IDA) {
            for (int f = 0; f < fuentes.length; f++) {
                if (ve(i, hx, hy, fuentes[f][0], fuentes[f][1])) {
                    carga[i] = f + 1;
                    modo[i] = VUELTA;
                    inicioTramo[i] = t;
                    th[i] += Math.PI;
                    ev.printf(Locale.ROOT, "%.2f F %d %d%n", t, i, f + 1);
                    return;
                }
            }
        } else if (ve(i, hx, hy, 0, 0)) {
            if (carga[i] > 0) {
                ev.printf(Locale.ROOT, "%.2f E %d %d%n", t, i, carga[i]);
                if (p.entregaAzar) th[i] = -Math.PI + 2 * Math.PI * azar.nextDouble();
                else th[i] += Math.PI;
            } else {
                ev.printf(Locale.ROOT, "%.2f V %d 0%n", t, i);
                th[i] = salidaSinComida(th[i]);
            }
            salir(i, t, ev);
            if (p.salidaK) salirHaciaK(i, t);
            return;
        }
        if (modo[i] != REGRESO && t - inicioTramo[i] >= p.autonomia) {
            ev.printf(Locale.ROOT, "%.2f A %d %d%n", t, i, modo[i]);
            modo[i] = REGRESO;
        }
    }

    /** Si la hormiga detecta un punto (fuente u hormiguero): dentro del cono, o del círculo de radio de visión. */
    private boolean ve(int i, double hx, double hy, double px, double py) {
        if (p.llegadaCirculo) {
            double dx = px - x[i], dy = py - y[i];
            return dx * dx + dy * dy <= p.radioVision * p.radioVision;
        }
        return Geometria.enCono(x[i], y[i], hx, hy, px, py, p.radioVision, cosSemi);
    }

    /**
     * Regla de salida "k" (--salida-hormiguero k): la hormiga sale desde el centro del hormiguero.
     * La explotadora suma las marcas φ a menos de 2·r_v del centro, en todas las direcciones (el
     * hormiguero tiene radio r_v y desde su borde se ve r_v más), y sale hacia el ángulo de K con
     * ruido U[−α, α]. La exploradora, o la explotadora sin marcas a la vista, sale al azar.
     */
    private void salirHaciaK(int i, double t) {
        x[i] = 0;
        y[i] = 0;
        double[] k = new double[2];
        if (!exploradora[i] && fuente.sumarCirculo(0, 0, 2 * p.radioVision, p.lambdaTilde, t, k)
                && (k[0] != 0 || k[1] != 0)) {
            th[i] = ruido(Math.atan2(k[1], k[0]));
        } else {
            th[i] = -Math.PI + 2 * Math.PI * azar.nextDouble();
        }
    }

    private double salidaSinComida(double angulo) {
        return p.salidaAzar ? -Math.PI + 2 * Math.PI * azar.nextDouble() : angulo + Math.PI;
    }

    /**
     * Alcance de una emisión de calidad q: el dado, o la distancia a la que q·M·e^(−λ̃·d) = 1. Si el
     * olfato llega más lejos que el radio de visión, el criterio es el mismo que para una marca: la
     * emisión cuenta hasta donde pesa lo que una marca fresca de calidad 1 en el borde del olfato.
     */
    private double alcanceEmision(double q) {
        if (p.emision <= 0) return 0;
        if (!Double.isNaN(p.radioEmision)) return p.radioEmision;
        if (p.lambdaTilde <= 0) throw new IllegalArgumentException("Con λ̃ = 0 hay que dar --radio-emision");
        double propio = Math.log(q * p.emision) / p.lambdaTilde;
        return p.alcanceOlfato > p.radioVision ? p.alcanceOlfato + propio : Math.max(p.radioVision, propio);
    }

    /**
     * Suma a K la emisión de un punto fijo (fuente u hormiguero) de calidad q si está dentro de la
     * apertura del cono y a menos de su alcance. La emisión no decae: I = I0·q·M. Se multiplica
     * por e^(λ·(t − tRef)) para que quede en las mismas unidades que los pesos de las marcas.
     */
    private boolean sumarEmision(int i, double hx, double hy, double px, double py, double q, double alcance,
                                 double t, double[] k) {
        double dx = px - x[i], dy = py - y[i];
        double d2 = dx * dx + dy * dy;
        if (d2 > alcance * alcance || d2 == 0) return false;
        double d = Math.sqrt(d2);
        if (dx * hx + dy * hy < d * cosSemi) return false;
        double f = q * p.emision * Math.exp(p.lambda * (t - tRef) - p.lambdaTilde * d) / d;
        k[0] += f * dx;
        k[1] += f * dy;
        return true;
    }

    private boolean sumarFuentes(int i, double hx, double hy, double t, double[] k) {
        boolean alguna = false;
        for (int f = 0; f < fuentes.length; f++)
            alguna |= sumarEmision(i, hx, hy, fuentes[f][0], fuentes[f][1], p.q(f + 1), alcanceFuente[f], t, k);
        return alguna;
    }

    private double direccion(int i, double t, double[] k) {
        if (modo[i] == REGRESO) return Math.atan2(-y[i], -x[i]);
        double hx = Math.cos(th[i]), hy = Math.sin(th[i]);
        if (modo[i] == IDA && exploradora[i]) {
            // La exploradora ignora las marcas de las hormigas, pero no la emisión de una fuente.
            if (p.emision > 0) {
                k[0] = 0;
                k[1] = 0;
                if (sumarFuentes(i, hx, hy, t, k)) return Math.atan2(k[1], k[0]);
            }
            return ruido(th[i]);
        }
        Feromonas f = modo[i] == IDA ? fuente : retorno;
        if (validar) {
            boolean ex = f.sumar(x[i], y[i], hx, hy, p.alcanceOlfato, cosSemi, tablaExp, pasoTabla, t, Double.POSITIVE_INFINITY, k);
            double ax = k[0], ay = k[1];
            boolean ag = f.sumar(x[i], y[i], hx, hy, p.alcanceOlfato, cosSemi, tablaExp, pasoTabla, t, rCerca, k);
            if (ex != ag) valDistinta++;
            else if (ex) {
                double dif = Math.abs(Math.atan2(ax * k[1] - ay * k[0], ax * k[0] + ay * k[1]));
                valN++; valSuma += dif; if (dif > valMax) valMax = dif;
            }
        }
        boolean alguna = f.sumar(x[i], y[i], hx, hy, p.alcanceOlfato, cosSemi, tablaExp, pasoTabla, t, rCerca, k);
        if (p.emision > 0) {
            alguna |= modo[i] == IDA ? sumarFuentes(i, hx, hy, t, k)
                    : sumarEmision(i, hx, hy, 0, 0, 1.0, alcanceNido, t, k);
        }
        if (alguna && (k[0] != 0 || k[1] != 0)) {
            double angulo = Math.atan2(k[1], k[0]);
            // Con eta = 0 no se sortea nada: la corrida es idéntica a la del motor sin esta opción.
            return p.eta > 0 ? angulo + p.eta * (2 * azar.nextDouble() - 1) : angulo;
        }
        return ruido(th[i]);
    }

    private double ruido(double angulo) {
        return angulo + p.alfa * (2 * azar.nextDouble() - 1);
    }

    private void rebotar(int i) {
        if (x[i] < -mitad) { x[i] = -2 * mitad - x[i]; th[i] = Math.PI - th[i]; }
        else if (x[i] > mitad) { x[i] = 2 * mitad - x[i]; th[i] = Math.PI - th[i]; }
        if (y[i] < -mitad) { y[i] = -2 * mitad - y[i]; th[i] = -th[i]; }
        else if (y[i] > mitad) { y[i] = 2 * mitad - y[i]; th[i] = -th[i]; }
        th[i] = Math.atan2(Math.sin(th[i]), Math.cos(th[i]));
    }

    private void escribirEstado(PrintWriter es, double t) {
        es.printf(Locale.ROOT, "%.4f %d%n", t, n);
        for (int i = 0; i < n; i++) {
            es.printf(Locale.ROOT, "%.3f %.3f %.4f %s %d %d%n", x[i], y[i],
                    Math.atan2(Math.sin(th[i]), Math.cos(th[i])), exploradora[i] ? "e" : "E", modo[i], carga[i]);
        }
    }
}

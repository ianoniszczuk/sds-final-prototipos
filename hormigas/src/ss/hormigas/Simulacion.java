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
 * 2. si ve su destino dentro del cono, llega (carga o entrega, media vuelta);
 * 3. si su tramo duró más que la autonomía, vuelve en línea recta al hormiguero;
 * 4. calcula θ(t+dt): ruido U[−α, α] si es exploradora a la ida, ángulo de K si sigue un rastro;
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
    private final boolean[] exploradora, quieta;
    private final int[] modo, carga;
    private final double[] inicioTramo;
    private final double[][] fuentes;   // {x, y} de F1 y F2 (F2 ausente en el control)
    private final Feromonas retorno, fuente;
    private final double cosSemi, tRef, mitad;
    private final double[] tablaExp;
    private final double pasoTabla;

    public Simulacion(Parametros p) {
        this.p = p;
        this.azar = new SplittableRandom(p.semilla);
        this.n = p.n;
        x = new double[n]; y = new double[n]; th = new double[n];
        exploradora = new boolean[n];
        quieta = new boolean[n];
        modo = new int[n]; carga = new int[n];
        inicioTramo = new double[n];
        double d = p.distancia;
        switch (p.disposicion) {
            case "A" -> fuentes = new double[][]{{d, 0}, {0, d}};
            case "B" -> fuentes = new double[][]{{-d, 0}, {d, 0}};
            case "U" -> fuentes = new double[][]{{d, 0}};
            default -> throw new IllegalArgumentException("Disposición desconocida: " + p.disposicion);
        }
        retorno = new Feromonas(p.lado, p.celda);
        fuente = new Feromonas(p.lado, p.celda);
        cosSemi = Math.cos(Math.toRadians(p.aperturaGrados / 2));
        mitad = p.lado / 2;
        tRef = p.tSim / 2;
        if (p.lambda * tRef > 600) throw new IllegalArgumentException("λ·T_sim/2 demasiado grande para los pesos");
        int bins = 4096;
        pasoTabla = p.radioVision / bins;
        tablaExp = new double[bins + 2];
        for (int i = 0; i < tablaExp.length; i++) tablaExp[i] = Math.exp(-p.lambdaTilde * (i + 0.5) * pasoTabla);
    }

    public void correr() throws IOException {
        Path dir = Path.of(p.salida);
        Files.createDirectories(dir);
        try (PrintWriter w = new PrintWriter(new FileWriter(dir.resolve("estatico.txt").toFile()))) {
            p.escribir(w);
            for (int i = 0; i < fuentes.length; i++)
                w.printf(Locale.ROOT, "fuente %d %.4f %.4f %s%n", i + 1, fuentes[i][0], fuentes[i][1], fmtQ(p.q(i + 1)));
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
                    if (!quieta[i]) {
                        x[i] += p.v * Math.cos(th[i]) * p.dt;
                        y[i] += p.v * Math.sin(th[i]) * p.dt;
                    }
                    th[i] = nuevo[i];
                    rebotar(i);
                }
            }
        }
        long ms = (System.nanoTime() - t0) / 1_000_000;
        try (PrintWriter w = new PrintWriter(new FileWriter(dir.resolve("resumen.txt").toFile()))) {
            w.printf(Locale.ROOT, "walltime_ms %d%nmarcas_max %d%nmarcas_final %d%n", ms, maxMarcas,
                    retorno.contarVivas(p.tSim) + fuente.contarVivas(p.tSim));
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
                th[i] += Math.PI;
            } else {
                ev.printf(Locale.ROOT, "%.2f V %d 0%n", t, i);
                th[i] = salidaSinComida(th[i]);
            }
            salir(i, t, ev);
            if (p.eleccionProporcional && !exploradora[i]) {
                double a = fuente.elegir(0, 0, 2 * p.radioVision, t, azar.nextDouble(), x[i], y[i]);
                if (!Double.isNaN(a)) th[i] = a;
            }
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

    private double salidaSinComida(double angulo) {
        return p.salidaAzar ? -Math.PI + 2 * Math.PI * azar.nextDouble() : angulo + Math.PI;
    }

    private double direccion(int i, double t, double[] k) {
        quieta[i] = false;
        if (modo[i] == REGRESO) return Math.atan2(-y[i], -x[i]);
        if (modo[i] == IDA && exploradora[i]) return ruido(th[i]);
        Feromonas f = modo[i] == IDA ? fuente : retorno;
        double hx = Math.cos(th[i]), hy = Math.sin(th[i]);
        if (f.sumar(x[i], y[i], hx, hy, p.radioVision, cosSemi, tablaExp, pasoTabla, t, k)
                && (k[0] != 0 || k[1] != 0)) {
            return Math.atan2(k[1], k[0]);
        }
        if (modo[i] == IDA && !p.sinMarcas.equals("azar")) {
            if (x[i] * x[i] + y[i] * y[i] <= p.radioVision * p.radioVision) {
                // En el hormiguero: no sale hasta ver un rastro; gira al azar para mirar otra dirección.
                quieta[i] = true;
                return -Math.PI + 2 * Math.PI * azar.nextDouble();
            }
            if (p.sinMarcas.equals("espera_vuelve")) {
                modo[i] = REGRESO;
                return Math.atan2(-y[i], -x[i]);
            }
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

    private static String fmtQ(double q) {
        return String.format(Locale.ROOT, "%.10g", q).replaceAll("\\.?0+(?=e|$)", "");
    }
}

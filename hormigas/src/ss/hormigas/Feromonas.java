package ss.hormigas;

import java.io.PrintWriter;
import java.util.Locale;

/**
 * Marcas puntuales de un tipo de feromona (R o φ), guardadas con el cell index method.
 *
 * Cada marca guarda su posición, su calidad q, el instante de depósito y el instante en que
 * se borra (cuando I/I0 = q·e^(−λ·edad) cae por debajo del corte). Para no evaluar una
 * exponencial temporal por marca, se guarda el peso w = q·e^(λ·(t_F − tRef)): la intensidad
 * es I_F(t) = I0·w·e^(−λ·(t − tRef)), y el factor e^(−λ·(t − tRef)) es común a todas las
 * marcas de una misma suma, así que no cambia la dirección de K.
 */
public final class Feromonas {
    private final double minimo;   // esquina inferior del recinto (−L/2)
    private final double lado;     // lado de una celda
    private final int m;           // celdas por lado
    private final Celda[] celdas;
    private int vivas;

    public Feromonas(double ladoRecinto, double ladoMinimoCelda) {
        this.minimo = -ladoRecinto / 2;
        this.m = Math.max(1, (int) Math.floor(ladoRecinto / ladoMinimoCelda));
        this.lado = ladoRecinto / m;
        this.celdas = new Celda[m * m];
        for (int i = 0; i < celdas.length; i++) celdas[i] = new Celda();
    }

    public int celdasPorLado() { return m; }
    public double ladoCelda() { return lado; }
    public int vivas() { return vivas; }

    private int indice(double c) {
        int i = (int) Math.floor((c - minimo) / lado);
        return i < 0 ? 0 : (i >= m ? m - 1 : i);
    }

    public void depositar(double x, double y, double q, double peso, double tDeposito, double tMuerte) {
        celdas[indice(y) * m + indice(x)].agregar((float) x, (float) y, (float) q, peso, (float) tDeposito, tMuerte);
        vivas++;
    }

    /** Borra todas las marcas vencidas (barrido completo de la grilla). */
    public void limpiar(double t) {
        for (Celda c : celdas) vivas -= c.compactar(t);
    }

    /**
     * Suma vectorial K de las marcas dentro del cono de visión de una hormiga en (x, y) que
     * mira en la dirección (hx, hy) (vector unitario). Recorre solo las celdas que tocan el
     * rectángulo que contiene al cono. Devuelve false si no hay ninguna marca en el cono.
     */
    public boolean sumar(double x, double y, double hx, double hy, double radio, double cosSemi,
                         double[] tablaExp, double pasoTabla, double t, double rCerca, double[] k) {
        double[] caja = Geometria.cajaCono(x, y, hx, hy, radio, cosSemi);
        int i0 = indice(caja[0]), i1 = indice(caja[1]);
        int j0 = indice(caja[2]), j1 = indice(caja[3]);
        double r2 = radio * radio;
        double kx = 0, ky = 0;
        boolean alguna = false;
        // Descarte de celdas enteras: una marca está a lo sumo a media diagonal (semi) del centro de
        // su celda, y g(p) = p·h − |p|·cosSemi cambia a lo sumo 2 por unidad de distancia.
        double semi = lado * 0.70710678118654752 * 1.001;
        double rLejos = (radio + semi) * (radio + semi);
        double rAgregado = (rCerca + semi) * (rCerca + semi);
        for (int j = j0; j <= j1; j++) {
            double cy = minimo + (j + 0.5) * lado - y;
            for (int i = i0; i <= i1; i++) {
                Celda c = celdas[j * m + i];
                if (c.n == 0) continue;
                double cx = minimo + (i + 0.5) * lado - x;
                double c2 = cx * cx + cy * cy;
                if (c2 > rLejos) continue;
                if (cx * hx + cy * hy - Math.sqrt(c2) * cosSemi < -2 * semi) continue;
                vivas -= c.compactar(t);
                if (c2 > rAgregado) {
                    // Celda lejana (todas sus marcas a más de rCerca): se suma como una sola marca
                    // de peso Σw ubicada en el centro de pesos de la celda.
                    if (c.n == 0) continue;
                    double dx = c.sx / c.sw - x, dy = c.sy / c.sw - y;
                    double d2 = dx * dx + dy * dy;
                    if (d2 > r2) continue;
                    double d = Math.sqrt(d2);
                    if (dx * hx + dy * hy < d * cosSemi) continue;
                    double f = c.sw * tablaExp[(int) (d / pasoTabla)] / d;
                    kx += f * dx;
                    ky += f * dy;
                    alguna = true;
                    continue;
                }
                for (int a = 0; a < c.n; a++) {
                    double dx = c.x[a] - x, dy = c.y[a] - y;
                    double d2 = dx * dx + dy * dy;
                    if (d2 > r2 || d2 == 0) continue;
                    double d = Math.sqrt(d2);
                    if (dx * hx + dy * hy < d * cosSemi) continue;   // fuera de la apertura
                    double atenuacion = tablaExp[(int) (d / pasoTabla)];
                    double f = c.w[a] * atenuacion / d;
                    kx += f * dx;
                    ky += f * dy;
                    alguna = true;
                }
            }
        }
        k[0] = kx;
        k[1] = ky;
        return alguna;
    }

    /**
     * Suma vectorial K de todas las marcas a menos de radio de (x, y), en cualquier dirección
     * (sin cono). Se usa solo al salir del hormiguero con la regla de salida "k". Devuelve false
     * si no hay ninguna marca.
     */
    public boolean sumarCirculo(double x, double y, double radio, double lambdaTilde, double t, double[] k) {
        int i0 = indice(x - radio), i1 = indice(x + radio);
        int j0 = indice(y - radio), j1 = indice(y + radio);
        double r2 = radio * radio;
        double kx = 0, ky = 0;
        boolean alguna = false;
        for (int j = j0; j <= j1; j++) {
            for (int i = i0; i <= i1; i++) {
                Celda c = celdas[j * m + i];
                if (c.n == 0) continue;
                vivas -= c.compactar(t);
                for (int a = 0; a < c.n; a++) {
                    double dx = c.x[a] - x, dy = c.y[a] - y;
                    double d2 = dx * dx + dy * dy;
                    if (d2 > r2 || d2 == 0) continue;
                    double d = Math.sqrt(d2);
                    double f = c.w[a] * Math.exp(-lambdaTilde * d) / d;
                    kx += f * dx;
                    ky += f * dy;
                    alguna = true;
                }
            }
        }
        k[0] = kx;
        k[1] = ky;
        return alguna;
    }

    /** Escribe las marcas vivas: tipo x y q t0. */
    public void escribir(PrintWriter w, double t, String tipo) {
        for (Celda c : celdas) {
            for (int a = 0; a < c.n; a++) {
                if (c.tMuerte[a] <= t) continue;
                w.printf(Locale.ROOT, "%s %.2f %.2f %.6g %.2f%n", tipo, c.x[a], c.y[a], c.q[a], c.tDep[a]);
            }
        }
    }

    public int contarVivas(double t) {
        int total = 0;
        for (Celda c : celdas) for (int a = 0; a < c.n; a++) if (c.tMuerte[a] > t) total++;
        return total;
    }

    /** Arreglos crecientes con las marcas de una celda. */
    private static final class Celda {
        float[] x = new float[8], y = new float[8], q = new float[8], tDep = new float[8];   // tDep guarda t0
        double[] w = new double[8], tMuerte = new double[8];
        int n;
        double proximaMuerte = Double.POSITIVE_INFINITY;
        double sw, sx, sy;   // Σw, Σw·x, Σw·y de las marcas de la celda

        void agregar(float px, float py, float pq, double peso, float td, double tm) {
            if (n == x.length) {
                int c = n * 2;
                x = java.util.Arrays.copyOf(x, c);
                y = java.util.Arrays.copyOf(y, c);
                q = java.util.Arrays.copyOf(q, c);
                tDep = java.util.Arrays.copyOf(tDep, c);
                w = java.util.Arrays.copyOf(w, c);
                tMuerte = java.util.Arrays.copyOf(tMuerte, c);
            }
            x[n] = px; y[n] = py; q[n] = pq; tDep[n] = td; w[n] = peso; tMuerte[n] = tm;
            n++;
            sw += peso; sx += peso * px; sy += peso * py;
            if (tm < proximaMuerte) proximaMuerte = tm;
        }

        /** Saca las marcas vencidas; devuelve cuántas sacó. */
        int compactar(double t) {
            if (proximaMuerte > t) return 0;
            int k = 0;
            double prox = Double.POSITIVE_INFINITY;
            sw = 0; sx = 0; sy = 0;
            for (int a = 0; a < n; a++) {
                if (tMuerte[a] <= t) continue;
                sw += w[a]; sx += w[a] * x[a]; sy += w[a] * y[a];
                x[k] = x[a]; y[k] = y[a]; q[k] = q[a]; tDep[k] = tDep[a]; w[k] = w[a]; tMuerte[k] = tMuerte[a];
                if (tMuerte[k] < prox) prox = tMuerte[k];
                k++;
            }
            int sacadas = n - k;
            n = k;
            proximaMuerte = prox;
            return sacadas;
        }
    }
}

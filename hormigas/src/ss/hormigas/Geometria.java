package ss.hormigas;

/** Cuentas geométricas del cono de visión. */
public final class Geometria {
    private Geometria() {}

    /**
     * Rectángulo {xmin, xmax, ymin, ymax} que contiene al sector circular de radio r con vértice
     * en (x, y), eje en la dirección unitaria (hx, hy) y semiapertura de coseno cosSemi.
     */
    public static double[] cajaCono(double x, double y, double hx, double hy, double r, double cosSemi) {
        double sinSemi = Math.sqrt(Math.max(0, 1 - cosSemi * cosSemi));
        // bordes del sector: h rotado ±semiapertura
        double ax = hx * cosSemi - hy * sinSemi, ay = hx * sinSemi + hy * cosSemi;
        double bx = hx * cosSemi + hy * sinSemi, by = -hx * sinSemi + hy * cosSemi;
        double xmin = Math.min(0, Math.min(ax, bx)) * r, xmax = Math.max(0, Math.max(ax, bx)) * r;
        double ymin = Math.min(0, Math.min(ay, by)) * r, ymax = Math.max(0, Math.max(ay, by)) * r;
        // el arco puede tocar los ejes
        if (hx >= cosSemi) xmax = r;
        if (-hx >= cosSemi) xmin = -r;
        if (hy >= cosSemi) ymax = r;
        if (-hy >= cosSemi) ymin = -r;
        return new double[]{x + xmin, x + xmax, y + ymin, y + ymax};
    }

    /** true si el punto (px, py) está dentro del cono de la hormiga en (x, y) que mira en (hx, hy). */
    public static boolean enCono(double x, double y, double hx, double hy, double px, double py,
                                 double r, double cosSemi) {
        double dx = px - x, dy = py - y;
        double d2 = dx * dx + dy * dy;
        if (d2 > r * r) return false;
        if (d2 == 0) return true;
        return dx * hx + dy * hy >= Math.sqrt(d2) * cosSemi;
    }
}

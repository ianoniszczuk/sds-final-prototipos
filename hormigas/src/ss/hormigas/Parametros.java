package ss.hormigas;

import java.io.PrintWriter;
import java.util.Locale;

/** Parámetros de una corrida. Unidades: centímetros y segundos. */
public final class Parametros {
    // Variables del estudio
    public String disposicion = "A";   // A (90°), B (180°) o U (una sola fuente, control)
    public double q2 = 1.0;            // calidad de F2 (q1 = 1 fija)
    public double pe = 0.05;           // probabilidad de salir como exploradora

    // Fijos del sistema
    public int n = 300;                // cantidad de hormigas
    public double v = 8.5;             // rapidez (cm/s)
    public double lado = 500.0;        // lado del recinto (cm); hormiguero en el centro
    public double distancia = 150.0;   // distancia hormiguero-fuente (cm)
    public double distancia1 = Double.NaN; // distancia hormiguero-F1 (cm); si no se da, igual a distancia (punto g de la consigna)
    public double radioVision = 8.0;   // alcance del cono (cm)
    public double aperturaGrados = 45.0; // apertura total del cono (grados)
    public double corte = 1e-3;        // la marca se borra cuando I/I0 < corte

    // Fijos del modelo (a justificar)
    public double i0 = 1.0;            // intensidad base de una marca
    public double lambda = 0.05;       // decaimiento temporal (1/s)
    public double lambdaTilde = 0.2;   // atenuación con la distancia (1/cm)
    public double alfa = 0.3;          // amplitud del ruido angular por paso (rad)
    public double eta = 0.0;           // ruido angular de la que sigue un rastro (rad); 0 = sigue K exacto
    public double tau = 0.5;           // intervalo entre depósitos (s)
    public double autonomia = Double.NaN; // tiempo máximo de un tramo (s); si no se da, ln(1/corte)/λ
    public boolean llegadaCirculo = true;  // true: llega si el punto está a menos del radio de visión, en cualquier dirección
    public boolean salidaAzar = true;      // true: la que vuelve sin comida sale en una dirección al azar
    public boolean entregaAzar = false;    // true: la que entrega sale en una dirección al azar (false: media vuelta, consigna)
    public double emision = 0.0;           // M: el hormiguero emite R con intensidad M y la fuente i emite φ con q_i·M, sin decaer; 0 = no emiten
    public double radioEmision = Double.NaN; // alcance de una emisión (cm); si no se da, ln(q·M)/λ̃: donde pesa lo que una marca fresca de calidad 1 pegada a la hormiga
    public double alcanceOlfato = Double.NaN; // hasta qué distancia cuentan las marcas del cono (cm); si no se da, el radio de visión
    public boolean olfatoSinCorte = false;  // true: sin límite propio; cuentan hasta donde e^(−λ̃·d) cae al corte: ln(1/corte)/λ̃
    public boolean olfatoExacto = false;    // false: con olfato largo, las celdas a más del radio de visión se suman agregadas (Σw en su centro de pesos)
    public boolean salidaK = false;        // true: toda salida del hormiguero es desde el centro; la explotadora sale hacia K + U[−α, α]
    public boolean t0Deposito = true;      // true: t0 = instante del depósito (consigna); false: inicio del tramo de la hormiga

    // De la simulación
    public double dt = 0.1;            // paso temporal (s)
    public double dt2 = 10.0;          // cada cuánto se escriben los estados (s)
    public double dtFeromonas = 0.0;   // cada cuánto se escriben las feromonas (s); 0 = nunca
    public double tSim = 3600.0;       // tiempo simulado (s)
    public long semilla = 1;
    public double celda = 2.0;         // lado mínimo de celda del cell index method (cm); se recorren las que tocan el cono
    public String salida = "out/corrida";

    /** Completa los valores que dependen de otros. */
    public void completar() {
        if (Double.isNaN(autonomia)) autonomia = Math.log(1 / corte) / lambda;
        if (olfatoSinCorte) {
            if (lambdaTilde <= 0) throw new IllegalArgumentException("Con λ̃ = 0 hay que dar --alcance-olfato en cm");
            alcanceOlfato = Math.log(1 / corte) / lambdaTilde;
        }
        if (Double.isNaN(alcanceOlfato)) alcanceOlfato = radioVision;
    }

    public double q(int fuente) {
        return fuente == 2 ? q2 : 1.0;
    }

    public void escribir(PrintWriter w) {
        Locale l = Locale.ROOT;
        w.printf(l, "disposicion %s%n", disposicion);
        w.printf(l, "q1 1%nq2 %s%n", fmt(q2));
        w.printf(l, "pe %s%n", fmt(pe));
        w.printf(l, "n %d%n", n);
        w.printf(l, "v %s%n", fmt(v));
        w.printf(l, "lado %s%n", fmt(lado));
        w.printf(l, "distancia %s%n", fmt(distancia));
        if (!Double.isNaN(distancia1)) w.printf(l, "distancia1 %s%n", fmt(distancia1));
        w.printf(l, "radio_vision %s%n", fmt(radioVision));
        w.printf(l, "apertura_grados %s%n", fmt(aperturaGrados));
        w.printf(l, "corte %s%n", fmt(corte));
        w.printf(l, "i0 %s%n", fmt(i0));
        w.printf(l, "lambda %s%n", fmt(lambda));
        w.printf(l, "lambda_tilde %s%n", fmt(lambdaTilde));
        w.printf(l, "alfa %s%n", fmt(alfa));
        w.printf(l, "tau %s%n", fmt(tau));
        w.printf(l, "eta %s%n", fmt(eta));
        w.printf(l, "autonomia %s%n", fmt(autonomia));
        w.printf(l, "llegada %s%n", llegadaCirculo ? "circulo" : "cono");
        w.printf(l, "salida_sin_comida %s%n", salidaAzar ? "azar" : "media_vuelta");
        w.printf(l, "salida_con_comida %s%n", entregaAzar ? "azar" : "media_vuelta");
        w.printf(l, "emision %s%n", fmt(emision));
        w.printf(l, "radio_emision %s%n", Double.isNaN(radioEmision) ? "derivado" : fmt(radioEmision));
        w.printf(l, "alcance_olfato %s%n", fmt(alcanceOlfato));
        w.printf(l, "olfato_lejano %s%n", olfatoExacto || alcanceOlfato <= radioVision ? "exacto" : "agregado");
        w.printf(l, "salida_hormiguero %s%n", salidaK ? "k" : "segun_carga");
        w.printf(l, "t0_marca %s%n", t0Deposito ? "deposito" : "inicio_tramo");
        w.printf(l, "dt %s%n", fmt(dt));
        w.printf(l, "dt2 %s%n", fmt(dt2));
        w.printf(l, "dt_feromonas %s%n", fmt(dtFeromonas));
        w.printf(l, "t_sim %s%n", fmt(tSim));
        w.printf(l, "semilla %d%n", semilla);
        w.printf(l, "celda %s%n", fmt(celda));
    }

    static String fmt(double x) {
        return String.format(Locale.ROOT, "%.10g", x).replaceAll("\\.?0+(?=e|$)", "");
    }
}

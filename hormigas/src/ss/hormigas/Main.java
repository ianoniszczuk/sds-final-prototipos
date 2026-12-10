package ss.hormigas;

/**
 * Uso: Main [--opcion valor ...]   o   Main --lote ARCHIVO (una línea de opciones por corrida)
 *
 * Variables: --disposicion A|B|U  --q2  --pe
 * Fijos:     --n --v --lado --distancia --radio-vision --apertura --corte --i0 --lambda
 *            --lambda-tilde --alfa --tau --autonomia
 * Simulación: --dt --dt2 --dt-feromonas --t-sim --semilla --celda --salida
 */
public final class Main {
    public static void main(String[] args) throws Exception {
        if (args.length == 2 && args[0].equals("--lote")) {
            // Varias corridas en la misma JVM: una línea de opciones por corrida.
            for (String linea : java.nio.file.Files.readAllLines(java.nio.file.Path.of(args[1]))) {
                linea = linea.strip();
                if (linea.isEmpty() || linea.startsWith("#")) continue;
                correr(linea.split("\\s+"));
            }
            return;
        }
        correr(args);
    }

    private static void correr(String[] args) throws Exception {
        Parametros p = new Parametros();
        for (int a = 0; a < args.length; a++) {
            String o = args[a];
            if (o.equals("--ayuda") || o.equals("-h")) {
                System.out.println(ayuda());
                return;
            }
            if (a + 1 >= args.length) throw new IllegalArgumentException("Falta el valor de " + o);
            String v = args[++a];
            switch (o) {
                case "--disposicion" -> p.disposicion = v;
                case "--q2" -> p.q2 = Double.parseDouble(v);
                case "--pe" -> p.pe = Double.parseDouble(v);
                case "--n" -> p.n = Integer.parseInt(v);
                case "--v" -> p.v = Double.parseDouble(v);
                case "--lado" -> p.lado = Double.parseDouble(v);
                case "--distancia" -> p.distancia = Double.parseDouble(v);
                case "--radio-vision" -> p.radioVision = Double.parseDouble(v);
                case "--apertura" -> p.aperturaGrados = Double.parseDouble(v);
                case "--corte" -> p.corte = Double.parseDouble(v);
                case "--i0" -> p.i0 = Double.parseDouble(v);
                case "--lambda" -> p.lambda = Double.parseDouble(v);
                case "--lambda-tilde" -> p.lambdaTilde = Double.parseDouble(v);
                case "--alfa" -> p.alfa = Double.parseDouble(v);
                case "--tau" -> p.tau = Double.parseDouble(v);
                case "--autonomia" -> p.autonomia = Double.parseDouble(v);
                case "--llegada" -> p.llegadaCirculo = v.equals("circulo");
                case "--salida-sin-comida" -> p.salidaAzar = v.equals("azar");
                case "--t0-marca" -> p.t0Deposito = v.equals("deposito");
                case "--eleccion" -> {
                    if (!v.equals("media_vuelta") && !v.equals("proporcional"))
                        throw new IllegalArgumentException("--eleccion: media_vuelta o proporcional");
                    p.eleccionProporcional = v.equals("proporcional");
                }
                case "--sin-marcas" -> {
                    if (!v.equals("azar") && !v.equals("espera") && !v.equals("espera_vuelve"))
                        throw new IllegalArgumentException("--sin-marcas: azar, espera o espera_vuelve");
                    p.sinMarcas = v;
                }
                case "--dt" -> p.dt = Double.parseDouble(v);
                case "--dt2" -> p.dt2 = Double.parseDouble(v);
                case "--dt-feromonas" -> p.dtFeromonas = Double.parseDouble(v);
                case "--t-sim" -> p.tSim = Double.parseDouble(v);
                case "--semilla" -> p.semilla = Long.parseLong(v);
                case "--celda" -> p.celda = Double.parseDouble(v);
                case "--salida" -> p.salida = v;
                default -> throw new IllegalArgumentException("Opción desconocida: " + o + "\n" + ayuda());
            }
        }
        p.completar();
        new Simulacion(p).correr();
    }

    private static String ayuda() {
        return """
                Colonia de hormigas con dos fuentes de comida (unidades: cm y s).
                  --disposicion A|B|U   A: fuentes a 90°, B: a 180°, U: una sola fuente (control)
                  --q2 Q                calidad de F2 (q1 = 1)
                  --pe P                probabilidad de salir como exploradora
                  --n --v --lado --distancia --radio-vision --apertura --corte
                  --i0 --lambda --lambda-tilde --alfa --tau --autonomia
                  --llegada circulo|cono  --salida-sin-comida azar|media_vuelta  --t0-marca tramo|deposito
                  --sin-marcas azar|espera|espera_vuelve  --eleccion media_vuelta|proporcional
                  --dt --dt2 --dt-feromonas --t-sim --semilla --celda
                  --salida DIR          carpeta de salida (estatico, estados, eventos, resumen)""";
    }
}

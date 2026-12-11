package ss.hormigas;

/**
 * Uso: Main [--opcion valor ...]   o   Main --lote ARCHIVO (una línea de opciones por corrida)
 *
 * Variables: --disposicion A|B|U  --q2  --pe
 * Fijos:     --n --v --lado --distancia --radio-vision --apertura --corte --i0 --lambda
 *            --lambda-tilde --alfa --tau --autonomia
 * Reglas:    --llegada --salida-sin-comida --salida-con-comida --salida-hormiguero --t0-marca --eta
 * En prueba (apagadas por defecto): --emision --radio-emision --alcance-olfato --olfato-lejano --distancia1
 * Simulación: --dt --dt2 --dt-feromonas --t-sim --semilla --celda --salida
 *
 * La lista completa, con su significado, sale con --ayuda.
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
                case "--distancia1" -> p.distancia1 = Double.parseDouble(v);
                case "--radio-vision" -> p.radioVision = Double.parseDouble(v);
                case "--apertura" -> p.aperturaGrados = Double.parseDouble(v);
                case "--corte" -> p.corte = Double.parseDouble(v);
                case "--i0" -> p.i0 = Double.parseDouble(v);
                case "--lambda" -> p.lambda = Double.parseDouble(v);
                case "--lambda-tilde" -> p.lambdaTilde = Double.parseDouble(v);
                case "--alfa" -> p.alfa = Double.parseDouble(v);
                case "--tau" -> p.tau = Double.parseDouble(v);
                case "--eta" -> p.eta = Double.parseDouble(v);
                case "--autonomia" -> p.autonomia = Double.parseDouble(v);
                case "--llegada" -> p.llegadaCirculo = v.equals("circulo");
                case "--salida-sin-comida" -> p.salidaAzar = v.equals("azar");
                case "--salida-con-comida" -> p.entregaAzar = v.equals("azar");
                case "--olfato-lejano" -> p.olfatoExacto = v.equals("exacto");
                case "--salida-hormiguero" -> p.salidaK = v.equals("k");
                case "--emision" -> p.emision = Double.parseDouble(v);
                case "--radio-emision" -> p.radioEmision = Double.parseDouble(v);
                case "--alcance-olfato" -> {
                    if (v.equals("corte")) p.olfatoSinCorte = true;
                    else p.alcanceOlfato = Double.parseDouble(v);
                }
                case "--t0-marca" -> p.t0Deposito = v.equals("deposito");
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
                  --distancia1 D        distancia hormiguero-F1 si es distinta de la de F2 (por defecto, --distancia)
                  --i0 --lambda --lambda-tilde --alfa --tau --autonomia
                  --eta H               ruido angular U[−H, H] de la que sigue un rastro (0: sin ruido)
                  --llegada circulo|cono  --salida-sin-comida azar|media_vuelta  --salida-con-comida azar|media_vuelta  --salida-hormiguero k
                  --t0-marca tramo|deposito
                  --emision M           el hormiguero emite R con intensidad M y la fuente i emite φ con q_i·M (0: no emiten)
                  --radio-emision R     alcance de la emisión en cm (por defecto ln(q·M)/λ̃)
                  --alcance-olfato R|corte  hasta qué distancia cuentan las marcas del cono (por defecto el radio de visión;
                                        corte: sin límite propio, hasta ln(1/corte)/λ̃). La llegada sigue siendo a --radio-vision
                  --olfato-lejano agregado|exacto  con olfato largo, cómo se suman las celdas a más del radio de visión
                                        (agregado: cada celda como una marca de peso Σw en su centro de pesos)
                  --dt --dt2 --dt-feromonas --t-sim --semilla --celda
                  --salida DIR          carpeta de salida (estatico, estados, eventos, resumen)""";
    }
}

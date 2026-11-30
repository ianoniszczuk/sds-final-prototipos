# Bitácora — tribus en piedra, papel o tijera

Registro de las 8 etapas. Las etapas 1 a 3 se escribieron **antes** de correr
cualquier simulación (30/11/2026). Las etapas 4 a 8 se completaron después.

## Decisiones tomadas sin consultar (trabajo autónomo)

| Decisión | Justificación |
|---|---|
| Modelo de Reichenbach–Mobilia–Frey tal cual, sin agregados | Es el modelo mínimo: 4 estados por celda y 3 reacciones. Cualquier agregado suma parámetros. |
| σ = μ = 1 | Fijan la unidad de tiempo. Es el caso del paper, así hay un número contra el cual validar (M_c). |
| Vecindad de von Neumann (4 vecinos), bordes periódicos | La del paper. |
| El intercambio también ocurre con celdas vacías (salto) | Así lo define el paper; si no, la difusión dependería de la densidad. |
| Tiempo físico tipo Gillespie: cada paso elemental avanza Δt = 1/(N·(σ+μ+ε)) | El paper dice "una generación = cada individuo reaccionó una vez en promedio" y usa Gillespie, sin dar la fórmula. Con tiempo físico, ε es una tasa de verdad y M = 2ε/N es el área explorada por unidad de tiempo. Si mi M_c difiere mucho de 4,5·10⁻⁴, esta convención es la primera sospechosa. |
| Condición inicial: cada celda A, B, C o vacía con probabilidad 1/4 | Es el punto fijo de campo medio para σ = μ (a = b = c = μ/(3μ+σ) = 1/4): no se elige a mano. |
| "Extinción" = primera vez que una tribu llega a 0 individuos | Después de eso el final es determinista: la presa de la tribu extinta se come a la otra. No hace falta esperar a que quede una sola. |
| Se guarda el **tiempo** de extinción T_ext de cada realización (con tope t_max = N), no solo si se extinguió | Permite calcular P_ext(t) para cualquier t ≤ N a posteriori y mostrar cuánto depende del corte. |
| Prototipo en Python + numba, descartable | El motor definitivo iría en Java, como en los TPs anteriores. |

## Etapa 1 — Pregunta intuitiva

¿Cuánto se pueden mezclar tres tribus que se dominan en ciclo antes de que dos
desaparezcan?

En formato "injerencia de X sobre Y": **injerencia de la movilidad M sobre la
probabilidad de extinción P_ext**.

## Etapa 2 — Modelo mínimo

- **Ambiente:** grilla cuadrada L×L (N = L² celdas), bordes periódicos.
- **Estado de una celda:** vacía, A, B o C.
- **Paso elemental:** se elige una celda al azar y uno de sus 4 vecinos al azar.
  Ocurre una de tres reacciones, con probabilidad proporcional a su tasa:
  - **Selección** (σ = 1): si el vecino es la presa, muere y deja la celda vacía.
    A mata a B, B mata a C, C mata a A.
  - **Reproducción** (μ = 1): si el vecino está vacío, nace ahí una copia.
  - **Intercambio** (ε): los contenidos de las dos celdas se intercambian
    (incluye saltar a una celda vacía).
- **Tiempo:** cada paso elemental avanza 1/(N·(σ+μ+ε)). Una unidad de tiempo
  = una generación.
- **Parámetro de control:** movilidad M = 2ε/N (fracción del área de la grilla
  que explora un individuo por generación). Es adimensional.

## Etapa 3 — Hipótesis (escrita antes de correr)

**H1 (principal).** P_ext(M), medida a t = N generaciones, pasa de ≈0 a ≈1 al
aumentar M. Para L = 100 espero P_ext < 0,1 para M ≤ 1·10⁻⁴ y P_ext > 0,9 para
M ≥ 2·10⁻³, con el punto medio (P_ext = 0,5) entre 3·10⁻⁴ y 1·10⁻³. El paper
da M_c = (4,5 ± 0,5)·10⁻⁴ para σ = μ = 1.

**H2 (tamaño).** La transición se hace más abrupta al crecer L: las curvas
P_ext(M) para L = 30, 50, 100, 150 se cruzan cerca de un mismo M (el M_c) y la
pendiente en el cruce crece con L. Con L chico espero extinciones también por
debajo de M_c (ruido de tamaño finito).

**H3 (espirales).** Por debajo de M_c hay espirales, y su tamaño (longitud de
correlación ℓ) crece como √M: en log-log, pendiente 0,5.

**H4 (tiempo de extinción).** El resultado no depende del corte t = N de manera
esencial: por debajo de M_c casi no hay extinciones en ningún t ≤ N; por encima
ocurren en t ≪ N. Solo cerca de M_c, P_ext depende del corte.

**H5 (tribu débil, aporte candidato).** Si A mata con tasa σ_A = s < 1 y las
otras con 1, entonces por encima de M_c la que sobrevive con más frecuencia es
A, la débil ("ley del más débil"), y esa frecuencia crece al bajar s. Por
debajo de M_c las tres siguen coexistiendo y A es la más abundante.

**Qué refutaría la idea:** que P_ext(M) no sea monótona, que el punto medio
quede a más de un orden de magnitud de 4,5·10⁻⁴, o que las curvas para distinto
L no se ordenen.

## Bibliografía verificada

Verificadas (existencia, datos de publicación y contenido del resumen o texto):

- Reichenbach, Mobilia, Frey (2007). *Mobility promotes and jeopardizes
  biodiversity in rock–paper–scissors games.* Nature 448, 1046–1049.
  doi:10.1038/nature06095, arXiv:0709.0217. Leído el texto principal (versión
  HTML de arXiv): grilla cuadrada periódica, M = 2ε/N, M_c = (4,5 ± 0,5)·10⁻⁴
  con σ = μ = 1, P_ext medida a t = N, grillas de 20×20 a 200×200 con 500 a
  2000 realizaciones, longitud de onda ∝ √M. M_c **sí** depende de μ y σ.
- Kerr, Riley, Feldman, Bohannan (2002). *Local dispersal promotes
  biodiversity in a real-life game of rock–paper–scissors.* Nature 418,
  171–174. doi:10.1038/nature00823. Tres cepas de *E. coli*; coexisten en placa
  estática y pierden diversidad en frasco mezclado. Solo resumen.
- Frean, Abraham (2001). *Rock–scissors–paper and the survival of the weakest.*
  Proc. R. Soc. B 268, 1323–1327. doi:10.1098/rspb.2001.1670. La especie menos
  competitiva tiende a tener la mayor población. Solo resumen.
- Video de Primer, *Simulating the Evolution of Rock, Paper, Scissors* (julio
  2024). Existe; lo vi solo por páginas espejo con transcripción, no en
  YouTube. Sin espacio; cita a Sinervo y Lively (1996) por las lagartijas.

Encontradas al buscar antecedentes de los aportes propios (solo resumen):

- Berr, Reichenbach, Schottenloher, Frey (2009). *Zero-one survival behavior of
  cyclically competing species.* PRL 102, 048102. Sin espacio: la más débil
  sobrevive con probabilidad → 1 al crecer la población.
- Avelino, de Oliveira, Trintin (2019). *Predominance of the weakest species in
  Lotka-Volterra and May-Leonard formulations of the rock-paper-scissors
  model.* PRE 100, 042209. En grilla, con una especie de predación reducida:
  la débil tiene ventaja; en grillas chicas el resultado depende del tamaño.
- He, Mobilia, Täuber (2010). *Spatial rock-paper-scissors models with
  inhomogeneous reaction rates.* PRE 82, 051909. Tasas asimétricas: sobrevive
  la más débil.
- Reichenbach, Mobilia, Frey (2008). *Self-organization of mobile populations
  in cyclic competition.* J. Theor. Biol. 254, 368–383. Longitud de onda y
  velocidad de las espirales por Ginzburg–Landau compleja.

No verificado: el valor λ_c ≈ 0,8 de la longitud de onda crítica y la fórmula
de M_c(μ) del material suplementario de Reichenbach 2007 (no pude leer esa
parte textual). Sinervo y Lively (1996) no la busqué.

---

*Todo lo que sigue se escribió después de correr (30/11/2026).*

## Etapa 4 — Simulación

- Motor: `rps.py` (numba, ~117 millones de pasos elementales por segundo en un
  núcleo). Chequeos en `test_rapido.py`.
- Barridos (`barrido.py`, 8 procesos, una fila de CSV por realización en `data/`):
  - `tamano`: 12 valores de M entre 10⁻⁵ y 3·10⁻³; L = 30 (400 realizaciones
    por punto), 50 (300), 100 (100), 150 (40). Tope t = N generaciones.
  - `grande`: L = 200, 5 valores de M, 24 realizaciones.
  - `debil`: L = 100, σ_A ∈ {0,3; 0,5; 0,7; 0,85}, M ∈ {10⁻⁴; 4,5·10⁻⁴; 2·10⁻³}, 100 realizaciones.
  - `debil_M`: L = 100, σ_A = 0,5, los 12 valores de M, 60 realizaciones.
- Patrones (`figs_patrones.py`): L = 300, t = 600–800.
- Todo junto corrió en menos de una hora con 8 núcleos.
- Control (`control_rng.py`): el mismo modelo reescrito con otro generador de
  números al azar da P_ext = 0,40 / 0,56 / 0,94 para M = 4,5·10⁻⁴ / 8·10⁻⁴ /
  2·10⁻³ (L = 100, n = 48), contra 0,42 / 0,62 / 0,97 del motor principal.
  Coinciden dentro del error.

## Etapa 5 — Medición

Figuras en `figs/`:

| Figura | Qué muestra |
|---|---|
| `espirales.png` | L = 300: espirales que crecen con M; con M = 10⁻³ ya hay extinción (t = 265). |
| `densidades.png` | L = 100: oscilaciones acotadas (M = 10⁻⁴), extinción tardía (4,5·10⁻⁴) y extinción en ~100 generaciones (2·10⁻³). |
| `extincion.png` | P_ext(t = N) contra M para L = 30, 50, 100, 150, 200. |
| `corte.png` | L = 100: P_ext contra M con cortes N/16, N/4, N/2, N. |
| `tiempo_extincion.png` | Mediana de T_ext/N contra M por tamaño. |
| `correlacion.png` | Longitud de correlación ℓ/L contra M. |
| `debil_sobreviviente.png` | Quién gana según σ_A, para tres M. |
| `debil_transicion.png` | P_ext(M) con σ_A = 0,5 contra el caso simétrico. |

P_ext(t = N), con M = 2ε/N:

| M | L=30 | L=50 | L=100 | L=150 | L=200 |
|---|---|---|---|---|---|
| 1·10⁻⁴ | 0,22 | 0,02 | 0,00 | 0,00 | — |
| 2·10⁻⁴ | 0,35 | 0,17 | 0,05 | 0,02 | 0,04 |
| 3·10⁻⁴ | 0,42 | 0,37 | 0,30 | 0,08 | 0,08 |
| 4,5·10⁻⁴ | 0,67 | 0,69 | 0,42 | 0,22 | 0,04 |
| 6·10⁻⁴ | 0,76 | 0,82 | 0,56 | 0,38 | 0,21 |
| 8·10⁻⁴ | 0,90 | 0,87 | 0,62 | 0,45 | 0,25 |
| 1,2·10⁻³ | 0,97 | 0,95 | 0,78 | 0,72 | — |
| 2·10⁻³ | 1,00 | 0,96 | 0,97 | 0,98 | — |
| 3·10⁻³ | 1,00 | 1,00 | 0,96 | 0,98 | — |

M donde P_ext cruza 0,5: 3,4·10⁻⁴ (L=30), 3,5·10⁻⁴ (L=50), 5,3·10⁻⁴ (L=100),
8,6·10⁻⁴ (L=150), mayor que 8·10⁻⁴ (L=200).

## Etapa 6 — Contraste con la hipótesis

- **H1: se cumple a medias.** P_ext sube de 0 a 1 con M y es monótona dentro
  del error. Para L = 100 el punto medio (5,3·10⁻⁴) cae en el rango que predije.
  Pero la predicción "P_ext > 0,9 para M ≥ 2·10⁻³" se cumple justo, y la
  transición es mucho más ancha de lo que esperaba (de 2·10⁻⁴ a 2·10⁻³).
- **H2: refutada como la escribí.** Las curvas no se cruzan en un punto: el
  punto medio se corre hacia M mayores al crecer L (de 3,4·10⁻⁴ a más de
  8·10⁻⁴) y no hay señal de que ya haya convergido con L = 200. Sí se cumple
  que con L chico hay extinciones a M bajo (L = 30: 14 % con M = 10⁻⁵).
  Lo que se ve es otra cosa: para M ≤ 1,2·10⁻³, P_ext **baja** al crecer L
  (coexistencia cada vez más estable); para M ≥ 2·10⁻³ se queda en ≈1 para todo
  L. El umbral para L → ∞ queda entonces **entre 1,2·10⁻³ y 2·10⁻³**.
- **Discrepancia con el paper (factor ≈ 4).** Ese umbral es 3 a 4 veces el
  M_c = 4,5·10⁻⁴ publicado. Explicación más probable, no confirmada: una
  convención. El paper de 2008 de los mismos autores define D = ε/(2N) y dice
  que D = 3·10⁻⁴ está "apenas por debajo del umbral" con σ = μ = 1. En esa
  variable mi umbral es D = M/4 entre 3·10⁻⁴ y 5·10⁻⁴: coincide. Pero el texto
  de Nature 2007 dice M = 2ε/N, que es 4D. No pude resolver cuál de las dos
  usa la figura de Nature. Descarté un error del generador (control de la
  etapa 4). No descarté otra diferencia de convención (unidad de tiempo).
- **H3: se cumple solo en el límite.** La pendiente global de ℓ contra M es
  0,38, no 0,5. La pendiente local sube de 0,25 (M = 10⁻⁵, ε ≈ 0,5) a 0,50
  (entre 1,5 y 3·10⁻⁴, ε ≈ 7–14). La ley √M vale cuando ε ≫ 1; con ε ≲ 1
  manda la grilla. Con L = 300 la ventana es de menos de una década.
- **H4: refutada.** El corte importa en una ventana ancha: para L = 100 el
  punto medio pasa de 5,3·10⁻⁴ (corte N) a 1,16·10⁻³ (corte N/16). Solo los
  extremos (M ≤ 1,5·10⁻⁴ y M ≥ 2·10⁻³) no dependen del corte.
- **Hallazgo no previsto: dos caminos a la extinción.** Cerca del umbral los
  tiempos de extinción son bimodales. Con M = 1,2·10⁻³, el 55 % de las
  realizaciones se extingue antes de 0,1·N **para los tres tamaños** (50, 100,
  150): mueren en las primeras oscilaciones, que arrancan de la mezcla al
  azar. Las que sobreviven ese transitorio forman espirales y duran mucho más.
  O sea: en esa zona P_ext mide sobre todo si el sistema sobrevive al
  arranque, y eso depende de la condición inicial.
- **H5: refutada en lo principal.**
  - Por debajo del umbral (M = 10⁻⁴): la coexistencia aguanta hasta σ_A = 0,7.
    Con σ_A = 0,5 hay 12 % de extinciones y con 0,3 hay 62 %; cuando hay
    extinción gana casi siempre A, la débil. Eso sí coincide.
  - Por encima (M = 2·10⁻³): quién gana cambia con σ_A de forma no monótona.
    σ_A = 0,85: gana A (59 %). σ_A = 0,7: gana B (95 %). σ_A = 0,5 y 0,3: gana
    C (99 % y 92 %). No es "gana la débil".
    Interpretación (no verificada): con mucha mezcla el sistema sigue casi la
    trayectoria determinista desde la condición inicial simétrica, y la tribu
    que sobrevive es la que toca en la fase de la oscilación cuando la amplitud
    llega al borde. Avelino et al. (2019) advierten algo parecido para grillas
    chicas.
  - Efecto claro y no previsto: con σ_A = 0,5 la transición se corre a M
    menores (punto medio 1,5·10⁻⁴ contra 5,3·10⁻⁴) y se hace más abrupta.
    Debilitar una tribu vuelve frágil la coexistencia.

## Etapa 7 — Modificación

Hechas en el prototipo: variar L (30 a 200), variar el corte temporal y
debilitar una tribu (σ_A < 1). Quedan sin hacer:

- Arrancar desde espirales ya formadas (o descartar el transitorio) para
  separar la extinción por arranque de la extinción del estado con espirales.
- L ≥ 300 cerca del umbral.
- Repetir con otra relación μ/σ.
- Barrer σ_A con la condición inicial no simétrica.

## Etapa 8 — Generalización

La dominancia cíclica sostiene la diversidad solo si las interacciones son
locales. Cada tribu sobrevive porque en el espacio persigue a su presa y huye
de su predador, y eso forma espirales. La movilidad agranda las espirales
(ℓ ∝ √M cuando ε ≫ 1); cuando una espiral no entra en el sistema, las
oscilaciones se sincronizan en toda la grilla, crecen y una tribu toca cero.
El umbral no es un número de ε: es una relación entre la longitud de difusión
y el tamaño del sistema, por eso el parámetro que manda es M = 2ε/N.

Lo que el prototipo agrega a esa imagen: en un sistema finito la transición es
ancha, su posición depende del tamaño y del tiempo de observación, y cerca del
umbral la extinción se decide sobre todo en el transitorio inicial.

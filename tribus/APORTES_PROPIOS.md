# Aportes propios candidatos — decisión pendiente

Las dos propuestas quedan explicadas acá para elegir más adelante. Los números
salen del prototipo (`BITACORA.md`, etapas 5 y 6). La base común es la misma en
las dos: barrer la movilidad M y medir la probabilidad de extinción P_ext.

## Propuesta 1 — Tamaño del sistema

**Pregunta.** ¿Cómo dependen la posición y el ancho de la transición del tamaño
L de la grilla y del tiempo que se observa?

**Qué se varía.** M (control) y L (50, 100, 150, 200). Ningún parámetro nuevo.

**Qué se mide.**
- P_ext(M) para cada L, y el M donde cruza 0,5.
- El tiempo de extinción T_ext de cada realización: mediana de T_ext/N contra L
  y su distribución.
- A M fijo, si P_ext sube o baja al crecer L. Ese signo define el umbral sin
  elegir un tiempo de corte.

**Qué mostró el prototipo.**
- El punto medio se corre: 3,4·10⁻⁴ (L = 30), 3,5·10⁻⁴ (50), 5,3·10⁻⁴ (100),
  8,6·10⁻⁴ (150), más de 8·10⁻⁴ (200).
- Para M ≤ 1,2·10⁻³, P_ext baja al crecer L; para M ≥ 2·10⁻³ se queda en ≈1.
- Con L = 100, cambiar el corte de N a N/16 mueve el punto medio de 5,3·10⁻⁴ a
  1,16·10⁻³.
- Cerca del umbral los tiempos de extinción son bimodales: con M = 1,2·10⁻³ el
  55 % muere antes de 0,1·N para L = 50, 100 y 150.

**Conclusión que se podría defender.** En un sistema finito la "movilidad
crítica" no es un número: depende de L y del tiempo de observación, y cerca
del umbral la extinción se decide en el transitorio inicial.

**Qué falta.**
- Más realizaciones en L = 150 y 200 (hoy 40 y 24).
- Una variante que arranque de espirales ya formadas, para separar la
  extinción por arranque de la extinción del estado con espirales.
- Entender el factor 4 respecto del valor publicado.

**Costo.** Estimado en 100 a 150 horas-núcleo (extrapolado, no medido), casi
todo en L = 200.

**A favor.** No agrega variables. Contesta cómo definir extinción. Se conecta
con el análisis de tamaño finito del TP2.

**En contra.** Es un estudio de tamaño finito de un resultado publicado. Puede
terminar en "el umbral sigue corriéndose" sin un valor final. L = 300 no es
alcanzable.

## Propuesta 2 — Tribu débil

**Pregunta.** Si una tribu mata más lento que las otras, ¿cómo cambia la
movilidad crítica?

**Qué se varía.** M (control) y σ_A, la tasa de selección de A (por ejemplo
1; 0,85; 0,7; 0,5), con σ_B = σ_C = 1 y L fijo. Un parámetro nuevo.

**Qué se mide.**
- P_ext(M) para cada σ_A, y el punto medio contra σ_A: una sola curva.
- Densidad media de cada tribu por debajo del umbral.
- Qué tribu sobrevive, como dato secundario.

**Qué mostró el prototipo** (L = 100).
- Con σ_A = 0,5 el punto medio baja de 5,3·10⁻⁴ a 1,5·10⁻⁴ y la transición es
  más abrupta.
- Por debajo del umbral (M = 10⁻⁴) la coexistencia aguanta hasta σ_A = 0,7; con
  0,5 hay 12 % de extinciones y con 0,3 hay 62 %. Cuando hay extinción gana
  casi siempre A, la débil.
- Por encima (M = 2·10⁻³) el ganador cambia con σ_A: A con 0,85 (59 %), B con
  0,7 (95 %), C con 0,5 y 0,3 (99 % y 92 %).

**Conclusión que se podría defender.** Debilitar una tribu vuelve frágil la
coexistencia: hace falta menos mezcla para perderla.

**Qué falta.**
- La curva completa del punto medio contra σ_A (hoy hay dos puntos: 1 y 0,5).
- Verificar que el corrimiento no depende de L.
- Explicar el cambio de ganador; mi hipótesis es que lo fija el transitorio
  desde la condición inicial simétrica, y no está verificada.

**Costo.** Menor que la propuesta 1 si se queda en L = 100: unas pocas
horas-núcleo por valor de σ_A.

**A favor.** El efecto es grande y nítido. Tiene lectura biológica directa.
Barato.

**En contra.** Suma un parámetro. Hay antecedentes (Frean y Abraham 2001, Berr
et al. 2009, Avelino et al. 2019); no encontré publicada la curva de M_c contra
σ_A, pero no la busqué a fondo. "Quién gana" depende de la condición inicial,
así que esa parte conviene no ponerla como pregunta.

## Se pueden combinar

La propuesta 1 como núcleo y la 2 reducida a una figura (punto medio contra
σ_A con L = 100) entra en dos semanas. Al revés también, pero la propuesta 2
sola deja sin responder cómo se define extinción.

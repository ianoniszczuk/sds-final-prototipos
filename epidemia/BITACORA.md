# Bitácora — epidemia SIR con partículas móviles

Registro de las 8 etapas. Las etapas 1 a 3 se escribieron el 30/11/2026 **antes de escribir el simulador y antes de correr nada**; de la 4 en adelante se completaron después, con los resultados a la vista. No se editó la etapa 3 después de ver resultados.

Decisiones tomadas sin consultar (el encargo pedía trabajar de forma autónoma) están marcadas con **[decisión]** y su motivo.

---

## Etapa 1 — Pregunta intuitiva

Si la gente se mueve poco, ¿sigue valiendo que hay que vacunar a una fracción 1 − 1/R₀ para frenar una epidemia, o alcanza con menos?

Dicho como "injerencia de X sobre Y": **injerencia de la movilidad sobre el tamaño final de la epidemia y sobre el umbral de vacunación**, con todo lo demás fijo.

## Etapa 2 — Modelo mínimo

**Agentes.** N partículas puntuales en un cuadrado de lado L con bordes periódicos. Cada una tiene posición, dirección θ y estado S, I o R.

**Movimiento.** Rapidez constante v. La dirección difunde: en cada paso θ ← θ + √(2·D_r·Δt)·ξ, con ξ gaussiana estándar. Es Vicsek sin alineamiento.

- **[decisión]** Ruido angular gaussiano con coeficiente D_r en vez de "uniforme en [−η/2, η/2] por paso" como en el TP2. Motivo: con la forma del TP2 la caminata depende de Δt (achicar el paso cambia la física). Con D_r, el tiempo de persistencia 1/D_r es una propiedad del modelo y no del integrador. Equivalencia para el pizarrón: η² /12 = 2·D_r·Δt.
- **[decisión]** D_r = γ (la dirección se pierde en un tiempo igual al período infeccioso). Es un parámetro fijo; en la etapa 7 se prueba con otros valores para ver si cambia la conclusión.

**Contagio.** Un susceptible con n infectados a distancia menor que r se contagia en un paso con probabilidad 1 − exp(−β·n·Δt). Es decir, β es una **tasa por par en contacto**. Vecinos por cell index method con celdas de lado r.

**Recuperación.** Cada infectado se recupera con tasa γ (probabilidad 1 − exp(−γΔt) por paso) y queda inmune. τ = 1/γ es el período infeccioso medio.

- **[decisión]** Tasa γ en vez de tiempo fijo τ. Motivo: con tasa constante, el límite bien mezclado del modelo es **exactamente** el sistema de ecuaciones de Kermack–McKendrick, así que la curva teórica contra la que comparo no tiene parámetros libres. La ecuación de tamaño final vale igual con las dos opciones.

**Vacunación.** Una fracción p de las partículas, elegidas al azar, empieza en R.

**Condición inicial.** I₀ = 10 infectados elegidos al azar entre los no vacunados; posiciones y direcciones uniformes.

- **[decisión]** I₀ = 10 y no 1. Con un solo infectado, la probabilidad de que el brote se extinga por azar es 1/R₀ (≈ 33 % con R₀ = 3); con 10 es (1/R₀)¹⁰ ≈ 2·10⁻⁵ en el caso bien mezclado. Además se informa la distribución completa del tamaño final, no solo el promedio (ver "extinciones" abajo).

**Unidades.** r = 1 y τ = 1/γ = 1. Todo queda adimensional.

### Derivación de R₀ (resumen; completa en `DERIVACION_R0.md`)

En el límite bien mezclado, un infectado tiene en cada instante en promedio k = ρπr² vecinos (ρ = N/L²), todos susceptibles al principio, y contagia a cada uno con tasa β durante un tiempo medio 1/γ:

**R₀ = β·ρ·π·r² / γ = k·β/γ**

Dos consecuencias que ordenan todo el trabajo:

1. **R₀ de campo medio no depende de v.** Entonces "variar la movilidad a igual R₀ teórico" es simplemente variar v con todo lo demás fijo. No hay que compensar nada.
2. **El R₀ "de verdad" (contagios secundarios del primer infectado) sí depende de v.** Con v = 0 los vecinos son siempre los mismos k, y a cada uno lo contagia con probabilidad β/(β+γ), así que R₀(v=0) = k·β/(β+γ) < k·β/γ. La diferencia es que quieto le "pega" muchas veces al mismo vecino. Se mide en la simulación (R₀ empírico) para separar este efecto del efecto espacial.

Grupos adimensionales del modelo: R₀ = kβ/γ, k = ρπr² (vecinos simultáneos), **v\* = v·τ/r** (cuántos radios de contacto recorre un infectado antes de recuperarse) y D_r·τ. El parámetro de control es v\*.

**[decisión] Valores del prototipo:** k = 2, R₀ = 3 (o sea β/γ = 1,5), N = 4000, Δt = 0,05·τ. k = 2 se eligió por debajo del umbral de percolación de discos en 2D (k_c ≈ 4,51) para que el caso quieto sea lo más distinto posible del bien mezclado. Es una elección a mano y se la pone a prueba en la etapa 7 con k = 6.

### Extinciones por azar

- I₀ = 10 (arriba).
- Se guarda el tamaño final de **cada** realización. Se informa la mediana y los cuartiles, y aparte la fracción de corridas con brote "grande".
- El tamaño final se mide sobre los susceptibles iniciales: A = (infectados alguna vez − I₀) / (N(1−p) − I₀). Así A no baja "gratis" por el solo hecho de vacunar.
- Umbral de vacunación simulado p_c: el p donde la mediana de A cae por debajo de 0,05. El 0,05 es arbitrario; para que la comparación sea justa, **el mismo criterio se aplica a una corrida de control bien mezclada** (posiciones sorteadas de nuevo en cada paso), que tiene que devolver ≈ 1 − 1/R₀. Si el control no lo devuelve, el criterio está mal y no la física.

## Etapa 3 — Hipótesis (escrita antes de correr)

Hipótesis original del encargo:

- **H1.** Con movilidad alta el tamaño final coincide con la ecuación de Kermack–McKendrick, A = 1 − exp(−R₀·A) (A ≈ 0,94 para R₀ = 3), y el umbral simulado coincide con 1 − 1/R₀ = 0,667.
- **H2.** Con movilidad baja el tamaño final y el umbral de vacunación son menores que los de la fórmula.

Predicciones adicionales mías, más arriesgadas, para que el contraste tenga dientes:

- **H3.** El control "bien mezclado" (re-sorteo de posiciones) reproduce Kermack–McKendrick dentro del error estadístico. Si no, hay un bug.
- **H4.** El cruce entre los dos regímenes ocurre en v\* = vτ/r del orden de 1: espero que A esté en la mitad de su valor de campo medio para algún v\* entre 0,1 y 10.
- **H5.** Con v = 0 y k = 2 no hay epidemia (A ≈ 0), aunque el R₀ del primer infectado sea k·β/(β+γ) = 1,2 > 1. Motivo: con k < 4,51 el grafo de contactos no percola. O sea, "R₀ > 1" no alcanza en el espacio.
- **H6.** El R₀ empírico (contagios del primer infectado) crece con v desde 1,2 hasta 3.
- **H7.** A movilidad baja, el umbral simulado queda por debajo **también** de 1 − 1/R₀_empírico(v). Es decir, corregir R₀ por la movilidad no arregla la fórmula: falta el efecto de que el infectado queda rodeado de recuperados. De esta estoy menos seguro.
- **H8.** La curva A(v\*) es monótona creciente. Hay un antecedente (Rodríguez, Ghanbarnejad y Eguíluz 2019) que encuentra un efecto no monótono en un modelo parecido pero con recuperación en un solo paso; mi apuesta es que con tasas continuas y k = 2 no se ve. Con k = 6 no sé.

Qué refutaría la idea como tema de final: que A(v\*) sea plana (la movilidad no importa) o que el cruce dependa tanto de D_r o de k que no se pueda enunciar una conclusión simple.

---

## Etapa 4 — Simulación

Prototipo en Python con numba: `sim.py` (motor), `validar.py` (chequeos), `barridos.py` (corridas en paralelo), `figuras.py`. Datos crudos en `resultados/`, figuras en `figuras/`.

Validación antes de barrer (`validar.py`):

| Chequeo | Simulado | Teoría |
|---|---|---|
| Tamaño final, control bien mezclado, R₀ = 3 | 0,942 ± 0,003 | 0,9405 |
| R₀ de primera generación, v = 0 | 1,23 ± 0,02 | 1,2 |
| R₀ de primera generación, bien mezclado | 3,00 ± 0,06 | 3 |

Sensibilidad al paso: el tamaño final del control cambia menos de 0,01 entre Δt = 0,1 y 0,02. La **velocidad** de crecimiento inicial sí es sensible (con Δt = 0,05 el pico se atrasa ≈ 0,5τ respecto de la ODE), así que las curvas S, I, R de la figura 1 se corrieron con Δt = 0,01 y los barridos de tamaño final con 0,05.

Corridas:

- **A.** Tamaño final contra v\*, 24 valores de v\* (0, 22 entre 0,1 y 316, y el control), N = 10 000, 40 realizaciones cada uno. Variantes: D_r·τ = 0, 1, 10; k = 2, 6, 12; R₀ = 3 y 6; N = 40 000.
- **B.** Umbral de vacunación: 11 movilidades × 34 valores de p (0 a 0,825) × 24 realizaciones, para k = 2 y k = 6.
- **C.** R₀ de primera generación: 6000 realizaciones por movilidad, solo contagia el caso índice.
- **D.** Curvas S, I, R con N = 20 000.

## Etapa 5 — Medición

**Tamaño final contra movilidad** (`figuras/fig2_tamano_final_vs_movilidad.png`), base k = 2, R₀ = 3, D_r·τ = 1:

| v\* | 0 | 1 | 2,2 | 3,2 | 4,6 | 6,8 | 10 | 22 | 46 | 316 | bien mezclado |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A (mediana) | 0,003 | 0,006 | 0,035 | 0,20 | 0,63 | 0,78 | 0,85 | 0,915 | 0,934 | 0,939 | 0,938 |

Kermack–McKendrick: 0,9405. La mitad del valor de campo medio se cruza en v\* ≈ 4,0.

La duración de la epidemia tiene un máximo en el cruce: ≈ 15τ lejos de él y ≈ 47τ en v\* entre 3 y 5.

**Umbral de vacunación** (`figuras/fig3_umbral_vacunacion_k2_Dr1.png`), mismo caso:

| v\* | ≤ 2 | 3 | 5 | 8 | 12 | 20 | 50 | 150 | bien mezclado | 1 − 1/R₀ |
|---|---|---|---|---|---|---|---|---|---|---|
| p_c simulado | 0 | 0,14 | 0,42 | 0,52 | 0,58 | 0,61 | 0,63 | 0,645 | 0,646 | 0,667 |

El control devuelve 0,646 y no 0,667: es el sesgo del criterio "A < 0,05" (la curva teórica cruza 0,05 en p = 0,658) más el tamaño finito. El criterio se considera validado con un error sistemático de ≈ 0,02.

**R₀ de primera generación** (`figuras/fig4_R0_empirico.png`), k = 2: 1,21 (v\* = 0), 1,69 (v\* = 1), 2,28 (v\* = 3,2), 2,65 (v\* = 10), 2,9 (v\* ≥ 30).

**Curvas S, I, R** (`figuras/fig1_curvas_SIR.png`): el control cae sobre la ODE; al bajar la movilidad el pico se achata y se atrasa (pico de I ≈ 0,30 bien mezclado, 0,22 con v\* = 20, 0,09 con v\* = 8).

## Etapa 6 — Contraste con la hipótesis

| Hipótesis | Resultado |
|---|---|
| H1. Movilidad alta → Kermack–McKendrick y 1 − 1/R₀ | **Se cumple.** Desde v\* ≈ 50 el tamaño final está a menos de 0,01 de la ecuación y el umbral a menos de 0,04 de 1 − 1/R₀ (0,02 es sesgo del criterio). |
| H2. Movilidad baja → tamaño final y umbral menores | **Se cumple, y más fuerte de lo que decía:** por debajo de v\* ≈ 2 directamente no hay epidemia ni vacunando a nadie. |
| H3. El control reproduce la teoría | **Se cumple** (0,942 contra 0,9405). |
| H4. Cruce en v\* del orden de 1, entre 0,1 y 10 | **Se cumple** (v\* ≈ 4), pero le erré al detalle: no es un cruce suave, es abrupto. Con N = 40 000 es más abrupto todavía (A = 0,07 en v\* = 3,2 contra 0,20 con N = 10 000), lo que sugiere una transición con movilidad crítica v\*_c entre 3 y 4. No lo anticipé. |
| H5. v = 0, k = 2: sin epidemia aunque R₀ de primera generación > 1 | **Se cumple** (A = 0,003; R₀ medido 1,21). |
| H6. R₀ de primera generación crece de 1,2 a 3 | **Se cumple.** |
| H7. El umbral queda por debajo también de 1 − 1/R₀ de primera generación | **Se cumple, con margen grande.** En v\* = 3 el primer infectado contagia a 2,3 personas en promedio, la fórmula daría p_c ≈ 0,56 y el simulado es 0,14. En v\* = 2 contagia a 2 y no hay epidemia. |
| H8. A(v\*) monótona | **Se cumple** en todo lo corrido (k = 2, 6, 12). El efecto no monótono de Rodríguez et al. no aparece con tasas continuas, o es más chico que el ruido de estas corridas. |

Ninguna hipótesis quedó refutada. Lo que no predije fue lo abrupto del cruce.

## Etapa 7 — Modificación

¿La conclusión depende de los números elegidos a mano? (panel central y derecho de la figura 2)

| Variante | v\* donde A llega a la mitad | A con v = 0 |
|---|---|---|
| Base: k = 2, R₀ = 3, D_r·τ = 1 | 4,0 | 0,003 |
| D_r·τ = 0 (línea recta) | 3,1 | igual |
| D_r·τ = 10 (gira mucho) | 6,6 | igual |
| N = 40 000 | 4,3 | igual |
| R₀ = 6 | 3,0 | 0,004 |
| k = 6 | 1,8 | 0,02 |
| k = 12 | no hay cruce | 0,40 |

Lectura:

- **Lo que no depende de los números:** los dos extremos. A movilidad alta, todas las variantes llegan al valor de Kermack–McKendrick; el tamaño final nunca supera ese valor; y la curva es monótona.
- **Lo que sí depende:** dónde está el cruce (entre 1,8 y 6,6 en lo corrido) y cuánto se pierde en el extremo quieto. Con k = 12 el caso quieto ya tiene 40 % de epidemia: si el radio de contacto abarca muchos vecinos, el espacio importa menos.
- El ruido angular corre el cruce en un factor ≈ 2 entre D_r·τ = 0 y 10. Tiene sentido: lo que importa es cuánta gente **nueva** conoce un infectado antes de recuperarse, y girando mucho se vuelve sobre los mismos. v\* sola no es la variable que colapsa las curvas; no busqué cuál lo hace.
- Con k = 6 (por encima del umbral de percolación de discos, 4,51) tampoco hay epidemia en v = 0: la transmisión por vecino es β/(β+γ) = 1/3, y 6 × 1/3 = 2 no alcanza. El umbral de vacunación con k = 6 repite el mismo dibujo que con k = 2, corrido a movilidades menores (`fig3_umbral_vacunacion_k6_Dr1.png`).

## Etapa 8 — Generalización

La fórmula 1 − 1/R₀ cuenta contagios de **un** infectado y supone que cada nuevo infectado encuentra una población tan susceptible como la del primero. Eso solo es cierto si un infectado, antes de recuperarse, recorre varias decenas de radios de contacto (v\* ≳ 50 en el caso base). Si se mueve menos, los contagiados quedan rodeados por los mismos que ya se contagiaron, la cadena se corta sola y hace falta vacunar a menos gente; por debajo de una movilidad crítica de unos pocos radios de contacto por período infeccioso, la epidemia no prende aunque cada infectado contagie a más de uno.

En el espacio, el criterio "R₀ > 1" es necesario pero no suficiente. La movilidad es lo que convierte un problema de percolación (contactos fijos) en uno de campo medio (contactos renovados).

### Lo que no se comprobó

- Que el cruce sea una transición de fase en sentido estricto: haría falta escalar con N (solo hay dos tamaños) y medir fluctuaciones.
- Convergencia en Δt en el régimen de movilidad intermedia (solo se chequeó en el control).
- Período infeccioso fijo τ en vez de tasa γ.
- Partículas con volumen excluido o paredes en vez de bordes periódicos.
- El efecto no monótono de Rodríguez et al.: no apareció, pero no se buscó con su regla (recuperación en un paso) ni con estadística fina cerca de v\* ≈ 0,5.
- Qué combinación de v, D_r y k colapsa las curvas en una sola.
- El pico de infectados y el tiempo al pico se guardaron pero solo se miraron en las curvas de la figura 1.

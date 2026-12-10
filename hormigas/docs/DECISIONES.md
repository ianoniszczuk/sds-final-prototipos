# Decisiones del motor y del análisis

Registro de cada decisión que no está fijada en `CONSIGNA.md` o en el pizarrón: qué se
decidió, por qué, qué se probó y descartó, y qué conviene revisar entre todos o confirmar con
la cátedra. Las pruebas citadas están en `BITACORA.md` (entrada del 2026-12-09).

Unidades del motor: centímetros y segundos.

## 1. Llegada a una fuente o al hormiguero (el cambio que hace funcionar el modelo)

**Decisión.** Una hormiga llega cuando el punto está a menos del radio de visión
(r_v = 8 cm), en cualquier dirección. `CONSIGNA.md` proponía "cuando entra en el cono".

**Por qué.** Con la llegada por cono el modelo casi no trae comida. Las hormigas pasan de largo
la fuente cuando llegan con ella un poco de costado, y se forman lazos más allá de la fuente.
Comparación en el mismo caso (A, q₂ = 8, P_e = 0,02, 1 h, 5 semillas;
`analisis/variantes.py`, figura `variantes_caudal.png`):

| Variante | Q (s⁻¹) | Entregas en el estacionario |
|---|---|---|
| Consigna literal (t₀ = depósito, llegada por cono) | 0,94 ± 0,18 | 421 |
| t₀ = inicio del tramo, llegada por cono | 0,70 ± 0,17 | 421 |
| **Modelo final** (t₀ = depósito, llegada a d < r_v) | **25 ± 14** | **9185** |
| t₀ = inicio del tramo y llegada a d < r_v | 23 ± 10 | 12013 |

**Cómo explicarlo.** La fuente y el hormiguero se huelen a corta distancia en todas las
direcciones. Las feromonas, en cambio, solo se siguen hacia adelante.

## 2. Intensidad de la feromona: t₀ = instante del depósito (como la consigna)

**Decisión.** I_F(t) = I₀ · q_F · e^(−λ (t − t₀)), con t₀ el instante en que se depositó la
marca, como dice `CONSIGNA.md`. La marca se borra cuando I_F/I₀ < 1/1000, es decir a los
ln(1000·q)/λ segundos de depositada.

**Qué se probó.** El pizarrón dice que la feromona guarda "t₀" sin aclarar cuál. Se probó la
otra lectura: t₀ = instante en que la hormiga empezó el tramo. Así las marcas del principio del
viaje son más fuertes y el rastro R "apunta" a casa (es la regla del prototipo y de la hoja
escrita a mano). Con la llegada por cono pareció ayudar (351 contra 113 entregas en 20 min,
λ = 0,02, 1 semilla; `out/prueba1` y `out/prueba2`). Con la llegada a d < r_v no cambia el
caudal: 23 ± 10 contra 25 ± 14 (tabla de arriba). Se dejó la lectura de la consigna, que tiene
una regla menos que defender. La variante queda en el motor (`--t0-marca tramo`).

**Detalle a saber.** Con t₀ = depósito, a lo largo del rastro de una sola hormiga las marcas
más nuevas son las más lejanas a su origen. Lo que mantiene el sentido de la marcha es el cono:
la hormiga solo ve hacia adelante y, después de la media vuelta, recorre el rastro al revés.

## 3. Autonomía y regreso en línea recta

**Decisión.** Si un tramo (ida o vuelta) dura más que la autonomía T_a, la hormiga vuelve
al hormiguero en línea recta, sin depositar. Si tenía comida, la entrega igual. Al llegar
sale de nuevo y sortea su estado.

**Valor.** T_a = ln(1000)/λ = 138 s. Es la vida de una marca de calidad 1: después de ese tiempo, las marcas R que
dejó al salir ya se borraron y no las puede seguir para volver. Así no agrega un parámetro libre.

**Por qué hace falta.** Sin esta regla, una exploradora que no encuentra comida camina al
azar para siempre. Encontrar una fuente de 8 cm en un recinto de 25 m² le lleva del orden de
una hora, así que las exploradoras se acumulan perdidas y no hay estado estacionario.

**Cómo explicarlo.** Las hormigas reales integran el camino recorrido y saben volver en
línea recta (integración de camino).

**Revisar.** Es una regla que no está en el pizarrón. Va en la lista de cosas a confirmar.

## 4. Salida después de volver sin comida

**Decisión.** La hormiga que vuelve sin comida (por autonomía) sale de nuevo en una
dirección al azar, θ ~ U[−π, π]. La que entrega comida da media vuelta, como dice la consigna.

**Por qué.** Con media vuelta, la que se perdió vuelve a salir hacia el mismo lugar donde se
perdió. Se probó junto con el punto 1.

## 5. Cono de visión: 45° de apertura total

**Decisión.** Apertura total de 45° (±22,5°) y alcance de 8 cm, como dice el pizarrón.

**Probado.** Con ±45° (apertura de 90°) los resultados del sondeo con 1 semilla no fueron
mejores en forma consistente (`out/sondeo`, con la variante de t₀ de tramo). Se dejó la lectura
literal.

## 6. Valores de los parámetros fijos

| Parámetro | Valor | Criterio |
|---|---|---|
| I₀ | 1 | No cambia la dinámica: la dirección de K y el corte I/I₀ no dependen de I₀ |
| λ | 0,05 s⁻¹ | Vida media de 14 s; una marca de calidad 1 vive 138 s y una de calidad 64, 221 s. Un viaje directo dura d/v = 18 s, así que un rastro sobrevive si alguien lo recorre al menos cada ~2 min, y se olvida si se deja de usar |
| λ̃ | 0,2 cm⁻¹ | Una marca en el borde del cono (8 cm) pesa e^(−1,6) ≈ 0,2 de una pegada a la hormiga |
| α | 0,3 rad por paso | Var θ crece como n·α²/3 = 2 D_θ t, así que D_θ = α²/(6 dt) = 0,15 rad²/s: la exploradora mantiene el rumbo unos 1/D_θ ≈ 7 s (≈ 57 cm). Se mueve como una difusión con D = v²/(2 D_θ) ≈ 240 cm²/s y en la autonomía se aleja √(4 D T_a) ≈ 3,6 m, más que d = 1,5 m: puede llegar a las fuentes |
| τ | 0,5 s | Una marca cada v·τ = 4,25 cm: unas dos marcas de un mismo rastro dentro del cono de 8 cm |
| T_a | 138 s | ln(1000)/λ (punto 3) |
| d, L | 150 cm, 500 cm | De la consigna |
| N, v | 300, 8,5 cm/s | De la consigna |

**Probado con el modelo final** (A, q₂ = 8, P_e = 0,02, 1 h, 4 semillas por punto;
`out/sondeo3`). Q medio ± desvío entre semillas:

| | α = 0,15 | α = 0,3 | α = 0,6 |
|---|---|---|---|
| λ = 0,02 s⁻¹ | 31,9 ± 13,1 | 16,2 ± 5,2 | 22,8 ± 13,8 |
| λ = 0,05 s⁻¹ | 32,7 ± 13,6 | 23,2 ± 15,4 | 34,4 ± 12,3 |
| λ = 0,1 s⁻¹ | 20,9 ± 12,8 | 15,0 ± 14,1 | 32,0 ± 11,5 |

Ningún par da un régimen distinto: con 4 semillas las diferencias están dentro del desvío. Se
eligió el punto del medio, que se justifica con las escalas de la tabla de arriba. Con
λ = 0,1 hay el doble de abandonos (las marcas viven 69 s) y con λ = 0,02 los viajes son más
largos (⟨T_v⟩ de 32 a 53 s contra 20 a 36 s): quedan rastros viejos y largos.

Antes de llegar al modelo final (llegada por cono, t₀ de tramo) se sondearon λ, α y la
apertura del cono con 1 y 5 semillas (`out/sondeo`, `out/sondeo2`). Esos números no valen
para el modelo final.

**Revisar.** La sensibilidad a λ y α no se barrió con 20 semillas. Si preguntan, el sondeo de
arriba es lo que hay.

## 7. Paso temporal y tiempo simulado

**Decisión.** dt = 0,1 s (en un paso la hormiga avanza v·dt = 0,85 cm) y T_sim = 2400 s.

**Estudio de dt** (A, q₂ = 8, P_e = 0,02, 2400 s, 10 semillas; `analisis/dt.py`,
`out/analisis/dt.csv`). Para comparar con la misma física se mantiene D_θ = α²/(6 dt):
α = 0,3·√(dt/0,1).

| dt (s) | Q (s⁻¹) | Tiempo de cómputo por corrida |
|---|---|---|
| 0,05 | 28 ± 21 | 55 s |
| 0,1 | 22 ± 15 | 20 s |
| 0,25 | 1,1 ± 0,1 | 3 s |

Con dt = 0,25 s el seguimiento del rastro se rompe: en la semilla 1 hubo 562 llegadas a
una fuente contra 2981 con dt = 0,1. Entre 0,05 y 0,1 la diferencia está dentro del desvío
(el error del promedio es ≈ 7 y ≈ 5). Se eligió 0,1 s, el más grande que no cambia el resultado.
No se investigó en detalle por qué se rompe con 0,25 s.

**Tiempo simulado.** Se bajó de 3600 a 2400 s para que el barrido completo entre en unos
20 minutos. El transitorio dura unos 1200 s (ver `figuras.py`, estacionario) y el caudal se
ajusta en [1200, 2400] s. La barra de error la domina la diferencia entre semillas, no la
duración del tramo.

**Rendimiento.** Una corrida de 2400 s tarda entre 2 y 4 s sola, pero unos 14 s en promedio
cuando corren 10 a la vez (4 núcleos de rendimiento y 6 de eficiencia). El barrido corre varias
corridas por JVM (`Main --lote`) para no pagar el arranque de Java en cada una.

**Tamaño del barrido.** Para que el barrido entre en unos 20 minutos se usan
q₂ ∈ {1, 4, 16, 64} y 10 semillas por punto (720 corridas). Con 7 valores de q₂ y 20 semillas
el cálculo daba casi una hora. Un factor 4 entre valores de q₂ alcanza para ver cómo se mueve
el óptimo; con 10 semillas el error del promedio es un tercio del desvío.

## 8. Orden de las operaciones en un paso

Con el estado en t, para cada hormiga:
1. cada τ deposita (R a la ida, φ con la calidad de su fuente a la vuelta, nada si vuelve por
   autonomía);
2. llegadas;
3. autonomía;
4. θ(t+dt): ruido si es exploradora a la ida, ángulo de K si sigue un rastro, ruido si no hay
   marcas en el cono, rumbo al hormiguero si vuelve por autonomía.

Después todas avanzan con θ(t), r(t+dt) = r(t) + v (cos θ(t), sen θ(t)) dt, rebotan en las
paredes y toman θ(t+dt). La actualización es sincrónica.

## 9. Qué sigue cada hormiga

| Tramo | Exploradora | Explotadora |
|---|---|---|
| Ida (sin comida) | ruido U[−α, α]; deja R | K de las φ; ruido si no hay; deja R |
| Vuelta (con comida) | K de las R; ruido si no hay; deja φ con q de su fuente | igual |
| Regreso por autonomía | línea recta al hormiguero; no deja nada | igual |

## 10. Cell index method

Grilla de M × M celdas sobre el recinto, una por tipo de feromona. Para cada hormiga se
recorren solo las celdas que tocan el rectángulo que contiene a su cono. Con celdas de lado
≥ 8 cm (el radio del cono, la versión de la cursada) serían a lo sumo las 3 × 3 de alrededor,
576 cm² para un cono de 25 cm². Se usan celdas de 2 cm (M = 250): el rectángulo del cono toca
unas 20 celdas (≈ 80 cm²) y se descartan muchas menos marcas. Sobre la misma corrida de
1500 s: 26,5 s con celdas de 8 cm, 18,4 s con 4 cm y 11,0 s con 2 cm (`out/bench`, con la
máquina cargada). El conjunto de marcas sumadas es el mismo; solo cambia el orden de la suma. Las marcas vencidas se sacan al
recorrer cada celda y en un barrido completo cada 10 s.

Para no evaluar una exponencial temporal por marca, cada una guarda w = q·e^(λ(t₀ − T_ref)).
El factor e^(−λ(t − T_ref)) es común a toda la suma, así que no cambia la dirección de K.
El factor e^(−λ̃ d) sale de una tabla.

## 11. Salidas del motor (sin observables)

- `estatico.txt`: parámetros y posición y calidad de las fuentes.
- `eventos.txt`: un renglón por cambio de tramo: S (sale, con su estado e/E), F (llega a la
  fuente i), E (entrega de la fuente i), A (empieza a volver por autonomía) y V (vuelve sin
  comida). Son cambios de estado, como el color en el TP4: C(t) y T_v se calculan offline
  a partir de ellos.
- `estados.txt`: posición, dirección, estado, tramo y carga de cada hormiga cada dt₂.
- `feromonas.txt` (solo si se pide, para las animaciones): las marcas vivas cada dt_f.

**Reproducibilidad.** Con la misma semilla y los mismos parámetros, la corrida se repite exacta.
Escribir feromonas o estados más seguido no cambia nada. Cambiar T_sim sí cambia la realización:
el peso de cada marca es q·e^(λ(t₀ − T_sim/2)) (la referencia T_sim/2 evita números fuera de rango),
así que el redondeo depende de T_sim, y en un sistema caótico esa diferencia crece. Por eso las
animaciones (1200 s) no son las mismas realizaciones que las del barrido (2400 s); sus semillas se
eligieron aparte (`analisis/videos.py`). No se cambió el motor: la física es la misma y cambiarlo
invalidaría el barrido.

## 12. Observables

- **C(t)** y **Q**: Q es la pendiente de la regresión lineal de C(t), muestreada cada 10 s,
  en [T_trans, T_sim] = [1200 s, 2400 s]. El criterio para elegir T_trans está en
  `analisis/estacionario.py`.
- **T_v**: duración de cada tramo completo (ida S→F, vuelta F→E) que termina después de
  T_trans. Las idas que terminan en abandono no son viajes completos y no entran.
- **Barras de error**: desvío estándar entre realizaciones.
- **Estado estacionario de una realización** (agregado el 2026-12-09): f₂ = fracción de las
  entregas que vienen de F₂ en [T_trans, T_sim]. Solo F₁ si f₂ < 10 %, solo F₂ si f₂ > 90 %, las
  dos en el medio. El umbral es nuestro; con 5 % o 20 % el resultado con fuentes iguales no cambia
  (A, q₂ = 1, P_e = 0,3: 10 y 7 de 10 realizaciones en "las dos"). Con q₂ = 64 y P_e alto sí
  depende, porque f₂ queda entre 0,8 y 0,93. Se muestra cada realización además del conteo, porque
  el promedio de f₂ esconde los estados. Código: `analisis/figuras.py` (`estado`, `mapa_estados`).

## 13. Variantes probadas para el reparto entre fuentes (descartadas)

El 2026-12-09 se probó si cambiando reglas la colonia repartía mejor entre las fuentes
(`analisis/reparto.py`, detalle y números en `BITACORA.md`):

- **Autonomía 40 s** (`--autonomia 40`): casi todas las realizaciones reparten, pero la calidad
  casi no influye en a qué fuente van.
- **Elección proporcional del rastro** (`--eleccion proporcional`): al salir del hormiguero, la
  explotadora elige una marca φ cercana con probabilidad proporcional a su intensidad. Con autonomía
  40 s la calidad vuelve a pesar y Q tiene un máximo interior en A (barrido completo en
  `out/analisis/barrido_v2.csv`, `analisis/barrido.py --modelo v2`), pero con fuentes iguales se
  pierde el estado "las dos".
- **Espera en el hormiguero** (`--sin-marcas espera` y `espera_vuelve`): casi no llega comida.
- **λ = 0,02**: más realizaciones en una sola fuente.

Se mantiene el modelo de la consigna, que tiene los tres estados. Las opciones quedan en el motor
con valores por defecto que no cambian nada, para poder repetir la prueba.

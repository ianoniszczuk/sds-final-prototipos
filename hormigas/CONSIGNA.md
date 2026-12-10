# Simulación de Sistemas

## Trabajo Práctico Final: Colonia de hormigas con dos fuentes de comida

Consigna redactada a partir del plan acordado con la cátedra en el pizarrón (`pizarron/`) y de las correcciones de la primera parte del final. Reemplaza a `PLAN_PIZARRON.md` y resuelve las dudas que quedaban abiertas en `PLAN_ACORDADO.md`.

Lo que no quedó fijado en el pizarrón y se propone acá está marcado con **(propuesto)** y listado al final.

---

Una colonia de hormigas se comunica solo por feromonas. Cada hormiga que sale del hormiguero puede seguir el rastro que dejaron las demás o ignorarlo y explorar por su cuenta. Se pide implementar, estudiar y presentar un modelo de agentes off-lattice de esta colonia frente a dos fuentes de comida de distinta calidad, presentes desde el inicio, para responder:

> **Dadas las posiciones de las fuentes y sus calidades, ¿cuál es la probabilidad de explorar P_e óptima?**

"Óptima" se evalúa con dos criterios: el caudal de comida que llega al hormiguero y el tiempo de viaje de las hormigas.

Las simulaciones tendrán un dt fijo. La simulación debe generar un output en formato de archivo de texto con el estado del sistema (posición, dirección y estado de cada hormiga, y las feromonas activas), impreso cada dt₂ ≥ dt. Los módulos de análisis y de animación se ejecutan en forma independiente y toman esos archivos como input.

## Sistema

Recinto cuadrado de lado L con bordes reflectantes. El hormiguero está en el origen, r₀ = (0, 0). Hay dos fuentes de comida, F₁ y F₂, de calidades q₁ y q₂, ambas presentes desde t = 0 e inagotables. Las dos están a la misma distancia d del hormiguero.

Se estudian **dos disposiciones**, que se tratan como dos experimentos separados. Dentro de cada una, las posiciones no se modifican.

```
Disposición A (90°)                 Disposición B (180°)

      ● F₂ (q₂)
      |
      | d                           F₁ (q₁) ●————————○————————● F₂ (q₂)
      |                                         d         d
      ○————————● F₁ (q₁)
           d
```

- **A:** las fuentes forman un ángulo de 90° vistas desde el hormiguero. F₁ en (d, 0) y F₂ en (0, d).
- **B:** las fuentes forman un ángulo de 180°. F₁ en (−d, 0) y F₂ en (d, 0).

## Modelo

### Hormiga

Cada hormiga es un agente puntual con posición r, dirección θ y estado ε. Las N hormigas arrancan en el hormiguero con θ₀ ~ U[−π, π] y se mueven con rapidez constante v:

```
r(t + dt) = r(t) + v · (cos θ(t), sen θ(t)) · dt
```

**Estado.** Cada vez que una hormiga sale del hormiguero, sortea su estado: **exploradora** (e) con probabilidad P_e, **explotadora** (E) con probabilidad 1 − P_e. Lo conserva hasta volver al hormiguero.

**Dirección.**

```
θ(t + dt) = θ(t) + η,  η ~ U[−α, α]     si ε = e   (exploradora)
θ(t + dt) = ángulo de K(t)              si ε = E   (explotadora)
```

La exploradora hace una caminata con ruido angular uniforme de amplitud α e ignora las feromonas de fuente. La explotadora sigue la suma vectorial K(t) de las feromonas que ve.

**Ida y vuelta.** Al llegar a una fuente, la hormiga carga comida, da media vuelta y regresa al hormiguero. La vuelta es la misma situación invertida: sigue la suma vectorial de las feromonas de retorno. Vale para los dos estados. Al entregar en el hormiguero da media vuelta y vuelve a sortear su estado.

### Feromona

Cada feromona es una marca puntual que una hormiga deposita cada τ (intervalo entre depósitos). Tiene posición r_F, instante de depósito t_F, tipo y calidad:

| Tipo | Quién la deposita | Calidad de la marca | Quién la sigue |
|---|---|---|---|
| **R** (retorno) | La hormiga que salió del hormiguero y todavía no tiene comida | 1 | La que vuelve con comida |
| **φ** (fuente) | La hormiga que vuelve con comida de la fuente i | q_i | La explotadora que busca comida |

La intensidad decae exponencialmente:

```
I_F(t) = I₀ · q_F · e^(−λ·(t − t_F))
```

La marca se borra cuando I_F(t)/I₀ < 1/1000. Notar que τ (cada cuánto se deposita) y el tiempo de vida de la marca (fijado por λ y el corte) son cosas distintas.

### Suma vectorial

```
K(t) = Σ_F  I_F(t) · e^(−λ̃·d(H,F)) · (r_F − r_H) / d(H,F),      d(H,F) = |r_F − r_H|
```

La suma recorre las feromonas del tipo que corresponde (φ a la ida, R a la vuelta) dentro del **cono de visión** de la hormiga H: 45° de apertura y 8 cm de radio. Cada marca aporta un vector unitario que apunta de la hormiga a la marca, pesado por su intensidad y atenuado con la distancia. λ̃ (atenuación espacial) es distinto de λ (decaimiento temporal).

Si no hay ninguna marca del tipo buscado en el cono, la hormiga se mueve como una exploradora (ruido U[−α, α]) hasta volver a ver alguna **(propuesto)**.

Una hormiga llega a una fuente o al hormiguero cuando lo tiene dentro de su cono de visión **(propuesto)**. Las fuentes, el hormiguero y las hormigas no tienen radio propio: no son parámetros del modelo.

La búsqueda de las marcas dentro del radio de 8 cm se resuelve con el cell index method.

## Parámetros

### Variables (inputs)

| Parámetro | Valores |
|---|---|
| Disposición de las fuentes | A (90°) y B (180°) |
| Calidad q₂, con q₁ = 1 fijo | 1, 2, 4, 8, 16, 32, 64 (el barrido usa 1, 4, 16, 64 por tiempo de cómputo; ver `docs/DECISIONES.md` §7) |
| Probabilidad de explorar P_e | 0,005; 0,01; 0,02; 0,05; 0,1; 0,2; 0,3 **(propuesto)** |

P_e se barre en forma discreta, con unos pocos valores representativos del rango (0; 0,3), no como un continuo. Si el óptimo cae entre dos valores, se puede agregar alguno intermedio en esa zona.

### Fijos

| Parámetro | Valor |
|---|---|
| N, cantidad de hormigas | 300 |
| v, rapidez | 8,5 cm/s |
| Cono de visión | 45°, 8 cm |
| Corte de la feromona | I/I₀ < 1/1000 |
| q₁ | 1 |
| d, distancia hormiguero–fuente | 1,5 m **(propuesto)** |
| L, lado del recinto | 5 m **(propuesto)** |
| I₀, λ, λ̃, α, τ | A definir y justificar en la presentación |

### De la simulación

dt, dt₂, T_sim y cantidad de realizaciones. Justificar dt y verificar que T_sim alcanza el estacionario. Usar al menos 10 realizaciones por punto **(propuesto)**.

## Observables

- **Comida acumulada C(t):** suma de las entregas en el hormiguero hasta t, cada una pesada por la calidad q_i de la fuente de la que viene.
- **Caudal estacionario Q:** pendiente de C(t) en el tramo estacionario, C ≈ Q·t, obtenida por regresión lineal. Es el observable escalar principal.
- **Tiempo de viaje T_v:** tiempo entre dos cambios de tramo de una hormiga. Se registran por separado la ida (hormiguero → fuente i) y la vuelta (fuente i → hormiguero). El escalar es ⟨T_v⟩ en el estacionario.
- **Estado estacionario (propuesto, 2026-12-09):** fracción f₂ de las entregas que vienen de F₂ en el estacionario. Cada realización termina en solo F₁ (f₂ < 10 %), las dos o solo F₂ (f₂ > 90 %); se cuenta cuántas realizaciones terminan en cada estado en función de P_e y q₂. Responde lo que esperaba el profesor: según P_e y la intensidad de la feromona de cada fuente, la colonia se estabiliza en una, en la otra o en las dos.

## Puntos a resolver

Para cada estudio se debe mostrar una animación característica, la evolución temporal del observable primario, y explicitar cómo se calcula el observable escalar que se usa después contra el input.

**a)** Implementar el modelo. Mostrar animaciones características de las disposiciones A y B donde se vean las hormigas, las fuentes, el hormiguero y los dos tipos de feromona. Como control, simular una sola fuente y verificar que se forma el rastro.

**b)** Graficar C(t) para casos representativos de cada disposición. Identificar el transitorio y el tramo estacionario, y explicitar el criterio con el que se elige el tramo de la regresión lineal que da Q.

**c)** Para cada disposición, graficar Q en función de P_e con barras de error, una curva por cada q₂. Determinar la P_e óptima por caudal, P_e*(q₂), como el máximo de Q. Si para algún q₂ la curva es monótona y el óptimo queda en un borde del rango, reportarlo así.

**d)** Para cada disposición, mostrar el histograma de T_v de un caso representativo, con ⟨T_v⟩ marcado. Graficar ⟨T_v⟩ en función de P_e con barras de error, una curva por cada q₂. Determinar la P_e óptima por tiempo de viaje como el mínimo de ⟨T_v⟩ y compararla con la del punto c). Indicar qué definición de T_v se usa (ida, vuelta o ambas) y si la elección cambia el resultado.

**e)** Graficar P_e* en función de q₂ para las dos disposiciones en una misma figura **(propuesto)**. Discutir cómo depende la exploración óptima de la calidad y del ángulo entre las fuentes.

**f) Opcional.** Fuentes agotables: las dos fuentes arrancan con la misma cantidad de comida M y distinta calidad. El observable pasa a ser el tiempo hasta que se agotan, en función de P_e. Agrega un parámetro (M).

**g) Opcional.** Repetir c) con otra distancia (por ejemplo, F₂ al doble de distancia que F₁) como un experimento aparte.

## Entregables

a- Presentación oral de 20 minutos con las secciones indicadas en las guías de formato de la cátedra, seguida de preguntas sobre el análisis, el código y los contenidos teóricos empleados.

b- El documento de la presentación en formato pdf, con links explícitos a las animaciones.

c- El código del motor de simulación y el código de análisis de resultados.

## Propuesto y sin confirmar con la cátedra

1. **Qué hace una explotadora sin feromonas en el cono.** El pizarrón no lo define y con K = 0 no hay dirección. Se propone que camine como exploradora.
2. **Cuándo una hormiga "llega"** a una fuente o al hormiguero. Se propuso primero usar el cono de visión; con esa regla casi no hay entregas (Q = 0,94 ± 0,18 contra 25 ± 14). El motor usa la distancia: llega si está a menos de r_v = 8 cm, en cualquier dirección. Detalle en `docs/DECISIONES.md` §1.
3. **Apertura del cono.** El pizarrón dice 45°; el prototipo usaba ±45°. Definir si 45° es la apertura total o la semiapertura.
4. **d = 1,5 m y L = 5 m**, tomados del prototipo. La distancia igual para las dos fuentes es el punto de partida elegido; no la fijó la cátedra.
5. **P_e es el eje de los gráficos**, barrido en valores discretos. Confirmado por el grupo el 2026-12-08; sale de la pregunta y de los gráficos del pizarrón (Q y ⟨T_v⟩ contra P_e).
6. **Punto e)**, la cantidad mínima de realizaciones y los valores concretos de P_e: no están en el pizarrón. Los valores de P_e son los del barrido del prototipo más el extremo 0,3.
7. **Riesgo.** En el prototipo anterior (otro modelo de feromona, `VEREDICTO.md`), el máximo de recolección en función de la exploración apareció solo cuando la fuente rica llegaba después. Con las dos fuentes desde t = 0 no está comprobado que Q(P_e) tenga un máximo interior. **Resultado (2026-12-09):** con el modelo nuevo tampoco aparece; el máximo está en el borde inferior del rango (P_e = 0,005–0,01). Ver `BITACORA.md`.
8. **Autonomía T_a = ln(1000)/λ = 138 s** (agregada por el grupo). Una hormiga cuyo tramo dura más que eso vuelve al hormiguero en línea recta, sin dejar marcas. Sin ella las exploradoras perdidas caminan para siempre. No es un parámetro nuevo: es la vida de una marca de calidad 1. `docs/DECISIONES.md` §3.
9. **Salida sin comida** (agregada por el grupo). Una hormiga que vuelve sin comida sale de nuevo con dirección al azar y vuelve a sortear e o E. `docs/DECISIONES.md` §4.
10. **t₀ de la intensidad** es el instante en que se deposita cada marca, como dice la consigna. Se probó t₀ = inicio del tramo y no cambia nada importante. `docs/DECISIONES.md` §2.
11. **Valores de I₀, λ, λ̃, α, τ** elegidos por el grupo: 1; 0,05 s⁻¹; 0,2 cm⁻¹; 0,3 rad; 0,5 s. Justificación y sondeo en `docs/DECISIONES.md` §6.
12. **P_e = 0** se corre como referencia (sin exploradoras), además del rango de la tabla.
13. **Estados estacionarios** como observable (agregado por el grupo el 2026-12-09, a pedido del profesor). Umbral del 10 % elegido por nosotros; ver `docs/DECISIONES.md` §12.
14. **Variantes del modelo descartadas** (autonomía 40 s, elección proporcional del rastro, espera en el hormiguero, λ = 0,02): quedan como opciones del motor sin efecto por defecto. `docs/DECISIONES.md` §13.

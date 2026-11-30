# Veredicto — hormigas y estrategia de errores

## Estado actual (motor v2, confirmado con 10 semillas, 2026-11-30)

Con las reglas de AntSimulator, fuentes a 1,5 m y 3 m, y una probabilidad p
de salir a explorar, **el máximo de recolección existe y está fuera de las
barras de error**. Comida acumulada en 120 min: máximo en p = 0,02, +32 % con
q₂/q₁ = 4 y ×2,5 con q₂/q₁ = 8. A p = 0 la colonia queda atrapada (0 de 20
corridas mudadas a los 60 min). Con una fuente explorar siempre resta. Con
q₂/q₁ = 2 no hay máximo (4 semillas), como predice q₂/q₁ > 2,4.

Reservas:
- La posición del máximo depende de qué se mide. La recolección final se
  maximiza con p cada vez más chico cuanto más largo es el horizonte (0,02 a
  los 60 min; 0,005–0,01 a los 120). La comida acumulada es la medida que
  conviene llevar al pizarrón.
- p es un agregado; las perillas de ruido propias de AntSimulator no producen
  mudanza en este escenario.
- Sin barrer: N, autonomía, k, θ.

Detalle en las dos últimas secciones de `BITACORA.md` y en
`figuras/fig9_v2_confirmacion.png`.

**Todo lo que sigue es del prototipo v1 y quedó superado.**

## En una línea

El máximo de recolección a ruido intermedio **aparece, pero con condiciones**,
y la pregunta tal como estaba escrita (dos fuentes fijas, "ruido óptimo") no
se sostiene. Lo que sí es robusto es otra cosa: un umbral de ruido en el que
la colonia atrapada se muda a la fuente mejor.

## Evidencia

Todo con N = 200, d₂/d₁ = 2, 6 realizaciones por punto (4 en las variantes),
T = 24000 pasos. Tablas en `datos/exp2_tabla.txt` y `datos/exp3_tabla.txt`.

| Qué | Resultado | Figura |
|---|---|---|
| Atrapamiento a ruido 0 (rica aparece después) | Φ = 0 en 6 de 6, R = 10,53 | `fig2_phi_chi.png` |
| Máximo de R, regla del máximo, def. 2 al salir | q₂/q₁ = 12: 23,07 (×2,2). q₂/q₁ = 6: 9,61 (no supera). q₂/q₁ = 4: no | `fig3_calidades.png` |
| Máximo de R, regla proporcional, def. 2 al salir | q₂/q₁ = 4: 13,95 (+39 %). q₂/q₁ = 6: 20,78 (×2,1) | `fig5_variantes.png` |
| Ruido en todo el rastro | Solo supera R(0) con def. 1 y q₂/q₁ = 12 (14,07) | `fig3b_calidades_todo.png` |
| Dos fuentes desde t = 0, q₂/q₁ = 6 | Sin máximo en el promedio; la rica gana sola en 3–5 de 6 | `fig1b_recoleccion_estatico.png` |
| Control con una fuente | R decrece siempre (4 variantes) | `fig1_recoleccion.png` |
| χ = N·Var temporal de Φ | Sin pico; crece con el ruido | `fig2b_phi_chi_Q12.png` |
| Varianza de Φ entre realizaciones | Pico en el umbral | `fig2b_phi_chi_Q12.png` |
| Otro ángulo (θ = 180°) | Mismo umbral y máximo | `fig5_variantes.png` |

## Las dos definiciones de ruido

| | Def. 1 (η angular) | Def. 2 (probabilidad p) |
|---|---|---|
| Nitidez del máximo | Pico en un solo punto (η = 2) | Pico más ancho, con realizaciones bimodales en el umbral |
| Dónde cae el umbral | Siempre η ≈ 2 rad: es el cono de los sensores (±60°) | Se corre con la calidad: 0,5 / 0,3 / 0,17 |
| Significado en el pizarrón | "Ancho del error angular" | "Fracción de decisiones en las que la hormiga ignora el rastro" |
| Comparación con TP2 | Misma fórmula que Vicsek | Otra distribución de ruido; se compara igual vía Φ y umbral |

Recomiendo la 2. La 1 se parece más al TP2 en la fórmula, pero su resultado
principal es un parámetro del sensor.

## Qué no se comprobó

- Dependencia con N, λ, tamaño del recinto L y horizonte T. Cerca del umbral
  las realizaciones son bimodales: con T más largo el umbral puede correrse.
- d₂/d₁ distinto de 2, y el reescalado de distancia y rapidez a la vez.
- Regla proporcional con ruido en todo el rastro, con la def. 1, o con otros
  k y exponente (usé k = 0,5, n = 2 sin barrer).
- Tiempo de mudanza contra ruido.
- π₂ = 0,4 en la fórmula de p_c está ajustado a los tres umbrales, no medido
  aparte.
- Grilla fina: el máximo de la def. 1 es un solo punto de la grilla.

## Riesgos de llevar este tema al final

1. **Depende de parámetros de escenario**, que es lo que no querías. Que el
   ruido convenga depende de la ventaja de la rica, del tamaño del recinto
   (cuánto tarda en volver una hormiga errada) y de la regla de elección. Se
   puede convertir en resultado ("diagrama: para qué ventaja conviene el
   error"), pero suma un segundo parámetro.
   Las animaciones lo muestran: con la regla del máximo, en el ruido donde
   R es máximo (p = 0,3) la colonia ya está casi toda dispersa antes de que
   aparezca la rica (13 % en el rastro). No es "una colonia atrapada que
   escapa". Con la regla proporcional y p = 0,05 se parece más, pero la mitad
   ya está explorando. Ver el agregado al final de `BITACORA.md`.
2. **Muchas reglas.** El modelo tiene cinco reglas y unos diez parámetros
   fijos, más que Vicsek. Te van a preguntar por cada uno.
3. **Reglas agregadas para que funcione**: la elección en anillo al salir, ver
   la comida a distancia, la vuelta en línea recta. Son defendibles, pero son
   decisiones mías y hay que poder justificarlas.
4. **La transición es brusca y no vuelve atrás.** No hay χ con pico como en
   el TP2; el análogo es la varianza entre realizaciones, que pide muchas
   realizaciones.
5. **Costo de cómputo.** En Python, una corrida tarda unos 5 s. Un barrido de
   producción serio pide un motor más rápido (Java, como los TPs).
6. **Novedad.** La mudanza por ruido en ambiente cambiante está en Dussutour
   et al. (2009). Es una reproducción con agentes, no un resultado nuevo.

## Subtemas

- **Hormigas perdidas:** en este modelo son el costo del ruido, no un
  fenómeno aparte. Como tema propio pide otro modelo (sin integración de
  camino). No lo recomiendo como subtema.
- **Espirales de la muerte:** se replican con reglas mínimas, pero en ≈5 % de
  las corridas, todo-o-nada, con el radio fijado por el recinto, y no
  aparecieron a η = 0. Es un trabajo aparte y más riesgoso que este.

## Temas teóricos que pueden preguntar en la clase oral

- Autómatas off-lattice: modelo de Vicsek, ruido uniforme, parámetro de orden,
  transición orden-desorden, efecto de tamaño finito.
- Cell index method: por qué una grilla, complejidad, elección del tamaño de
  celda (acá la grilla guarda el campo en vez de vecinos).
- Estado estacionario: cómo se elige la ventana, transitorio, barra de error
  entre realizaciones contra fluctuación temporal.
- Transiciones de primer orden contra continuas: biestabilidad, histéresis,
  por qué χ temporal no sirve acá (Beekman et al. 2001 es el ejemplo en
  hormigas).
- Paso temporal: elección de Δt frente a v y Δx; actualización sincrónica.
- Si entra difusión: Euler explícito, estabilidad D·Δt/Δx² ≤ 1/4 en 2D, por
  qué se rompe.
- Autómatas celulares: el campo de feromona con evaporación es uno; diferencia
  entre regla local en grilla y agentes off-lattice.
- Realimentación positiva y elección colectiva: función de Deneubourg, por qué
  el exponente 2 atrapa y el 1 no.
- Adimensionalización: qué grupos mandan (a, λτ, L/d) y cómo se comprueba.
- Peatones y granulares: por qué acá no hay volumen excluido y qué cambiaría
  (congestión en el rastro).

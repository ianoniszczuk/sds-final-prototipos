# Prompt: TP Final de Simulación de Sistemas — hormigas y "estrategia de errores"

Copiar todo lo que sigue en una sesión nueva, abierta en la carpeta `simulacion-de-sistemas`.

---

Quiero definir el plan de trabajo de mi TP Final de Simulación de Sistemas (ITBA). Ya elegí una idea candidata y necesito que me ayudes a cerrarla: sistema, modelo, parámetros, observables, pregunta e hipótesis. Después quiero comprobar con un prototipo rápido que el fenómeno aparece, antes de presentárselo a los profesores.

## Contexto de la materia y del final

- La modalidad del final está en `FINAL/Modalidad Examen Final SdS20262QS2.pdf`. Leela primero.
- Tiene tres partes. Primero, un plan de trabajo que presento **en el pizarrón, sin computadora**: el problema, la metodología de simulación y los observables. Una vez acordado, tengo dos semanas para desarrollarlo y el tema no se puede cambiar. Segundo, una clase oral sobre la teoría de la materia que usa el TP. Tercero, una presentación de 20 minutos con diapositivas, motor de simulación y código de análisis.
- Los temas de la cursada son: autómatas celulares, agentes off-lattice (Vicsek, cell index method), dinámica molecular dirigida por eventos y por paso temporal (integradores), medios granulares y dinámica peatonal. El TP tiene que apoyarse en esas metodologías. Mis TPs anteriores están en `TP2/`, `sds-tp3/`, `TP4/` y `TP5/`; miralos para ver el estilo de motor, análisis y presentación que espera la cátedra.
- Los profesores me pidieron cinco cosas: **sistema, modelo, parámetros (fijos y variables), observables y conclusión**. Me recomendaron partir de una pregunta, elegir los observables que mejor la responden y recién después fijar los parámetros. También me pidieron simplificar: pocas variables, para que se entienda qué significa cada una. El tipo de pregunta más fácil de responder es "quiero ver la injerencia de X sobre Y".

## La idea

**Sistema:** una colonia de hormigas que forrajea entre un hormiguero y dos fuentes de comida. Una fuente es pobre y está cerca; la otra es rica y está lejos. Las hormigas se comunican solo por feromonas.

**Pregunta:** ¿existe un nivel óptimo de error individual? Es decir, ¿una colonia de hormigas que siguen el rastro de forma imperfecta recolecta más que una colonia de hormigas que lo siguen perfecto?

**Hipótesis:** la comida recolectada por unidad de tiempo, en función del ruido η con que cada hormiga sigue el rastro, tiene un máximo en un valor intermedio.

- Con η cercano a 0, la colonia queda atrapada en la primera fuente que encuentra (la cercana y pobre) y no descubre la rica.
- Con η alto, nadie sigue ningún rastro, no se forma camino y la recolección cae al nivel de una búsqueda al azar.
- Con η intermedio, las hormigas que se desvían descubren la fuente rica y el refuerzo por feromona hace que la colonia se mude.

## El ruido: dos definiciones, a comparar

Quiero plantear el ruido de dos formas, probar las dos en el prototipo y quedarme con una:

1. **Amplitud del ruido angular.** En cada actualización de dirección se suma un ángulo uniforme en [−η/2, η/2], igual que en Vicsek. Con η = 2π la hormiga camina al azar.
2. **Probabilidad de ignorar la feromona.** En cada actualización, con probabilidad p la hormiga no mira el rastro y mantiene su dirección (o elige una al azar); con probabilidad 1 − p sigue el rastro sin error.

Para elegir, quiero saber con cuál de las dos el máximo es más nítido, cuál tiene un significado más claro en el pizarrón y cuál se compara mejor con el TP2.

## Simulación de referencia: AntSimulator

Hay una simulación abierta de hormigas con feromonas: https://github.com/johnBuffer/AntSimulator (C++, licencia MIT). El motor del final lo tengo que escribir yo, así que sirve como referencia de reglas, no para copiar código. Leé `include/simulation/ant/ant.hpp`, `ant/worker.hpp` y `world/world_grid.hpp`. Lo que encontré en una primera lectura, a verificar:

- **Cómo se encuentra la primera fuente.** Las hormigas salen del hormiguero con dirección al azar y avanzan en línea recta a rapidez constante. Si no detectan ningún marcador, mantienen la dirección y solo le suman un ruido angular chico (±0,02π cada 0,25 s). Rebotan en las paredes. Es decir, la exploración inicial es una caminata persistente, separada del seguimiento de rastro. Además, si la comida cae dentro del cono de detección, van directo a ella.
- **Detección.** Cada hormiga muestrea 32 puntos al azar dentro de un cono de ±90° y hasta cierta distancia, y gira hacia el punto de mayor intensidad.
- **Ya tiene las dos formas de ruido.** `direction_noise_range` es la amplitud del ruido angular (mi definición 1). `liberty_coef` es una probabilidad, distinta para cada hormiga, de cortar el muestreo antes de tiempo y quedarse con un rastro que no es el mejor (parecido a mi definición 2).
- **Intensidad del marcador.** Lo que deposita cada hormiga decae exponencialmente con el tiempo desde que salió del hormiguero o de la comida. Eso crea un gradiente que apunta al origen.
- **Diferencia importante con lo que necesito.** El depósito no se suma: cada celda guarda el máximo entre lo que tenía y lo nuevo. Y la evaporación es lineal, sin difusión. Entonces en AntSimulator más hormigas no hacen un rastro más fuerte. Mi hipótesis depende del refuerzo (más hormigas, más feromona, más hormigas), así que probablemente necesite depósito aditivo. Hay que decidirlo con cuidado.
- **Cosas a descartar:** peleas, soldados, varias colonias, marcadores repelentes, autonomía y muerte de hormigas.

## Modelo tentativo (a discutir, no está cerrado)

- Agentes off-lattice con rapidez constante, al estilo Vicsek.
- Una grilla con dos campos de feromona: uno que marca el camino a casa y otro que marca el camino a la comida. Los campos evaporan con tasa λ. La difusión es opcional; si se incluye, es la ecuación ∂c/∂t = D∇²c − λc discretizada, con condición de estabilidad sobre D·Δt/Δx² si se integra con Euler explícito.
- Cada hormiga tiene dos estados: buscando o volviendo con comida. Deposita la feromona del estado opuesto al que sigue y gira hacia la mayor concentración que detecta adelante.
- La cantidad de feromona que deposita al volver depende de la calidad de la fuente.
- Sin feromona a la vista, la hormiga hace una caminata persistente que no depende de η. Así η mide solo el error al seguir el rastro, y la colonia puede encontrar la primera fuente también con η = 0.

**Geometría fija.** No alcanza con fijar las distancias d₁ y d₂ al hormiguero: también importa dónde está una fuente respecto de la otra. Si la fuente 2 queda detrás de la fuente 1, o cerca del camino que va a la 1, una hormiga que sigue ese rastro puede terminar en la 2 con solo desviarse un poco, y eso distorsiona el resultado. Por eso las posiciones de las dos fuentes son parámetros fijos: hormiguero en el centro y fuentes separadas por un ángulo θ visto desde el hormiguero (por ejemplo 90° o en lados opuestos). La condición a cumplir es que el camino a la fuente 1 no pase dentro del radio de detección de la fuente 2. Conviene comprobar con un segundo valor de θ que la conclusión no cambia.

**Bordes.** Hay que decidir qué pasa cuando una hormiga llega al borde del recinto: si rebota, o si sale y se cuenta como perdida (ver subtema 1).

**Parámetro variable:** η (o p). Como extensión, ver si el óptimo se corre con el tamaño de la colonia N o con la evaporación λ.

**Parámetros fijos:** N, rapidez, λ, depósito, posiciones de las fuentes (distancias d₁ y d₂, ángulo θ), tamaño del recinto y calidades (q₁ y q₂).

## Observables y comparaciones

- **Recolección:** comida que entra al hormiguero por unidad de tiempo, en estado estacionario, contra η.
- **Parámetro de orden Φ:** fracción del flujo de hormigas que usa la fuente rica (o la asimetría entre fuentes).
- **Susceptibilidad χ.** En el TP2 usé χ = N·Var(va), la varianza temporal del parámetro de orden en el estacionario, cuyo máximo ubica el ruido crítico η_c. Está definida en `TP2/CONTEXT.md` y `TP2/DECISIONES.md`. Quiero el análogo acá: χ = N·Var(Φ) contra η. Me interesa ver si tiene un máximo y si ese máximo cae cerca del η que maximiza la recolección. Es una hipótesis, no un resultado que dé por hecho.
- **Tiempo de mudanza:** cuánto tarda la colonia en pasar a la fuente rica, si lo hace.

Contra qué comparar:

- **Óptimo teórico:** toda la colonia explotando la fuente rica sin perder tiempo, del orden de N·q₂/τ₂, con τ₂ el tiempo de ida y vuelta.
- **Piso:** recolección sin feromona, con hormigas que solo caminan al azar.
- **Barrido de ruido:** ruidos bajos, medios y altos, con varias realizaciones y barras de error como en el TP2.

**La existencia del máximo tiene que ser un resultado del modelo y no de los números que elegí.** Dónde cae el máximo y cuánto vale sí va a depender de las calidades y las distancias; lo que no puede pasar es que exista solo para una combinación puntual. Para mostrarlo:

- Expresar los parámetros en grupos adimensionales: combinaciones sin unidades que son las que realmente importan, como la densidad ρ = N/L² en el TP2. Acá serían d₂/d₁, q₂/q₁ y λ·d/v (cuánto se evapora el rastro durante un viaje). Si duplico la distancia y la rapidez a la vez, el resultado no debería cambiar.
- Repetir el barrido de η con al menos otra combinación de q₂/q₁ y d₂/d₁ y ver si el máximo sigue existiendo.
- **Control con una sola fuente:** ahí el ruido debería perjudicar siempre. Si se cumple, el máximo con dos fuentes se debe a la exploración.

## Subtema 1: hormigas perdidas

Es un tema separado de las espirales. Llamo **hormiga perdida** a la que sale del hormiguero y no puede volver. Quiero saber con qué frecuencia pasa y qué variables lo fomentan o lo evitan.

- **Cómo contarlas.** Mi primera idea es contar las hormigas que cruzan el borde del recinto. El problema es que esa cuenta depende del tamaño del recinto. Una alternativa que no depende de eso es contar las hormigas que superan un tiempo dado sin pasar por el hormiguero. Evaluá las dos y proponé cuál usar.
- **Observable:** tasa de hormigas perdidas (por unidad de tiempo, o como fracción de las salidas del hormiguero) en función del ruido.
- **Relación con la pregunta principal.** Sería el costo del ruido: más ruido descubre más fuentes, pero también pierde más hormigas. Si es así, la curva de recolección y la de hormigas perdidas, juntas, muestran el compromiso.
- AntSimulator elimina a las hormigas que salen del mapa y les pone una autonomía máxima; sirve como referencia.

## Subtema 2: espirales de la muerte

Es otro tema, separado del de hormigas perdidas. Me interesan los círculos o espirales de la muerte (*ant mills*): hormigas que siguen la feromona de la que va adelante, cierran un bucle y giran sin ir a ningún lado. Se observan en hormigas legionarias, que son casi ciegas. No sé todavía si es un subtema de este trabajo o un trabajo entero, pero quiero analizarlo.

La relación con la pregunta principal: la espiral sería el caso extremo de seguir el rastro demasiado bien. Con ruido bajo, la colonia puede quedar atrapada en la fuente pobre o, peor, en un bucle que no lleva a nada. El ruido sería lo que permite escapar.

Lo que quiero saber:

- **Si se puede replicar** en el modelo y con qué reglas mínimas. Sospecho que aparece más fácil con una sola feromona que las hormigas depositan y siguen, sin gradiente hacia el hormiguero.
- **Con qué frecuencia se forma:** fracción de realizaciones en las que aparece una espiral, en función del ruido y de la cantidad de hormigas.
- **Por qué se forma** y qué variables la fomentan o la evitan.
- **Cuánto dura:** tiempo de vida de la espiral contra el ruido.
- **Cómo medirla.** Una opción es un parámetro de orden de rotación (momento angular normalizado de las hormigas respecto del centro del grupo), análogo a la polarización va de Vicsek. Otra es la fracción de hormigas que lleva mucho tiempo sin pasar por el hormiguero ni por la comida.
- **Por qué la evolución toleraría esto.** La idea a poner a prueba es un compromiso: seguir el rastro con mucha fidelidad hace eficiente a la colonia casi siempre, y la espiral es el costo raro de esa fidelidad. La simulación puede mostrar ese compromiso (recolección contra probabilidad de espiral, ambas en función del ruido), pero no puede demostrar por qué evolucionó así; eso queda como interpretación.

Cuidado con un riesgo: que el tamaño y la existencia de la espiral salgan de la geometría de los sensores (ángulo y distancia de detección) y no del ruido. Buscá bibliografía sobre *ant mills* y sobre estados de rotación (*milling*) en modelos de partículas autopropulsadas, y verificala.

## Lo que necesito de esta sesión

1. **Cuestionar el planteo.** Decime qué puntos están flojos antes de construir nada. En particular:
   - Depósito aditivo o máximo, como en AntSimulator. ¿Cuál hace falta para que exista el efecto de quedar atrapada en la fuente pobre?
   - ¿La caminata persistente sin feromona alcanza para separar "descubrir" de "equivocarse", o las dos cosas se mezclan igual?
   - ¿Qué condiciones tienen que cumplir q₁, q₂, d₁ y d₂ para que el problema no sea trivial? Si la fuente rica se descubre siempre antes que la pobre, no hay nada que estudiar.
2. **Cerrar las cinco cosas** (sistema, modelo, parámetros, observables, conclusión esperada) en una versión que entre en un pizarrón.
3. **Armar un prototipo rápido** en Python, descartable, con las dos definiciones de ruido, para ver si aparece el máximo en la curva de recolección. Pocas realizaciones, sin optimizar. Si no aparece, quiero saberlo ahora y entender por qué.
4. **Listar los riesgos** de llevar esto al final y qué temas teóricos de la materia me pueden preguntar en la clase oral.

## Método de trabajo interno: las 8 etapas

No lo pide la consigna, pero quiero ordenar el desarrollo con las ocho etapas que usa el canal Primer en sus simulaciones. Llevá un registro breve de cada una en `FINAL/hormigas/BITACORA.md`:

1. **Pregunta intuitiva:** el fenómeno dicho en una línea.
2. **Modelo mínimo:** agentes, ambiente y las pocas reglas necesarias.
3. **Hipótesis:** qué debería pasar, escrito antes de correr nada.
4. **Simulación:** dejar interactuar a los agentes muchas iteraciones.
5. **Medición:** registrar y graficar el comportamiento agregado.
6. **Contraste:** comparar el resultado con la hipótesis.
7. **Modificación:** cambiar parámetros o reglas y repetir.
8. **Generalización:** el principio que explica lo que se vio.

La etapa 3 es la que más me importa cuidar: la hipótesis se escribe antes de mirar resultados, para poder decir con honestidad si se cumplió.

## Referencias a revisar

Verificá que existan y qué dicen exactamente antes de citarlas; las tengo de memoria de una conversación anterior.

- Deneubourg, Pasteels y Verhaeghe (1983), "Probabilistic behaviour in ants: a strategy of errors?", *Journal of Theoretical Biology*.
- Dussutour, Beekman, Nicolis y Meyer (2009), "Noise improves collective decision-making by ants in dynamic environments", *Proceedings of the Royal Society B*.
- Beekman, Sumpter y Ratnieks (2001), "Phase transition between disordered and ordered foraging in Pharaoh's ants", *PNAS*.
- Deneubourg, Aron, Goss y Pasteels (1990), "The self-organizing exploratory pattern of the Argentine ant", *Journal of Insect Behavior* (función de elección no lineal entre dos ramas).

## Cómo quiero trabajar

- Respondeme en español.
- No des por bueno el planteo: si la pregunta es trivial, o el resultado depende de parámetros arbitrarios, decímelo.
- Antes de escribir código, acordemos el modelo conmigo.
- El prototipo es para decidir, no para entregar. El motor definitivo se hace después, con el estilo de los TPs anteriores.

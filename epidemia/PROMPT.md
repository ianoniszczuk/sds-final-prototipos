# Prompt: TP Final de Simulación de Sistemas — epidemia con partículas

Copiar todo lo que sigue en una sesión nueva, abierta en la carpeta `simulacion-de-sistemas`.

---

Quiero evaluar una idea candidata para mi TP Final de Simulación de Sistemas (ITBA) y, si sirve, cerrar el plan de trabajo: sistema, modelo, parámetros, observables, pregunta e hipótesis. Después quiero comprobar con un prototipo rápido que el fenómeno aparece, antes de presentárselo a los profesores.

## Contexto de la materia y del final

- La modalidad del final está en `FINAL/Modalidad Examen Final SdS20262QS2.pdf`. Leela primero.
- Tiene tres partes. Primero, un plan de trabajo que presento **en el pizarrón, sin computadora**: el problema, la metodología de simulación y los observables. Una vez acordado, tengo dos semanas para desarrollarlo y el tema no se puede cambiar. Segundo, una clase oral sobre la teoría de la materia que usa el TP. Tercero, una presentación de 20 minutos con diapositivas, motor de simulación y código de análisis.
- Los temas de la cursada son: autómatas celulares, agentes off-lattice (Vicsek, cell index method), dinámica molecular dirigida por eventos y por paso temporal (integradores), medios granulares y dinámica peatonal. El TP tiene que apoyarse en esas metodologías. Mis TPs anteriores están en `TP2/`, `sds-tp3/`, `TP4/` y `TP5/`; miralos para ver el estilo de motor, análisis y presentación que espera la cátedra. En particular, `cell-index-method/` y el TP de Vicsek se pueden reutilizar acá.
- Los profesores me pidieron cinco cosas: **sistema, modelo, parámetros (fijos y variables), observables y conclusión**. Me recomendaron partir de una pregunta, elegir los observables que mejor la responden y recién después fijar los parámetros. También me pidieron simplificar: pocas variables, para que se entienda qué significa cada una. El tipo de pregunta más fácil de responder es "quiero ver la injerencia de X sobre Y".
- Esta es una de tres ideas candidatas. Las otras dos son una colonia de hormigas con ruido óptimo (`FINAL/PROMPT_hormigas_estrategia_de_errores.md`) y tribus en piedra, papel o tijera (`FINAL/PROMPT_tribus_piedra_papel_tijera.md`).

## La idea

**Sistema:** una población de individuos que se mueven en un recinto y se contagian una enfermedad por cercanía. Cada individuo está susceptible, infectado o recuperado (modelo SIR).

**Pregunta:** ¿cuánta movilidad hace falta para que valga la fórmula clásica de inmunidad de rebaño?

La teoría de población bien mezclada dice que la epidemia no prospera si la fracción vacunada supera 1 − 1/R₀. Esa cuenta supone que cualquiera puede contagiar a cualquiera. Con individuos que se mueven en el espacio, los contactos son locales: un infectado rodeado de recuperados no contagia a nadie.

**Hipótesis:** con movilidad alta, la población se mezcla y el umbral simulado coincide con 1 − 1/R₀. Con movilidad baja, el contagio avanza como un frente y se frena solo, así que el umbral de vacunación necesario es menor que el de la fórmula, y el tamaño final de la epidemia también.

**Modelo tentativo** (a discutir, no está cerrado):

- N partículas off-lattice en un cuadrado con bordes periódicos, con rapidez constante v y dirección que cambia al azar (al estilo Vicsek sin alineamiento).
- Vecinos por cell index method: dos partículas están en contacto si su distancia es menor que un radio r.
- Contagio: un susceptible en contacto con un infectado se contagia con probabilidad β por unidad de tiempo.
- Recuperación: un infectado se recupera después de un tiempo τ (o con tasa γ) y queda inmune.
- Vacunación: una fracción p de la población empieza inmune.

**Parámetros variables:** la fracción vacunada p, para encontrar el umbral, y la rapidez v, para ver cómo se corre ese umbral. Hay que decidir cuál de los dos es el principal.

**Parámetros fijos:** N, densidad, r, β, τ y la cantidad inicial de infectados.

**Observables tentativos:**

- Tamaño final de la epidemia: fracción de la población que se infectó en algún momento.
- Pico de infectados y tiempo hasta el pico.
- Curvas S(t), I(t) y R(t).
- Umbral de vacunación simulado, comparado contra 1 − 1/R₀.

## Lo que necesito de esta sesión

1. **Cuestionar el planteo.** Decime qué puntos están flojos antes de construir nada. En particular:
   - ¿Cómo se calcula R₀ en este modelo a partir de los parámetros (densidad, r, v, β, τ), para que la comparación con la fórmula sea justa? Sin eso, la pregunta no se puede responder.
   - Con pocos infectados iniciales, algunas corridas se extinguen por azar antes de arrancar. ¿Cómo se mide el tamaño final sin que eso ensucie el promedio?
   - Es un tema muy visto. ¿La pregunta de la movilidad alcanza para que no sea "otro SIR más"? Si no, ¿qué variante de una sola variable la haría más propia?
   - ¿Conviene que v sea el parámetro principal y p el secundario, o al revés?
2. **Cerrar las cinco cosas** (sistema, modelo, parámetros, observables, conclusión esperada) en una versión que entre en un pizarrón.
3. **Armar un prototipo rápido** en Python, descartable, para ver si el tamaño final de la epidemia cambia con la movilidad a igualdad de R₀ teórico. Si no cambia, quiero saberlo ahora y entender por qué.
4. **Listar los riesgos** de llevar esto al final y qué temas teóricos de la materia me pueden preguntar en la clase oral.
5. **Compararla con honestidad** contra la idea de las hormigas: cuál es más defendible, cuál más riesgosa y cuál más original.

## Referencias a revisar

Verificá que existan y qué dicen exactamente antes de citarlas; las tengo de memoria de una conversación anterior.

- Kermack y McKendrick (1927), "A contribution to the mathematical theory of epidemics", *Proceedings of the Royal Society A*. Modelo SIR y umbral.
- La ecuación de tamaño final del SIR bien mezclado, R∞ = 1 − exp(−R₀·R∞), como curva teórica contra la cual comparar.
- Buscá trabajos de SIR con agentes móviles (partículas que se contagian por contacto) y de cómo la movilidad lleva del régimen espacial al de campo medio; no tengo una cita concreta.
- El video de Primer "Epidemic, Endemic, and Eradication Simulations" trata el mismo modelo.

## Método de trabajo interno: las 8 etapas

No lo pide la consigna, pero quiero ordenar el desarrollo con las ocho etapas que usa el canal Primer en sus simulaciones. Llevá un registro breve de cada una en `FINAL/epidemia/BITACORA.md`:

1. **Pregunta intuitiva:** el fenómeno dicho en una línea.
2. **Modelo mínimo:** agentes, ambiente y las pocas reglas necesarias.
3. **Hipótesis:** qué debería pasar, escrito antes de correr nada.
4. **Simulación:** dejar interactuar a los agentes muchas iteraciones.
5. **Medición:** registrar y graficar el comportamiento agregado.
6. **Contraste:** comparar el resultado con la hipótesis.
7. **Modificación:** cambiar parámetros o reglas y repetir.
8. **Generalización:** el principio que explica lo que se vio.

La etapa 3 es la que más me importa cuidar: la hipótesis se escribe antes de mirar resultados, para poder decir con honestidad si se cumplió.

## Cómo quiero trabajar

- Respondeme en español.
- No des por bueno el planteo: si la pregunta es trivial, o el resultado depende de parámetros arbitrarios, decímelo.
- Antes de escribir código, acordemos el modelo conmigo.
- El prototipo es para decidir, no para entregar. El motor definitivo se hace después, con el estilo de los TPs anteriores.

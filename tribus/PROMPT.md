# Prompt: TP Final de Simulación de Sistemas — tribus en piedra, papel o tijera

Copiar todo lo que sigue en una sesión nueva, abierta en la carpeta `simulacion-de-sistemas`.

---

Quiero evaluar una idea candidata para mi TP Final de Simulación de Sistemas (ITBA) y, si sirve, cerrar el plan de trabajo: sistema, modelo, parámetros, observables, pregunta e hipótesis. Después quiero comprobar con un prototipo rápido que el fenómeno aparece, antes de presentárselo a los profesores.

## Contexto de la materia y del final

- La modalidad del final está en `FINAL/Modalidad Examen Final SdS20262QS2.pdf`. Leela primero.
- Tiene tres partes. Primero, un plan de trabajo que presento **en el pizarrón, sin computadora**: el problema, la metodología de simulación y los observables. Una vez acordado, tengo dos semanas para desarrollarlo y el tema no se puede cambiar. Segundo, una clase oral sobre la teoría de la materia que usa el TP. Tercero, una presentación de 20 minutos con diapositivas, motor de simulación y código de análisis.
- Los temas de la cursada son: autómatas celulares, agentes off-lattice (Vicsek, cell index method), dinámica molecular dirigida por eventos y por paso temporal (integradores), medios granulares y dinámica peatonal. El TP tiene que apoyarse en esas metodologías. Mis TPs anteriores están en `TP2/`, `sds-tp3/`, `TP4/` y `TP5/`; miralos para ver el estilo de motor, análisis y presentación que espera la cátedra.
- Los profesores me pidieron cinco cosas: **sistema, modelo, parámetros (fijos y variables), observables y conclusión**. Me recomendaron partir de una pregunta, elegir los observables que mejor la responden y recién después fijar los parámetros. También me pidieron simplificar: pocas variables, para que se entienda qué significa cada una. El tipo de pregunta más fácil de responder es "quiero ver la injerencia de X sobre Y".
- Esta es una de tres ideas candidatas. Las otras dos son una colonia de hormigas con ruido óptimo (`FINAL/PROMPT_hormigas_estrategia_de_errores.md`) y una epidemia con partículas (`FINAL/PROMPT_epidemia_particulas.md`).

## La idea

**Sistema:** tres tribus (o especies) que compiten por territorio con dominancia cíclica: A le gana a B, B le gana a C y C le gana a A. Ninguna es la mejor. Hay casos reales: cepas de *E. coli* y morfos de lagartijas.

**Pregunta:** ¿cuánto se pueden mover los individuos antes de que se pierda la coexistencia de las tres tribus?

**Hipótesis:** existe una movilidad crítica. Por debajo, las tres tribus coexisten formando espirales que rotan. Por encima, las espirales crecen hasta el tamaño del sistema y dos tribus se extinguen. Es decir, mezclar más a la población destruye la diversidad.

**Modelo tentativo** (a discutir, no está cerrado):

- Autómata celular estocástico en una grilla L×L con bordes periódicos. Cada celda tiene un individuo de A, B o C, o está vacía.
- En cada paso se elige un individuo y un vecino al azar, y ocurre una de tres reacciones:
  - **Selección** (tasa σ): si el vecino es su presa, lo elimina y la celda queda vacía.
  - **Reproducción** (tasa μ): si la celda vecina está vacía, deja ahí una copia.
  - **Intercambio** (tasa ε): cambia de lugar con el vecino. Esta es la movilidad.
- La unidad de tiempo es una generación: L² pasos elementales.

**Parámetro variable:** la movilidad (ε, o la movilidad adimensional que combina ε con el tamaño del sistema).

**Parámetros fijos:** σ, μ, L y la condición inicial (mezcla al azar con densidades iguales).

**Observables tentativos:**

- Probabilidad de extinción: fracción de realizaciones en las que, pasado un tiempo proporcional al tamaño del sistema, queda una sola tribu.
- Evolución temporal de las densidades de cada tribu.
- Tamaño característico de las espirales (por ejemplo, a partir de la función de correlación espacial).

## Lo que necesito de esta sesión

1. **Cuestionar el planteo.** Decime qué puntos están flojos antes de construir nada. En particular:
   - Este resultado ya está publicado. ¿Qué aporte propio razonable se le puede sumar en dos semanas sin agregar muchas variables? Opciones que se me ocurren: hacer a una tribu más débil que las otras y ver cuál sobrevive, o estudiar cómo cambia la movilidad crítica con el tamaño del sistema.
   - ¿Cómo se define "extinción" de forma que no dependa del tiempo arbitrario que dejo correr la simulación?
   - ¿Qué tamaño de grilla y cuántas realizaciones hacen falta para ver la transición con barras de error razonables, y cuánto cómputo es?
2. **Cerrar las cinco cosas** (sistema, modelo, parámetros, observables, conclusión esperada) en una versión que entre en un pizarrón.
3. **Armar un prototipo rápido** en Python, descartable, para ver las espirales y la transición en la probabilidad de extinción. Si no aparece, quiero saberlo ahora y entender por qué.
4. **Listar los riesgos** de llevar esto al final y qué temas teóricos de la materia me pueden preguntar en la clase oral.
5. **Compararla con honestidad** contra la idea de las hormigas: cuál es más defendible, cuál más riesgosa y cuál más original.

## Referencias a revisar

Verificá que existan y qué dicen exactamente antes de citarlas; las tengo de memoria de una conversación anterior.

- Reichenbach, Mobilia y Frey (2007), "Mobility promotes and jeopardizes biodiversity in rock–paper–scissors games", *Nature*. Es el modelo y el resultado principal (movilidad crítica).
- Kerr, Riley, Feldman y Bohannan (2002), "Local dispersal promotes biodiversity in a real-life game of rock–paper–scissors", *Nature*. Experimento con *E. coli*.
- Frean y Abraham (2001), "Rock–scissors–paper and the survival of the weakest", *Proceedings of the Royal Society B*. Qué pasa cuando las tasas no son simétricas.
- El video de Primer "Simulating the Evolution of Rock, Paper, Scissors" trata el mismo juego, pero sin espacio.

## Método de trabajo interno: las 8 etapas

No lo pide la consigna, pero quiero ordenar el desarrollo con las ocho etapas que usa el canal Primer en sus simulaciones. Llevá un registro breve de cada una en `FINAL/tribus/BITACORA.md`:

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
- No des por bueno el planteo: si la pregunta es trivial, o es solo reproducir un paper, decímelo.
- Antes de escribir código, acordemos el modelo conmigo.
- El prototipo es para decidir, no para entregar. El motor definitivo se hace después, con el estilo de los TPs anteriores.

# Veredicto — tribus en piedra, papel o tijera

30/11/2026. Basado en el prototipo de esta carpeta; los números están en
`BITACORA.md` (etapas 5 y 6).

## En una línea

La idea da para un final y es la más segura de defender, pero es la menos
original: el resultado principal es de un paper de *Nature* de 2007. Para la
preocupación por los parámetros elegidos a mano es mejor que hormigas. Como
trabajo propio es peor.

## ¿Aparece la transición?

Sí.

- Espirales por debajo del umbral, que crecen con M (`figs/espirales.png`).
- P_ext pasa de 0 a 1 al aumentar M en los cinco tamaños probados
  (`figs/extincion.png`). Con L = 100 y 100 realizaciones por punto: 0,00 con
  M = 10⁻⁴; 0,42 con 4,5·10⁻⁴; 0,97 con 2·10⁻³.
- Un segundo motor con otro generador de números al azar da lo mismo.

Con tres salvedades que no esperaba:

1. **La transición es ancha y se corre con el tamaño.** El punto medio va de
   3,4·10⁻⁴ (L = 30) a más de 8·10⁻⁴ (L = 200) y no convergió. El umbral para
   L grande queda entre 1,2·10⁻³ y 2·10⁻³.
2. **No coincide con el M_c = 4,5·10⁻⁴ publicado; da 3 a 4 veces más.** Creo
   que es una convención: en la variable D = ε/(2N) que los mismos autores usan
   en 2008, mi umbral queda entre 3·10⁻⁴ y 5·10⁻⁴ y sí coincide. No lo pude
   confirmar con el texto del paper.
3. **Cerca del umbral la extinción se decide en el arranque.** Con M = 1,2·10⁻³
   el 55 % de las realizaciones muere en las primeras oscilaciones, igual para
   L = 50, 100 y 150. Ahí P_ext depende de la condición inicial.

## Qué no se llegó a comprobar

- El origen del factor 4 respecto del paper.
- La convergencia del umbral con L: L = 200 tiene solo 24 realizaciones y 5
  valores de M, y no hay nada por encima de L = 200.
- La ley ℓ ∝ √M: la pendiente llega a 0,50 solo en el último tramo
  (M entre 1,5 y 3·10⁻⁴ con L = 300); la global es 0,38.
- Qué pasa si se arranca de espirales ya formadas en vez de la mezcla al azar.
- Otra relación μ/σ.
- En la tribu débil, la explicación de por qué cambia el ganador con σ_A.

## Las tres preguntas del encargo

**¿Qué aporte propio?** Hay evidencia de los dos:

| | Tamaño del sistema | Tribu débil |
|---|---|---|
| Parámetros nuevos | ninguno | uno (σ_A) |
| Qué mostró el prototipo | el punto medio se corre con L y con el corte; extinción bimodal | la transición baja 3,5 veces con σ_A = 0,5; el ganador cambia con σ_A de forma no monótona |
| Punto débil | costo de cómputo en L grande; es "tamaño finito de un resultado publicado" | "quién gana" depende de la condición inicial; hay antecedentes (Frean 2001, Berr 2009, Avelino 2019) |
| Riesgo | bajo | medio |

Recomiendo **tamaño del sistema**. No agrega variables, responde de paso la
pregunta de cómo definir extinción y lo raro que apareció (bimodalidad,
corrimiento) es material propio. La tribu débil puede ir como extensión
acotada a una sola curva: M_c contra σ_A.

**¿Cómo definir extinción sin un tiempo arbitrario?** No se puede con un solo
tamaño: el corte mueve el punto medio un factor 2 (de 5,3·10⁻⁴ con t = N a
1,16·10⁻³ con t = N/16, L = 100). Lo que no es arbitrario es el **escalado**:
a M fijo, si P_ext(t = N) baja al crecer L hay coexistencia; si se queda en 1,
extinción. Por eso conviene guardar T_ext de cada realización y barrer L.

**¿Qué tamaño, cuántas realizaciones, cuánto cómputo?**

- Para error de ±0,035 en P_ext = 0,5 hacen falta unas 200 realizaciones por
  punto; con 100 el error es ±0,05.
- Costo de una realización sin extinción: N²·(2 + M·N/2) pasos elementales.
  Crece como L⁴ con M chico y como L⁶ con M grande.
- A la velocidad del prototipo (unos 10⁸ pasos por segundo y núcleo), en el
  peor caso: L = 100, 5 a 10 s; L = 150, 30 a 60 s; L = 200, 2 a 6 min.
- Estudio completo (L = 50, 100, 150, 200; 12 valores de M; 200 realizaciones):
  estimo 100 a 150 horas-núcleo, casi todo en L = 200. Con 8 núcleos, una o dos
  noches. Es una estimación extrapolada, no medida. L = 300 queda fuera de
  alcance salvo unos pocos puntos.

## Riesgos de llevarla al final

1. **Originalidad.** Es un resultado clásico y muy citado. Si el final se
   queda en "reproduje la figura 2 del paper", es poco.
2. **Poca metodología de la materia.** Usa solo autómatas celulares. No hay
   off-lattice, ni vecinos por cell index, ni integradores, ni fuerzas. El
   motor son 60 líneas. La cátedra puede considerarlo liviano para un final.
3. **El número no coincide con el paper.** Hay que llegar al pizarrón con el
   factor 4 entendido, o presentar el umbral en ε/(2N).
4. **El umbral no converge con los tamaños alcanzables.** Si el aporte es el
   tamaño, puede que la conclusión sea "sigue corriéndose" y no un número.
5. **Dependencia de la condición inicial** cerca del umbral.
6. **El tema no se puede cambiar** después de acordado; acá el riesgo de que el
   fenómeno no aparezca es casi nulo, que es la ventaja.

## Temas teóricos que pueden preguntar en la clase oral

- Autómatas celulares: definición, vecindades de von Neumann y Moore,
  actualización sincrónica contra asincrónica, reglas deterministas contra
  estocásticas, condiciones de contorno periódicas.
- Por qué la actualización es secuencial al azar y qué cambiaría si fuera
  sincrónica (conflictos al intercambiar).
- Monte Carlo y algoritmo de Gillespie: cómo se pasa de tasas a probabilidades
  y cómo se define el tiempo.
- Caminata al azar y difusión: por qué el intercambio da D = ε/(2N) y por qué
  la movilidad se escala con N.
- Límite de campo medio: ecuaciones de May–Leonard, punto fijo a = b = c =
  μ/(3μ+σ), por qué es inestable y por qué sin espacio siempre hay extinción.
- Estados absorbentes: por qué en un sistema finito la extinción es segura a
  tiempo infinito y qué significa entonces "coexistencia".
- Transiciones de fase y efectos de tamaño finito, como en el TP2 (Vicsek):
  parámetro de orden, por qué la transición se ensancha con N chico.
- Estadística: error de una proporción, cantidad de realizaciones, datos
  censurados (corridas que no se extinguen antes del tope).
- Función de correlación espacial y cómo se calcula con FFT.
- Generadores de números pseudoaleatorios.

## Comparación con la idea de hormigas

La sesión de hormigas no había terminado cuando escribí esto: su bitácora
tenía solo las etapas 1 a 3, sin resultados. Comparo los planteos, no los
resultados.

| | Tribus | Hormigas |
|---|---|---|
| Parámetro de control | uno, adimensional (M) | uno (η o p), pero hay que elegir entre dos definiciones |
| Parámetros fijos elegidos a mano | ninguno (σ = μ = 1 fijan la unidad) | unos 12: N, v, λ, depósito, d₁, d₂, θ, q₁, q₂, L, sensores, umbral |
| ¿El fenómeno aparece? | sí, ya visto | no se sabe; su propia bitácora anticipa que el máximo existiría solo en una ventana de q₂/q₁ y d₂/d₁ |
| Valor de referencia para validar | sí (con la salvedad del factor 4) | no |
| Originalidad | baja | alta |
| Metodología de la materia | solo autómata celular | agentes off-lattice tipo Vicsek, campo en grilla, vínculo directo con el TP2 |
| Tamaño del motor | chico | mediano |
| Riesgo de quedarse sin resultado | casi nulo | real |
| Riesgo de que parezca poco | real | bajo |

- **Más defendible:** tribus. Un parámetro, sin números elegidos a mano, con
  antecedente experimental y un resultado que ya salió.
- **Más riesgosa:** hormigas. Si el máximo depende de la geometría, cae justo
  en la objeción que más te molesta.
- **Más original:** hormigas, por lejos.

Mi recomendación: decidir según el prototipo de hormigas. Si el máximo de
recolección aparece con dos combinaciones distintas de calidades y distancias
y el control de una sola fuente da lo esperado, llevá hormigas: es un final
más propio y usa más de la materia. Si el máximo aparece solo para una
combinación, o depende de cuál definición de ruido se use, tribus es el plan
seguro y ya está probado.

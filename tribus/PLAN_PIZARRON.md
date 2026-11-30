# Plan de pizarrón — tribus en piedra, papel o tijera

Versión para presentar sin computadora. Los números entre paréntesis salen del
prototipo (`BITACORA.md`); sirven para contestar preguntas, no para escribir.

## Pregunta

¿Cuánto se pueden mezclar tres tribus que se dominan en ciclo antes de que dos
desaparezcan?

**Injerencia de la movilidad M sobre la probabilidad de extinción P_ext.**

## 1. Sistema

Tres tribus A, B, C que compiten por territorio. A le gana a B, B a C y C a A:
ninguna es la mejor. Caso real: tres cepas de *E. coli* que coexisten en una
placa quieta y pierden diversidad en un frasco agitado (Kerr et al., 2002).

## 2. Modelo

Autómata celular estocástico de actualización asincrónica (Reichenbach,
Mobilia y Frey, 2007).

```
Grilla L×L, bordes periódicos, 4 vecinos.
Celda ∈ {vacía, A, B, C}

Paso elemental: elijo una celda y un vecino al azar. Una de tres:
  selección      (tasa σ)   A B → A ∅     (ídem B→C, C→A)
  reproducción   (tasa μ)   A ∅ → A A
  intercambio    (tasa ε)   X Y → Y X     (incluye saltar a una vacía)

Tiempo: cada paso avanza 1/(N·(σ+μ+ε)),  N = L²
1 unidad de tiempo = 1 generación
```

Condición inicial: cada celda vacía, A, B o C con probabilidad 1/4 (es el
punto fijo de campo medio, no un número elegido).

## 3. Parámetros

| | Símbolo | Valor |
|---|---|---|
| **Variable (control)** | movilidad M = 2ε/N | 10⁻⁵ a 3·10⁻³, unos 12 valores en escala logarítmica |
| **Variable (secundaria)** | tamaño L | 50, 100, 150, 200 |
| Fijo | σ = μ | 1 (definen la unidad de tiempo) |
| Fijo | tiempo de observación | t = N generaciones |
| Fijo | realizaciones por punto | 200 a 500 según L |

M no tiene unidades: es la fracción del área de la grilla que explora un
individuo en una generación. El modelo no tiene ningún otro parámetro libre.

## 4. Observables

1. **P_ext(M, L):** fracción de realizaciones en las que una tribu llega a cero
   antes de t = N. Barra de error binomial.
2. **T_ext:** tiempo de la primera extinción en cada realización. De ahí sale
   P_ext para cualquier tiempo de corte y la mediana de T_ext/N contra L.
3. **Densidades a(t), b(t), c(t):** para mostrar oscilaciones acotadas contra
   oscilaciones que crecen hasta la extinción.
4. **Longitud de correlación ℓ(M):** distancia a la que la autocorrelación
   espacial de una tribu cae a 1/e. Mide el tamaño de las espirales.

**Criterio de umbral que no depende de un tiempo arbitrario:** a M fijo, mirar
cómo cambia P_ext(t = N) al crecer L. Si baja, hay coexistencia (T_ext crece
más rápido que N). Si se queda en 1, hay extinción (T_ext crece más lento que
N). El umbral M_c es donde cambia el comportamiento.

## 5. Conclusión esperada

- Existe una movilidad crítica M_c. Por debajo coexisten las tres tribus en
  espirales que rotan; por encima sobrevive una sola.
- El tamaño de las espirales crece como √M; la coexistencia se pierde cuando
  la espiral no entra en el sistema.
- En un sistema finito la transición es ancha y su punto medio se corre con L.
  (Prototipo: punto medio de 3,4·10⁻⁴ con L = 30 a más de 8·10⁻⁴ con L = 200;
  umbral para L grande entre 1,2·10⁻³ y 2·10⁻³.)
- Principio: la diversidad cíclica necesita interacciones locales. Mezclar la
  destruye.

## Aporte propio (decisión pendiente; detalle en `APORTES_PROPIOS.md`)

**Opción 1 — tamaño del sistema (recomendada).** ¿Cómo depende la transición
de L y del tiempo de observación? No agrega ningún parámetro. El prototipo ya
muestra que el corrimiento existe y que cerca del umbral la extinción se
decide en el transitorio inicial.

**Opción 2 — tribu débil.** A mata con tasa σ_A < 1. Pregunta acotada: ¿cómo
cambia M_c con σ_A? Agrega un parámetro. El prototipo muestra que la
transición baja unas 3,5 veces con σ_A = 0,5. Conviene no preguntar "quién
gana": por encima del umbral la respuesta depende de la condición inicial.

## Si preguntan "¿esto no es reproducir un paper?"

Sí en lo principal, y hay que decirlo. Lo propio es el estudio de tamaño finito
y del criterio de extinción (o la tribu débil), y que el valor del umbral que
obtengo no coincide con el publicado salvo por un factor 4 de convención, cosa
que hay que explicar.

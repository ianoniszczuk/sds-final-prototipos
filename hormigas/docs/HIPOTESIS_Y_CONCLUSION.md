# Hipótesis, resultado y cómo defender la conclusión

Documento para la oral (2026-12-11). Cada número nombra la tabla de la que sale. Los sondeos tienen
4 realizaciones por punto salvo donde dice otra cosa: con 4, una diferencia de menos de 2 errores
estándar no se afirma.

## 1. La hipótesis

> Existe una probabilidad de explorar óptima mayor que cero: Q(P_e) tiene un máximo interior.

**Mecanismo esperado.** La colonia se concentra en una fuente por retroalimentación positiva. Si esa
fuente es la pobre, solo las exploradoras pueden encontrar la rica y mudar a la colonia. Sin
exploradoras la colonia queda atrapada; con demasiadas, pocas hormigas cargan comida. En el medio
tiene que haber un óptimo.

La hipótesis necesita dos cosas a la vez:

1. **Que haya algo que ganar:** que la colonia quede atrapada en la fuente pobre con frecuencia.
2. **Que explorar sea barato:** que una exploradora cueste poco caudal.

## 2. Qué dio el modelo de la consigna

Barrido principal (`datos/defensa_n1000/agrupado.txt`, N = 1000, salida al azar, 140 corridas por
valor de P_e): Q es una meseta entre P_e = 0 y 0,05 y cae después; con P_e = 0,3 se pierde un 39 %.
No hay máximo interior. El óptimo queda en el borde inferior del rango.

## 3. Análisis extra: cuánto cuesta explorar según el modelo de detección

**Observable.** R(P_e) = Q(P_e) / Q(0): el caudal relativo al de la colonia sin exploradoras. R > 1
quiere decir que explorar conviene; R < 1, que cuesta. Se mide para cada variante del modelo de
detección, con N = 1000, q₂ = 4 y disposición A (salvo una en B).

Figura: `presentacion/figuras/costo_explorar.png`. Tabla: `datos/sondeo_2026-12-10/costo_explorar.csv`.
Script: `analisis/costo_explorar.py`.

| Regla de salida | Variante de detección | R(0,1) | R(0,3) | Realizaciones |
|---|---|---|---|---|
| Azar | Base: cono de 8 cm, sin emisión | 0,55 ± 0,09 | 0,44 ± 0,09 | 4 |
| Azar | Emisión M = 100 | 0,89 ± 0,11 | 0,67 ± 0,06 | 4 |
| Azar | Emisión M = 100, alcance 60 cm | 0,96 ± 0,07 | 0,72 ± 0,05 | 4 |
| Azar | Emisión M = 100 + olfato 23 cm | 0,96 ± 0,09 | 0,77 ± 0,06 | 10 |
| Azar | Emisión M = 100 + olfato 34,5 cm | 1,30 ± 0,29 | 1,01 ± 0,13 | 4 |
| Azar | λ = 0,02 s⁻¹ (marcas más duraderas) | 1,17 ± 0,27 | 0,76 ± 0,16 | 4 |
| Media vuelta | Base | 0,66 ± 0,11 | 0,33 ± 0,05 | 4 |
| Media vuelta | Emisión M = 100 | 0,63 ± 0,06 | 0,35 ± 0,04 | 4 |
| Regla k | Base, disposición A | 0,54 ± 0,22 | 0,17 ± 0,08 | 4 |
| Regla k | Emisión M = 100 | 0,65 ± 0,04 | 0,26 ± 0,06 | 4 |

**Qué se ve.**

- **El modelo de detección mueve el costo de explorar, y mucho.** Con salida al azar, R(0,1) pasa de
  0,55 (cono de 8 cm, fuentes que no emiten) a 0,96 (fuentes que emiten y olfato de 23 cm). Explorar
  pasa de costar casi la mitad del caudal a no costar nada medible hasta P_e = 0,1.
- **Ninguna variante vuelve conveniente explorar.** Las dos que superan 1 (olfato de 34,5 cm con
  emisión y λ = 0,02 s⁻¹) lo hacen por un error estándar, con 4 realizaciones. La variante hermana
  (olfato de 23 cm) mostraba lo mismo con 4 realizaciones, 1,12 ± 0,10, y con 10 quedó en
  0,96 ± 0,09 (`tabla_olfato_conf.csv`, entrada de la bitácora "el indicio de máximo era ruido").
  Esas dos quedan como no confirmadas.
- **Las reglas que concentran la colonia (media vuelta y regla k) no se benefician de la detección.**
  En ellas R(0,1) queda entre 0,5 y 0,7 con y sin emisión.

**Lectura.** Cambiar la detección cumple la segunda condición de la hipótesis (explorar barato), no
la primera (que haya algo que ganar). La curva Q(P_e) se aplana hasta una meseta; no aparece un
máximo.

## 4. Por qué no hay nada que ganar en este modelo

Son supuestos del modelo. Cada uno es un candidato a "esto no representa bien la realidad".

1. **La explotadora sin rastro camina como una exploradora.** Con P_e = 0 la colonia igual explora:
   toda hormiga que pierde el rastro pasa a caminar al azar. P_e mide exploración *adicional* sobre
   una base que ya no es cero. En la ventana estacionaria hay entre 1600 y 3000 abandonos por
   autonomía con P_e = 0 (`tabla_olfato_conf.csv`, `tabla_emision.csv`): son hormigas que estuvieron
   138 s caminando sin encontrar nada.
2. **Las dos fuentes están desde t = 0, a la misma distancia, y no se agotan.** Con 1000 hormigas que
   salen en direcciones al azar, las dos se encuentran en los primeros segundos. Después no queda
   nada por descubrir.
3. **La suma vectorial es lineal en la calidad.** Una marca de F₂ pesa q₂ veces más desde el primer
   momento, así que cuando la colonia se concentra, lo hace casi siempre en la rica. Con regla k y
   P_e = 0 quedó en la pobre 1 corrida de 8 sin emisión y 0 de 4 con emisión (`tabla_k.csv`,
   `tabla_emision.csv`).
4. **La exploradora no solo falta en el rastro: lo ensucia.** Deposita marcas R mientras camina al
   azar. No comprobado; es la explicación que proponemos para que, con regla k, el caudal caiga más
   rápido que (1 − P_e) y para que con P_e = 0,3 la colonia termine en la fuente pobre en 4 de 8
   corridas (`tabla_k.csv`).
5. **La relación entre lo que emite una fuente y lo que deposita una hormiga (M) no la conocemos.**
   Se probó M = 100 y 1000. Es el parámetro que más mueve el costo de explorar junto con el alcance
   del olfato.
6. **El cono de 45° y 8 cm.** Una exploradora pasa a 10 cm de una fuente y no la ve. Con olfato de
   23 cm y emisión el costo de explorar desaparece.

## 5. Régimen con trampa: fuente pobre cerca, rica lejos

Para darle a la hipótesis el escenario que necesita se probó el punto g de la consigna: F₁ (pobre) a
75 cm y F₂ (rica) a 150 cm, disposición B, regla k (la colonia sale hacia donde hay más feromona),
N = 1000. Tabla: `datos/sondeo_2026-12-11/tabla_trampa.csv`.

**Con q₂ = 8 y 8 realizaciones por punto:**

| P_e | 0 | 0,05 | 0,1 | 0,3 |
|---|---|---|---|---|
| Q medio ± error estándar | 79 ± 15 | 81 ± 22 | 94 ± 17 | 53 ± 11 |
| Quedan en la fuente pobre | 5 de 8 | 5 de 8 | 2 de 8 | 3 de 8 |
| Q si queda en la pobre | 18 a 66 | 41 a 44 | 31 y 32 | 15 a 21 |
| Q si va a la rica | 76 a 152 | 76 a 190 | 74 a 153 | 72 a 77 |

- **La trampa existe.** Sin exploradoras la colonia queda en la fuente pobre en 5 de 8
  realizaciones. Con las fuentes a la misma distancia casi nunca pasaba. Con q₂ = 16 y 64 tampoco
  pasa (0 de 6, con P_e = 0).
- **El máximo no se confirma.** El caudal más alto está en P_e = 0,1 (94 contra 79), a 0,7 errores
  estándar de P_e = 0. El criterio fijado antes de correr pedía más de 2. Es un indicio.
- **Se ven los dos efectos del mecanismo, uno contra el otro.** Explorar ayuda a elegir: con
  P_e = 0,1 quedan atrapadas 2 de 8 en lugar de 5 de 8 (con 8 realizaciones esa diferencia tampoco
  es significativa). Y explorar cuesta en los dos estados: una colonia atrapada entrega 66 sin
  exploradoras y 31 con P_e = 0,1.
- **Con q₂ = 4** (1 a 3 realizaciones por punto) no se ve un máximo.

En la oral: "en el escenario donde la hipótesis tiene sentido aparecen el beneficio y el costo de
explorar, y con nuestra estadística se compensan: el máximo está insinuado en P_e = 0,1 y no lo
podemos afirmar".

## 6. La conclusión, como se dice en la oral

> Nuestra hipótesis era que existe una probabilidad de explorar óptima mayor que cero. Con este
> modelo no la pudimos mostrar: en el barrido principal y en 18 variantes del modelo de detección el
> caudal es máximo, o indistinguible del máximo, sin exploradoras.
>
> No la descartamos. Lo que medimos es que el resultado depende de cómo se modela la detección: el
> costo de explorar va de perder el 45 % del caudal a no perder nada según el alcance del olfato y la
> emisión de las fuentes, que son justo los parámetros que no conocemos del sistema real. Y
> encontramos por qué en este modelo no hay beneficio: la colonia ya explora sin exploradoras, las
> dos fuentes se conocen desde el inicio y la rica gana casi siempre la primera elección.
>
> Para que la hipótesis se pueda poner a prueba hace falta un escenario donde la colonia quede
> atrapada en la fuente pobre. Lo probamos con la pobre más cerca que la rica: ahí la trampa existe,
> con algo de exploración la colonia se equivoca menos, y el caudal más alto queda en P_e = 0,1,
> pero a menos de un error estándar del caso sin exploradoras. No alcanza para afirmarlo.

Tres frases cortas si hay poco tiempo:

- No encontramos P_e óptima mayor que cero con este modelo.
- El costo de explorar depende fuerte del modelo de detección, que es lo que menos conocemos.
- No refutamos la hipótesis: identificamos qué supuestos impiden probarla.

## 7. Preguntas probables

**"Entonces la hipótesis es falsa."** No lo podemos decir. Es falsa *en este modelo*. El modelo tiene
al menos tres supuestos (sección 4, puntos 1 a 3) que sacan el beneficio de explorar antes de
empezar, y ninguno viene de una medición del sistema real.

**"¿No es una conclusión hecha a medida para salvar la hipótesis?"** Las hipótesis se escribieron en
`BITACORA.md` antes de cada corrida, y ahí figura que no se cumplieron. Cuando apareció un indicio
de máximo con 4 realizaciones, lo repetimos con 10 y lo reportamos como ruido. No afirmamos que el
máximo exista; afirmamos qué haría falta para verlo.

**"¿Qué parámetro cambiarían primero?"** No un parámetro, una regla: que la explotadora sin rastro
vuelva al hormiguero en lugar de caminar al azar. Así P_e = 0 sería de verdad "sin exploración".
Después, que la fuente rica esté más lejos que la pobre o aparezca más tarde.

**"¿Por qué R = Q(P_e)/Q(0) y no P_e* contra el parámetro?"** Porque P_e* está en el borde (0) en
casi todas las variantes y no se mueve. R muestra cuánto falta para que deje de estarlo.

**"¿Cuánto vale lo de las 4 realizaciones?"** Sirve para ver tendencias grandes (0,55 contra 0,96).
No sirve para afirmar un máximo de 10–20 %: lo comprobamos con el caso de 23 cm.

**"¿Agregaron parámetros?"** Sí, en el análisis extra: M (emisión) y el alcance del olfato. El
barrido principal no los usa. Están listados en `CONSIGNA.md`, puntos 15 a 18.

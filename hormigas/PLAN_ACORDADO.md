# Plan acordado en el pizarrón — hormigas

> La consigna vigente es [`CONSIGNA.md`](CONSIGNA.md). Resuelve las dudas marcadas con ⚠ en este documento, que queda como transcripción del pizarrón.

Transcripción del pizarrón después de la presentación, con las correcciones del profesor. **Este es el plan vigente** y reemplaza a `PLAN_PIZARRON.md`, que describe el prototipo anterior.

Las fotos originales están en `pizarron/`. Lo que no se lee con seguridad en la foto está marcado con ⚠ y listado al final.

## Pregunta

**Dadas las posiciones de las fuentes (r_fuentes) y sus calidades (q_fuentes), ¿cuál es la probabilidad de explorar P_e óptima?**

"Óptima" se mide de dos formas: por el **caudal** de comida y por el **tiempo de viaje** t_v.

## Modelo

### Hormiga

Cada hormiga tiene **posición, dirección y estado**.

| Variable | Valor |
|---|---|
| Posición inicial | r₀ = (0, 0), el hormiguero |
| Dirección inicial | θ₀ ~ U[−π, π] |
| Rapidez | v constante |
| Estado ε | **E** (explotadora) o **e** (exploradora) |

**Elección del estado:** cada vez que la hormiga sale del hormiguero, elige ser exploradora con probabilidad P_e y explotadora con probabilidad 1 − P_e.

**Movimiento:**

```
r(t + dt) = r(t) + v · (cos θ(t), sen θ(t)) · dt
```

**Dirección**, según el estado:

```
θ(t + dt) = θ(t) + η,   η ~ U[−α, α]        si ε = e  (exploradora)
θ(t + dt) = dirección de K(t)               si ε = E  (explotadora)
```

La exploradora hace una caminata con ruido angular uniforme de amplitud α. La explotadora sigue la suma vectorial de las feromonas que ve.

### Suma vectorial K(t)

```
K(t) = Σ_F  I_F(t) · e^(−λ̃·d(H,F)) · (r_F − r_H) / d(H,F)

d(H,F) = |r_H − r_F|
```

- La suma recorre las feromonas F que están dentro del **cono de visión** de la hormiga H: apertura 45° y radio 8 cm.
- Cada feromona aporta un vector unitario que apunta de la hormiga a la feromona.
- El peso es la intensidad de la feromona, I_F(t), atenuada con la distancia por e^(−λ̃·d).
- λ̃ (atenuación con la distancia) es distinto de λ (decaimiento en el tiempo).

⚠ En el pizarrón el vector está escrito como (r_H − r_F), que apunta de la feromona a la hormiga. Para que la hormiga se acerque al rastro tiene que ser (r_F − r_H), como está arriba. Confirmar el signo.

### Feromona

Cada feromona es una marca puntual que deja una hormiga, con:

| Variable | Significado |
|---|---|
| r = (x_F, y_F) | Posición donde se depositó |
| z | Tipo de marca: z ∈ {R, q₁, q₂, ∅} ⚠ |
| t_z | Instante en que se depositó |

**Intensidad:**

```
I(t) = I₀ · q_z · e^(−λ·(t − t_z))
```

La intensidad arranca en I₀·q_z, donde q_z es la calidad de la fuente de la que viene la hormiga, y decae exponencialmente con constante λ.

**Corte:** la feromona se elimina cuando I(t)/I₀ < 1/1000.

## Parámetros

### Variables

| Parámetro | Rango |
|---|---|
| **P_e**, probabilidad de explorar | (0; 0,3) |
| Posiciones de las fuentes, r = (x, y) | Configuraciones a definir (ver dibujo) |
| Posición del hormiguero ("casa") | (x, y) |
| Calidades q₁, q₂ | [1, 100], con **q₁ = 1** fijo como referencia |

El dibujo del pizarrón muestra dos configuraciones: el hormiguero (círculo rayado) con las fuentes q₁ y q₂ a los costados, en dos disposiciones distintas.

### Fijos

| Parámetro | Significado |
|---|---|
| r₀, θ₀ | Posición y dirección iniciales |
| v | Rapidez |
| I₀ | Intensidad inicial de la feromona |
| L | Tamaño del recinto |
| N | Cantidad de hormigas |
| λ | Decaimiento temporal de la feromona |
| λ̃ | Atenuación de la feromona con la distancia |
| α | Amplitud del ruido angular de la exploradora |
| Cono de visión | 45°, 8 cm de radio |
| "Tiempo marcado de feromona" | Cada cuánto deposita una hormiga ⚠ |

### De la simulación

dt, T_sim y cantidad de realizaciones.

## Observables

| Observable | Definición |
|---|---|
| **Comida acumulada C(t)** | Suma de entregas × q_i de la fuente de la que viene cada una |
| **Caudal estacionario Q** | Q = ΔC/Δt, la pendiente de C(t) en el tramo estacionario, obtenida por regresión lineal |
| **Tiempo de viaje T_v** | Tiempo entre cambios de estado: del hormiguero hasta la fuente q_i, y de la fuente hasta el hormiguero |

## Gráficos a presentar

1. **C(t)** de una corrida: transitorio y después un tramo recto, C ≈ Q·t.
2. **Q contra P_e**, con barras de error, una curva por cada q₂ (en el pizarrón: q₂ = 1 y q₂ = 2).
3. **Histograma de T_v**: cantidad de viajes contra tiempo de viaje, con ⟨T_v⟩ marcado.
4. **⟨T_v⟩ contra P_e** en el estacionario, con barras de error, una curva por cada q (en el pizarrón: q = 1 y q = 2).

La P_e óptima sale del máximo de Q en el gráfico 2 y del mínimo de ⟨T_v⟩ en el gráfico 4.

## Qué cambia respecto del prototipo (`motor2.py`)

Esta sección no está en el pizarrón: es la comparación con lo que ya hay en el repositorio, para saber qué reescribir.

| | Prototipo | Plan acordado |
|---|---|---|
| Feromona | Dos campos en una grilla de 1 cm; la celda guarda el máximo | Marcas puntuales con posición, tipo e instante |
| Decaimiento | Evaporación lineal | Exponencial, con corte en 1/1000 |
| Cómo sigue el rastro | 32 muestras al azar en el cono; va a la de mayor intensidad | Suma vectorial ponderada de todas las marcas del cono |
| Exploradora | Zigzag hacia una muestra al azar | Ruido angular uniforme U[−α, α] |
| Observable principal | Comida por minuto en los últimos 10 min | Caudal Q por regresión lineal de C(t), y tiempo de viaje |
| Segunda fuente | Aparece a los 480 s | El pizarrón no dice que aparezca después ⚠ |
| Autonomía y hormigas perdidas | Sí | No figuran en el pizarrón ⚠ |

Las marcas puntuales piden buscar vecinos dentro de un radio de 8 cm, que es el caso de uso del **cell index method**.

## Dudas de lectura y puntos sin definir

1. **Tipo de feromona z = {R, q₁, q₂, ∅}.** No está claro qué son R y ∅. Lectura probable: q₁ y q₂ marcan el camino a cada fuente, y R o ∅ marcan el camino de regreso al hormiguero. En la lista de parámetros, ∅ aparece junto a "casa".
2. **Signo del vector en K(t)**: ver la nota en esa sección.
3. **"Tiempo marcado de feromona"**: se interpreta como el intervalo entre depósitos; confirmar.
4. **Cómo vuelve la hormiga al hormiguero** y qué feromona sigue a la ida y a la vuelta: el pizarrón da una sola regla para la explotadora.
5. **Qué hace la exploradora al encontrar comida**: si vuelve marcando el camino y cómo.
6. **Si la fuente 2 está desde el inicio** o aparece después. En el prototipo, el máximo de recolección apareció solo cuando la fuente rica aparecía después.
7. **Bordes del recinto**: no figuran.
8. **Valores numéricos** de los parámetros fijos: el pizarrón solo da el cono de visión (45°, 8 cm) y el corte (1/1000).

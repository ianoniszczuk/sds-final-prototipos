# Plan de trabajo — versión pizarrón

**Título:** ¿Cuánta movilidad hace falta para que valga la fórmula de inmunidad de rebaño?

**Pregunta:** injerencia de la **movilidad** sobre el **tamaño final de una epidemia** y sobre el **umbral de vacunación**, a igual R₀.

---

## 1. Sistema

Población de individuos que se mueven en un recinto y se contagian por cercanía. Cada uno está susceptible (S), infectado (I) o recuperado/inmune (R).

## 2. Modelo

```
N partículas puntuales, cuadrado L×L, bordes periódicos

Movimiento (Vicsek sin alineamiento):
    x ← x + v·(cos θ, sin θ)·Δt
    θ ← θ + ruido angular            (persistencia 1/D_r)

Contagio:      S con n infectados a distancia < r
               →  I   con probabilidad 1 − exp(−β·n·Δt)
Recuperación:  I → R  con probabilidad 1 − exp(−γ·Δt)      τ = 1/γ
Vacunación:    fracción p empieza en R
Inicio:        I₀ infectados al azar
```

Vecinos por **cell index method** (celdas de lado r). Paso temporal fijo con βΔt ≪ 1 y γΔt ≪ 1.

**Teoría contra la que se compara** (población bien mezclada, Kermack–McKendrick):

```
R₀ = β·ρ·π·r²/γ = k·β/γ          k = ρπr² = vecinos simultáneos
Umbral:        p_c = 1 − 1/R₀
Tamaño final:  A = 1 − exp(−R₀·(1−p)·A)
```

R₀ no contiene a v: variar v con lo demás fijo **es** variar la movilidad a igual R₀.

## 3. Parámetros

| | Parámetro | Valor (prototipo) |
|---|---|---|
| **Variable principal** | movilidad v\* = v·τ/r (radios de contacto recorridos durante la infección) | 0 a ~300, más el control bien mezclado |
| **Variable secundaria** | fracción vacunada p | 0 a 0,8 |
| Fijos | R₀ = kβ/γ | 3 |
| | k = ρπr² | 2 |
| | D_r·τ (ruido angular) | 1 |
| | N, I₀, Δt | 10 000, 10, 0,05τ |

Unidades: r = 1, τ = 1. Quedan tres números fijos con significado físico (R₀, k, D_r·τ) y uno de control (v\*).

## 4. Observables

1. **Curvas S(t), I(t), R(t)**, contra la solución de las ecuaciones de Kermack–McKendrick.
2. **Tamaño final A**: fracción de los susceptibles iniciales que se contagió. Mediana y cuartiles sobre realizaciones (no promedio, por las extinciones al azar). → **A contra v\***, con la recta teórica.
3. **Umbral de vacunación p_c(v\*)**: el p donde A cae a ≈ 0. → **p_c contra v\***, con la recta 1 − 1/R₀.
4. **R₀ de primera generación**: contagios del primer infectado, medido en la simulación. Sirve para separar "contagia menos" de "contagia a los mismos".
5. Secundarios: pico de infectados, tiempo al pico, duración.

**Control:** misma simulación sorteando de nuevo las posiciones en cada paso. Tiene que dar exactamente la teoría; si no, hay un error.

## 5. Conclusión esperada

- Con movilidad alta la simulación reproduce el tamaño final de Kermack–McKendrick y el umbral 1 − 1/R₀.
- Al bajar la movilidad, el tamaño final y el umbral bajan: alcanza con vacunar a menos gente.
- Por debajo de una movilidad crítica no hay epidemia aunque cada infectado contagie en promedio a más de uno: **R₀ > 1 es necesario pero no suficiente** cuando los contactos son locales.

El prototipo ya muestra las tres cosas (ver `BITACORA.md`): con R₀ = 3, k = 2, la fórmula vale desde v\* ≈ 50, el umbral baja de 0,65 a 0,14 entre v\* = 150 y v\* = 3, y por debajo de v\* ≈ 2 no hay epidemia.

---

## Dibujos para el pizarrón

1. Recinto con partículas de tres colores y un círculo de radio r alrededor de un infectado.
2. Ejes "A contra v\*" (v\* en escala logarítmica): recta horizontal punteada en 0,94 y una S que sube de 0 a esa recta alrededor de v\* ≈ 4.
3. Ejes "p_c contra v\*": recta punteada en 1 − 1/R₀ = 0,67 y la misma S por debajo.

## Si preguntan "¿por qué estos valores?"

- R₀ = 3: epidemia clara, con umbral 0,67 lejos de 0 y de 1.
- k = 2: pocos vecinos simultáneos, para que el caso quieto sea bien distinto del bien mezclado. Con k = 6 el resultado es el mismo dibujo corrido; con k = 12 el efecto se achica (ya probado en el prototipo).
- D_r·τ = 1: el individuo pierde la dirección en un tiempo comparable a la infección. Cambiarlo entre 0 y 10 corre el cruce en un factor 2, no lo elimina.

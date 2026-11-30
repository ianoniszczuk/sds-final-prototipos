# Plan para el pizarrón — hormigas y estrategia de errores

Versión para el motor v2 (reglas de AntSimulator, en metros). Reemplaza al
plan del prototipo v1.

## Pregunta (elegí una redacción o reescribila)

- **A.** ¿Cuánto tiene que explorar cada hormiga para que la colonia abandone
  una fuente y se mude a una mejor?
- **B.** ¿Cómo influye la probabilidad de explorar en la capacidad de la
  colonia de adaptarse a una fuente de comida nueva?
- **C.** Una colonia que sigue el rastro sin errores no descubre nada nuevo.
  ¿Cuánta exploración hace falta para que se adapte, y cuánto le cuesta?

Injerencia de X sobre Y: la probabilidad p de salir a explorar sobre la
fracción de entregas que vienen de la fuente nueva (Φ) y sobre la comida
recolectada (R).

## 1. Sistema

```
     ● F2  (q₂, d₂ = 3 m) — aparece en t₀
     |
     |
     ○ hormiguero ———— ● F1  (q₁, d₁ = 1,5 m) — desde t = 0
```

Recinto de 5 m × 5 m. N = 300 hormigas de 1 cm de radio. Fuentes de 10 cm de
radio. Se comunican solo por feromonas.

## 2. Modelo

- **Agentes off-lattice** con rapidez constante v = 8,5 cm/s. Estado:
  posición, dirección, fase (busca / vuelve con comida / vuelve a recargar) y
  un reloj que se pone en cero al salir del hormiguero o de la comida.
- **Dos campos de feromona** en grilla de 1 cm: "a casa" (lo deja la que
  busca) y "a comida" (lo deja la que vuelve). Intensidad del depósito
  I = I₀·q·e^(−k·reloj). La celda guarda el **máximo**. Evaporación lineal.
- **Sensado:** cada 0,25 s, 32 muestras al azar en un cono de ±45° y hasta
  8,5 cm; apunta a la de mayor intensidad del campo que le corresponde. Si ve
  la comida o el hormiguero, va directo. Sin feromona: apunta a una muestra
  al azar (zigzag).
- **Media vuelta** al tocar comida y al entregar.
- **Autonomía:** a los 225 s sin pasar por casa ni comida vuelve a recargar;
  a los 300 s reaparece en el hormiguero (cuenta como perdida).
- **Parámetro de control p:** al llegar al hormiguero, con probabilidad p la
  hormiga sale como exploradora (ignora la feromona "a comida" hasta tocar
  comida o volver).

## 3. Parámetros

| Fijos | Valor |
|---|---|
| N, v | 300, 8,5 cm/s |
| d₁, d₂, θ | 1,5 m, 3 m, 90° |
| radio de fuente, hormiga, hormiguero | 10 cm, 1 cm, 4,3 cm |
| cono y alcance del sensado | ±45°, 8,5 cm |
| k (decaimiento del depósito) | 0,05 s⁻¹ |
| autonomía | 300 s |
| t₀ (aparición de F2) | 480 s (rastro a F1 estable desde 240–480 s) |

| Variables | Rango |
|---|---|
| **p** (principal) | 0 a 0,3 |
| q₂/q₁ (secundario) | 2, 4, 8 |

Grupos adimensionales: d₂/d₁ = 2; q₂/q₁; k·(d₂−d₁)/v = 0,88 (cuánto se
debilita el marcador en el tramo extra); autonomía·v/d₂ = 8,5.

## 4. Observables

- **Φ** = entregas desde F2 / entregas totales (parámetro de orden).
- **R** = comida por minuto (entregas × calidad) en el estacionario.
- **Tiempo de mudanza:** primer minuto desde el que Φ > 0,5 sostenido.
- **Hormigas perdidas por hora** (reapariciones).
- Control: **una sola fuente**. Referencia: p = 0.

## 5. Conclusión esperada (vista en el prototipo, 4 semillas)

1. Con p = 0 la colonia queda atrapada en F1 (Φ ≈ 0).
2. La colonia se muda solo si q₂/q₁ > e^(k(d₂−d₁)/v) ≈ 2,4: no con 2, sí con
   4 y 8.
3. Cuando se muda, R(p) tiene un máximo en p ≈ 0,02: +44 % con q₂/q₁ = 4 y
   ×2,9 con 8.
4. Con una sola fuente R(p) decrece siempre.

## Metodologías de la materia

Autómata off-lattice con rapidez constante y ruido angular (Vicsek, TP2);
grilla de celdas para los campos (misma idea que el cell index method); paso
temporal fijo; parámetro de orden, estacionario y barras entre realizaciones.

## Pendiente antes del pizarrón

- Más semillas y corridas más largas: a los 60 min varias siguen en mudanza.
- Decidir si p (que no es de AntSimulator) queda como el "ruido" del trabajo.

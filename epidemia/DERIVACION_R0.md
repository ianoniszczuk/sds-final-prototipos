# Derivación de R₀ a partir de los parámetros del modelo

R₀ es el número medio de contagios que produce **un** infectado en una población donde todos los demás son susceptibles.

## Parámetros

| Símbolo | Significado |
|---|---|
| ρ = N/L² | densidad de partículas |
| r | radio de contacto |
| β | tasa de contagio por par en contacto (1/tiempo) |
| γ = 1/τ | tasa de recuperación; τ es el período infeccioso medio |
| v | rapidez |
| k = ρπr² | número medio de vecinos dentro del radio en un instante |

## 1. Límite bien mezclado (v → ∞): R₀ = kβ/γ

Supuestos:

1. **Posiciones uniformes e independientes del estado.** Alrededor de un infectado hay en promedio ρπr² = k partículas, y la fracción de susceptibles entre ellas es la misma que en toda la población (S/N).
2. **Los vecinos se renuevan rápido** comparado con 1/β y con τ: nunca se "gasta" a un vecino.
3. Tasas constantes β y γ (procesos de Poisson).
4. N grande.

Entonces cada infectado produce contagios con tasa β·k·(S/N), y las ecuaciones medias son

dS/dt = −β k S I / N,  dI/dt = β k S I / N − γ I,  dR/dt = γ I,

que es el modelo de Kermack–McKendrick con tasa de contacto efectiva βk. Al comienzo S ≈ N, un infectado contagia con tasa βk durante un tiempo medio 1/γ:

**R₀ = β k / γ = β ρ π r² τ**

De acá salen las dos fórmulas contra las que se compara:

- Umbral de vacunación: con una fracción p inmune, la tasa pasa a βk(1−p) y hay epidemia solo si R₀(1−p) > 1, o sea **p_c = 1 − 1/R₀**.
- Tamaño final (dividiendo dS/dt por dR/dt e integrando): **A = 1 − exp(−R₀·(1−p)·A)**, con A la fracción de los susceptibles iniciales que se contagia.

**R₀ de campo medio no contiene a v.** Variar v con ρ, r, β y γ fijos es variar la movilidad a R₀ teórico constante.

### Chequeo: el mismo resultado contando encuentros

A rapidez alta un infectado no "tiene vecinos", cruza gente. Con rapidez relativa media v_rel barre un área 2r·v_rel por unidad de tiempo, así que se cruza con ρ·2r·v_rel·τ partículas distintas durante su infección. Cada cruce dura en promedio (cuerda media de un círculo)/v_rel = (πr/2)/v_rel, y como es corto el contagio ocurre con probabilidad ≈ β·(πr/2)/v_rel. Multiplicando:

R₀ ≈ ρ·2r·v_rel·τ × β·πr/(2·v_rel) = βρπr²τ.

La rapidez se cancela: más cruces, pero más cortos. Por eso el límite de v alta está bien definido.

## 2. Límite quieto (v = 0): R₀ = k·β/(β+γ)

Los vecinos son siempre los mismos k. A cada uno el infectado lo contagia si el contagio (tasa β) ocurre antes que su propia recuperación (tasa γ): probabilidad T = β/(β+γ).

**R₀(v=0) = k · β/(β+γ)**

Es menor que kβ/γ porque quieto se desperdician "intentos" sobre vecinos que ya contagió. Con los valores del prototipo (k = 2, β/γ = 1,5): 1,2 contra 3.

(Con período infeccioso fijo τ en vez de tasa γ sería T = 1 − exp(−βτ).)

## 3. Movilidad intermedia

No tengo una fórmula cerrada. El R₀ de primera generación crece de kβ/(β+γ) a kβ/γ a medida que v\* = vτ/r aumenta, y se mide directamente en la simulación: se deja contagiar solo al caso índice y se cuentan sus contagios (`fig4_R0_empirico.png`).

## 4. Por qué R₀ > 1 no alcanza en el espacio

R₀ cuenta solo la primera generación. El criterio R₀ > 1 supone además que los contagiados de cada generación encuentran una población tan susceptible como la que encontró el primero (supuesto 1). En el espacio eso falla: los vecinos de un contagiado son en buena parte los mismos vecinos de quien lo contagió, que ya están infectados o recuperados.

En el caso quieto el problema se vuelve de percolación: los contagios posibles forman un grafo geométrico aleatorio (discos de radio r), y solo hay epidemia macroscópica si ese grafo tiene una componente gigante. Para discos en 2D eso exige k > k_c ≈ 4,51 aun con transmisión segura (T = 1). Con k = 2 no hay epidemia para **ningún** β, aunque R₀(v=0) = kT pueda ser mayor que 1.

## Validación numérica (prototipo)

- Control bien mezclado (posiciones re-sorteadas en cada paso), R₀ = 3: tamaño final simulado 0,942 ± 0,003 contra 0,9405 de la ecuación.
- R₀ de primera generación: 1,23 ± 0,02 con v = 0 (teoría 1,2) y 3,00 ± 0,06 bien mezclado (teoría 3).
- Sesgo del paso temporal: con Δt = 0,05τ el R₀ efectivo queda ≈ 1 + γΔt/2 ≈ 2,5 % por encima del nominal, porque el infectado contagia durante el paso en que se recupera. Mueve el tamaño final en menos de 0,01.

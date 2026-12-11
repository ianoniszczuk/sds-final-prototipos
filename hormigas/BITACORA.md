# Bitácora — hormigas y "estrategia de errores"

Registro de las 8 etapas. Las etapas 1 a 3 se escribieron el 2026-11-30 **antes
de correr ninguna simulación**; no se editaron después (lo que cambió quedó
anotado en las etapas 6 y 7).

## 1. Pregunta intuitiva

¿Una colonia cuyas hormigas siguen el rastro con algo de error junta más comida
que una colonia que lo sigue perfecto?

## 2. Modelo mínimo (v0, decidido sin consultar; ver justificaciones)

**Ambiente.** Recinto cuadrado de lado L con paredes que reflejan. Hormiguero
(disco de radio r_h) en el centro. Dos fuentes (discos de radio r_f) inagotables:
la 1 a distancia d₁ con calidad q₁ (cerca, pobre), la 2 a distancia d₂ con
calidad q₂ (lejos, rica), separadas un ángulo θ visto desde el hormiguero.

**Agentes.** N hormigas puntuales off-lattice, rapidez constante v, estado =
posición + dirección + (buscando | volviendo desde la fuente i). Sin
interacción directa entre hormigas (sin volumen excluido).

**Feromona.** Un solo campo c(x, y) en una grilla de celdas Δx, con depósito
**aditivo** y evaporación exponencial de tasa λ. Sin difusión en v0.

**Reglas.**
1. *Buscando, sin feromona a la vista:* caminata persistente (dirección +
   ruido chico fijo σ₀, independiente de η).
2. *Buscando, con feromona a la vista:* K sensores a distancia r_s en un cono
   de ±60° hacia adelante; la hormiga apunta al sensor de mayor concentración
   (si supera un umbral c_min) y **ahí entra el ruido** (ver abajo).
3. *Toca una fuente:* carga comida y pasa a "volviendo".
4. *Volviendo:* camina en línea recta al hormiguero (integración de camino) y
   deposita q_i por paso en la celda donde está.
5. *Llega al hormiguero:* entrega q_i, y elige la dirección de salida mirando
   la feromona en un anillo de 360° alrededor del hormiguero (misma regla del
   máximo, mismo ruido). Sin feromona: dirección al azar.

**Ruido, dos definiciones.**
- Def. 1 (η): a la dirección elegida se le suma U[−η/2, η/2]. Idéntico a Vicsek.
- Def. 2 (p): con probabilidad p la hormiga elige una dirección uniforme en
  [0, 2π) en vez de la del rastro; con 1 − p sigue el rastro sin error.

**Decisiones tomadas y por qué.**
- *Depósito aditivo, no máximo.* Con máximo (AntSimulator) la concentración no
  depende de cuántas hormigas pasan, así que no hay realimentación positiva ni
  competencia entre rastros: no puede haber "atrapamiento".
- *Una feromona + vuelta directa al hormiguero, no dos campos.* Las hormigas
  reales integran camino; saca un campo entero, su tasa de evaporación y su
  depósito (tres parámetros menos). Costo: con vuelta perfecta no existen
  hormigas perdidas (afecta al subtema 1, no a la pregunta principal).
- *Elección en anillo al salir.* Sin esto, la hormiga que vuelve de la fuente 1
  y da media vuelta nunca ve el rastro a la 2 (queda fuera del cono): no habría
  reclutamiento entre rastros, solo fidelidad a "mi" fuente. La decisión
  colectiva ocurre en el hormiguero.
- *Sensores fijos, no 32 muestras al azar.* El muestreo al azar de AntSimulator
  mete un ruido propio que no controla η.
- *Def. 2 = "dirección al azar", no "mantener dirección".* Sobre un rastro
  recto, mantener la dirección es seguir el rastro: p no haría nada.
- *El ruido η NO afecta la caminata sin feromona.* Así la exploración inicial
  existe también con η = 0.

## 3. Hipótesis (antes de correr)

Del planteo original:
- **H1.** La recolección R(η) con dos fuentes tiene un máximo en un ruido
  intermedio.
- **H2.** Con una sola fuente R(η) es monótona decreciente.
- **H3.** χ = N·Var(Φ) tiene un máximo y cae cerca del ruido que maximiza R.

Predicciones mías al cuestionar el planteo (también a contrastar):
- **P1. Condición de no trivialidad.** Por hormiga, la fuente i rinde
  q_i·v/(2d_i). Para que la rica convenga hace falta q₂/d₂ > q₁/d₁. La
  concentración de un rastro es ∝ n_i·q_i/d_i y la probabilidad de descubrir una
  fuente al azar es ∝ 1/d_i, así que la rica gana "sola" si
  q₂/d₂² ≳ q₁/d₁². La ventana interesante sería
  **d₂/d₁ < q₂/q₁ < (d₂/d₁)²**. Fuera de ella espero que no haya máximo.
- **P2.** Con la regla del máximo, el rastro más débil no recibe ningún
  seguidor salvo por error. A η = 0 espero atrapamiento, pero el resultado va a
  depender de la carrera inicial de descubrimiento (mucha varianza entre
  realizaciones).
- **P3.** Con la def. 1 (uniforme de ancho η) el error solo puede llevar una
  hormiga al otro rastro si η/2 ≳ θ: espero un umbral que depende del ángulo θ
  entre fuentes, es decir, de la geometría. Con la def. 2 la fuga al otro
  rastro existe para todo p > 0 y la curva debería ser suave. Si P3 se cumple,
  es un argumento fuerte contra la def. 1.
- **P4.** El ruido necesario para mudar la colonia puede ser tan alto que lo
  ganado por mudarse se pierda en hormigas que no siguen nada. Si pasa, el
  máximo va a ser bajo o inexistente y H1 no se sostiene tal cual.
- **P5.** Con η = 2π en la def. 1 la hormiga dentro de la feromona hace una
  caminata difusiva de paso corto: la recolección puede caer **por debajo** del
  piso sin feromona. Con p = 1 en la def. 2 cae exactamente al piso.

---

## 4. Simulación

Prototipo en `hormigas.py` (motor), `barrido.py` (grilla en paralelo),
`exp1.py`, `exp2.py`, `exp3.py` (experimentos), `figuras.py`, `foto.py`.
Parámetros base: N = 200, L = 100, v = 1, Δt = 1, Δx = 1, d₁ = 15, d₂ = 30,
q₁ = 1, r_f = r_h = r_s = 3, λ = 0,01, c_min = 0,05, cono ±60° con 7 sensores,
θ = 90°. T = 24000 pasos; ventana estacionaria = último 40 %. 6 realizaciones
por punto (4 en `exp3`). Barras = error estándar de la media entre
realizaciones, como en el TP2.

Cambios al modelo v0 hechos **después** de las primeras corridas (y por qué):

1. **La hormiga ve la comida a distancia r_s y va directo.** Sin esto, a ruido
   cero el rastro derivaba hasta quedar tangente a la fuente y en 1 de 4
   realizaciones la colonia entera perdía la fuente. Era un defecto del
   modelo, no un efecto del ruido (`chequeo0.py`: 8 de 8 estables después).
2. **Protocolo dinámico: la fuente rica aparece en t = 4000**, cuando la
   colonia ya explota la pobre. Con las dos fuentes desde t = 0 el resultado a
   ruido cero lo decide la carrera inicial de descubrimiento (P2): con
   q₂/q₁ = 6 la rica gana sola en 3 a 5 de 6 realizaciones y no queda nada
   para que el ruido arregle. Es el diseño de Dussutour et al. (2009).
3. **Dónde actúa el ruido** pasó a ser una variante: en todo el rastro
   ("todo") o solo al elegir la salida del hormiguero ("salida").

## 5. Medición

Rendimiento por hormiga medido: τ₁ ≈ 19 pasos ida y vuelta a la pobre,
τ₂ ≈ 49 a la rica. La ventaja real de la rica es a = (q₂/τ₂)/(q₁/τ₁) ≈
0,39·q₂/q₁: **1,55 / 2,3 / 4,65** para q₂/q₁ = 4 / 6 / 12. (Ojo: no es
q₂d₁/q₁d₂, porque los radios de fuente y hormiguero acortan el camino.)

Recolección R, protocolo dinámico. R(0) = 10,53 en todos los casos (colonia
atrapada, Φ = 0 en 6 de 6). Piso sin feromona = 1,65 (q₂/q₁ = 6).

| q₂/q₁ (a) | ruido en | def. 1 (η): mejor R con Φ>0,5 | def. 2 (p): mejor R con Φ>0,5 | ¿supera R(0)? |
|---|---|---|---|---|
| 4 (1,55) | todo | 1,66 (η=2,5) | 1,54 (p=0,2) | no / no |
| 4 (1,55) | salida | 6,67 (η=2) | 4,59 (p=0,6) | no / no |
| 6 (2,3) | todo | 7,30 (η=2) | 3,01 (p=0,15) | no / no |
| 6 (2,3) | salida | **11,44** (η=2) | 9,61 (p=0,4) | sí, +9 % / no |
| 12 (4,65) | todo | **14,07** (η=2) | 9,37 (p=0,1) | sí, +34 % / no |
| 12 (4,65) | salida | **22,42** (η=2) | **23,07** (p=0,3) | sí, ×2,1 / sí, ×2,2 |

Otras mediciones:
- **Φ** salta de ≈0 a 0,75–0,9 en un umbral de ruido y después baja hacia 0,5.
  En el umbral las realizaciones son bimodales (unas en 0,1, otras en 0,9):
  figuras `fig2_phi_chi.png`, `fig2b_phi_chi_Q12.png`.
- **Umbral con la def. 1:** η ≈ 2 rad para q₂/q₁ = 4, 6 y 12, para "todo" y
  "salida", y para θ = 90° y 180°. No se mueve con nada de lo que varié.
- **Umbral con la def. 2 ("salida"):** p ≈ 0,5 / 0,3 / 0,17 para q₂/q₁ =
  4 / 6 / 12. Baja cuando la rica es mejor. Con θ = 180° queda igual.
- **χ = N·Var temporal de Φ:** no tiene máximo; crece monótona con el ruido.
- **N·Var de Φ entre realizaciones:** sí tiene un pico, en el umbral.
- **Control con una fuente:** R decrece siempre (0 de 4 variantes con máximo).
- **Protocolo estático** (ambas fuentes desde t = 0, q₂/q₁ = 6): R medio no
  tiene máximo interior; el ruido baja el promedio pero elimina las
  realizaciones atrapadas (peor caso 10,5 → 16,2 con p = 0,15 al salir).
- **Elección proporcional** en el hormiguero (Deneubourg, P ∝ (k + c)², k =
  0,5), def. 2 al salir: máximo con q₂/q₁ = 4 (13,95 en p = 0,05, +39 %) y con
  6 (20,78 en p = 0,05, ×2,1; 85 % del óptimo teórico N·q₂/τ₂ = 24,5).
  A p = 0 sigue atrapada (4 de 4). Figura `fig5_variantes.png`.

## 6. Contraste con la hipótesis

- **H1 (máximo de R a ruido intermedio): se cumple solo con condiciones.**
  Hace falta (i) que la colonia esté atrapada en la pobre —garantizado solo en
  el protocolo dinámico— y (ii) que la ventaja a de la rica supere un umbral
  que depende de la regla de elección: entre 2,3 y 4,65 con la regla del
  máximo y def. 2; por debajo de 1,55 con la regla proporcional. Además la
  curva no es una loma suave: baja, salta hacia arriba en el umbral de mudanza
  y vuelve a bajar. El máximo está pegado al salto.
- **H2 (una fuente: el ruido siempre perjudica): se cumple** en las 4
  variantes.
- **H3 (pico de χ cerca del óptimo): no se cumple** con la definición del TP2.
  La mudanza es brusca y no vuelve atrás, así que dentro de una realización Φ
  no fluctúa entre estados. Lo que sí tiene pico en el umbral es la varianza
  entre realizaciones.
- **P1 (ventana d₂/d₁ < q₂/q₁ < (d₂/d₁)²): parcialmente.** La mitad de arriba
  se ve: con q₂/q₁ = 6 > 4 y fuentes desde t = 0 la rica gana sola casi
  siempre. No barrí valores dentro de la ventana en el protocolo estático.
- **P2 (a η = 0 manda la carrera inicial): se cumple** en el estático.
- **P3 (el umbral de la def. 1 depende de θ): refutada como la escribí.** El
  umbral η ≈ 2 no cambió entre θ = 90° y 180°. Lo fija el **cono de los
  sensores**: η/2 ≈ 1 rad ≈ 60°. Con error menor al cono la hormiga recupera
  el rastro y el ruido no hace nada (meseta); con error mayor lo pierde. El
  control con una fuente colapsa en el mismo η. La objeción a la def. 1 se
  mantiene, por otra razón: su umbral es un parámetro del sensor.
- **P4 (el ruido necesario para mudarse puede costar más de lo que rinde): se
  cumple** con la regla del máximo y a ≤ 2,3.
- **P5:** con ruido en todo el rastro, R cae por debajo del piso sin feromona
  con las **dos** definiciones (0,86 contra 1,65). Me equivoqué en la parte de
  la def. 2: con p = 1 la hormiga dentro de la feromona también difunde.

## 7. Modificación

Ya hechas: protocolo dinámico, ruido solo en la salida, θ = 180°, elección
proporcional, tres calidades (ver etapas 4 y 5).

Qué explica el costo del ruido: una hormiga que yerra pasa a explorar un
recinto grande y tarda en volver. Con p = 0,2 al salir, R cae a la mitad sin
que nadie se haya mudado. Ese costo depende del tamaño del recinto L.

Qué explica el umbral con la regla del máximo: el rastro débil no recibe a
nadie salvo por error, así que la mudanza ocurre recién cuando los errores
solos lo hacen más fuerte que el rastro establecido. Estimación: el rastro 2
supera al 1 cuando p·π₂·q₂ ≳ (1 − p)·q₁, o sea **p_c ≈ 1/(1 + π₂·q₂/q₁)**, con
π₂ la fracción de hormigas erradas que terminan en la rica. Con π₂ = 0,4 da
0,38 / 0,29 / 0,17 contra 0,5 / 0,3 / 0,17 medidos. π₂ está ajustado, no
medido por separado.

No se llegó a hacer: dependencia con N, λ, L y el horizonte T; grilla fina
cerca del umbral; d₂/d₁ distinto de 2; reescalar distancia y rapidez a la
vez; elección proporcional con ruido en todo el rastro y con def. 1; tiempo de
mudanza contra ruido (está calculado en `resumen` pero no lo analicé).

## 8. Generalización

El error individual solo paga cuando hay algo que descubrir y la colonia no lo
descubre sola: sirve para **escapar** de una decisión colectiva que quedó
vieja, no para explotar mejor una decisión buena. Cuánto error hace falta lo
fija la rigidez de la regla de elección (máximo: mucho; proporcional: poco), y
si conviene lo fija la comparación entre lo que rinde la fuente nueva y el
tiempo que pierde una hormiga errada en volver. Con una sola fuente no hay
nada que ganar y el ruido solo resta.

---

## Subtemas (sondeo, no resultados)

**1. Hormigas perdidas.** Con vuelta directa al hormiguero nadie se pierde
para siempre; la "perdida" es la que erró y está explorando. Su fracción es
exactamente el costo del ruido de la etapa 7. Para contar: "tiempo sin pasar
por el hormiguero mayor que k viajes" es mejor que "cruzó el borde", porque no
depende de L en la definición (aunque el valor sí depende de L). Para que
haya perdidas de verdad hace falta sacar la integración de camino y agregar la
feromona "a casa": es otro modelo. No lo construí.

**2. Espirales de la muerte.** `espiral.py`: una feromona que todas depositan
y siguen, sin hormiguero ni comida, recinto periódico, 108 corridas. Aparecen
molinos reales (toda la colonia en un anillo cerrado, `fig6_espiral.png`) en 3
de 54 corridas con η entre 0,1 y 0,4, y en ninguna de las 18 con η = 0, donde
se forman carriles rectos que dan la vuelta al recinto periódico. El radio
del anillo es del orden del lado del recinto. Mi medida de "girando" da falsos
positivos con η = 1,5 (el ruido solo acumula giro). Conclusión del sondeo: se
puede replicar con reglas mínimas, pero es raro (≈5 %), todo-o-nada, y su
tamaño lo fija la geometría (recinto y sensores). No confirma la idea de que
la espiral sea "el extremo de seguir demasiado bien": no apareció a η = 0.

## Bibliografía: qué se verificó

Verificado contra Crossref/PubMed (autores, año, revista, páginas) y con el
abstract leído:
- Dussutour, Beekman, Nicolis, Meyer (2009), Proc. R. Soc. B 276:4353-4361.
  *Pheidole megacephala* elige la mejor fuente aunque el ambiente cambie; un
  modelo estocástico muestra que el ruido cumple un rol funcional.
- Beekman, Sumpter, Ratnieks (2001), PNAS 98:9703-9706. Transición de primer
  orden con histéresis entre forrajeo desorganizado y organizado según el
  tamaño de la colonia.
- Nicolis, Deneubourg (1999), J. Theor. Biol. 198:575-592. Competencia entre
  rastros, diagrama de bifurcación. **No trata de ruido óptimo.**
- Shiraishi et al. (2019), J. Theor. Biol. 465:7-16. En simulación, la mezcla
  óptima de hormigas deterministas y estocásticas depende del ambiente. Es un
  óptimo de distribución, no de un único nivel de ruido.
- Couzin et al. (2002), J. Theor. Biol. 218:1-11; Couzin, Franks (2003), Proc.
  R. Soc. B 270:139-146; Delsuc (2003), PLoS Biol. 1:e37; D'Orsogna et al.
  (2006), PRL 96:104302; Calovi et al. (2014), New J. Phys. 16:015026;
  Schneirla (1944), Am. Mus. Novitates 1253. Los abstracts de Couzin 2002 y
  D'Orsogna 2006 no nombran "milling"; Calovi 2014 sí.

Existen (datos bibliográficos verificados) pero **no pude leer el contenido**:
- Deneubourg, Pasteels, Verhaeghe (1983), J. Theor. Biol. 105:259-271.
- Deneubourg, Aron, Goss, Pasteels (1990), J. Insect Behav. 3:159-168. La forma
  (k + A)ⁿ/((k + A)ⁿ + (k + B)ⁿ) con n ≈ 2 la confirma una fuente secundaria
  (Perna et al., arXiv:1201.5827). **k ≈ 20 no está verificado.**
- Beckers, Deneubourg, Goss, Pasteels (1990), Insectes Sociaux 37:258-267. No
  pude confirmar en la fuente que *Lasius niger* quede atrapada en la pobre.
- Meyer, Beekman, Dussutour (2008), LNCS 5040:415-425.

Ningún abstract leído afirma una curva de recolección con pico en un ruido
intermedio. No cites esa frase como resultado publicado.

AntSimulator (rama master, MIT): confirmado depósito por máximo, evaporación
lineal, sin difusión, 32 muestras, `liberty_coef` corta el muestreo. Dos
correcciones a tu lectura: el cono es de ±45° (no ±90°) y el ruido angular
±0,02π se suma siempre, no solo cuando no hay marcador.

---

## Agregado después de la primera devolución (2026-11-30)

**Criterio para t₀** (`estacionario.py`, `fig7_estacionario.png`). Con una
sola fuente, R(t) entra en su banda estacionaria en t_est = 2050 ± 260 pasos a
p = 0 (8 realizaciones, máximo 2500). Con p = 0,05 y 0,3 la mediana es 500 y
200 pasos; los dos valores altos de cada grupo (2000–5200) son excursiones de
3σ, no rastro sin formar. t₀ = 4000 ≈ 2·t_est(p = 0).

**Animaciones** (`anim.py`, carpeta `animaciones/`): cuatro casos, con Φ(t) y
R(t) al costado.

**Lo que las animaciones mostraron y las curvas no.** Con la regla del máximo
y p = 0,3 (caso B), antes de que aparezca la fuente rica la colonia **no está
organizada sobre la pobre**: R ≈ 1,5 contra 10,5 a p = 0, y casi todas las
hormigas están dispersas explorando. Cuando aparece la rica, Φ salta en unos
200 pasos porque ya hay exploradoras por todos lados. O sea: en ese punto no
se ve "una colonia atrapada que escapa", se ve una colonia mayormente
desordenada que encuentra algo mejor. El máximo de R contra R(0) es real,
pero el mecanismo no es el que tenía en mente la pregunta.

Por qué pasa: una hormiga que yerra tarda ≈ 420 pasos en reencontrar el rastro
corto a la pobre (≈ 22 viajes), así que con p = 0,3 solo el 13 % está en el
rastro. El rastro a la rica es 2,7 veces más largo, se reencuentra antes, y
cada viaje dura más (menos decisiones por unidad de tiempo): ahí el 47 % está
en el rastro con el mismo p. La fuente lejana tolera mejor el ruido, y eso
infla el máximo sin tener que ver con descubrir.

Con la regla proporcional y p = 0,05 (caso D) la imagen se parece más a la
idea original: hay rastro firme a la pobre, la mudanza tarda unos 800 pasos y
termina con Φ = 0,98. Aun así, antes de la mudanza R ≈ 5: la mitad de la
colonia ya está explorando.

Consecuencia: el costo del error está dominado por cuánto tarda en volver una
hormiga errada, que depende del tamaño del recinto. Una regla que lo acotaría
sin depender de L: la exploradora que no encuentra nada en un tiempo τ_g
vuelve al hormiguero (ya se supone que sabe volver). No está probada.

---

## Motor v2: reglas de AntSimulator y escalas en metros (2026-11-30, segunda devolución)

Motivo: en el prototipo v1 las hormigas quedaban demasiado dispersas. Leí
`ant.hpp`, `worker.hpp`, `ant_updater.hpp`, `direction.hpp`, `world_grid.hpp`,
`colony.hpp` y `config.hpp` completos y reescribí el motor (`motor2.py`).

**Qué tenía mal el v1 respecto de AntSimulator** (y por eso se dispersaba):
1. La exploradora caminaba casi recta. En AntSimulator, sin marcadores, cada
   0,25 s apunta a un punto al azar del cono de ±45°: es un zigzag que se
   queda más cerca del hormiguero.
2. No había feromona "a casa" ni reloj interno. En AntSimulator la intensidad
   del marcador es I₀·e^(−0,05·t), con t = tiempo desde que salió del
   hormiguero o de la comida; seguir el máximo lleva al origen.
3. No había autonomía. En AntSimulator, a los 225 s sin pasar por el
   hormiguero ni por comida la hormiga vuelve a "recargar"; a los 300 s se la
   retira y reaparece en el hormiguero. Es lo que impide la dispersión.
4. El ruido era otro. El de AntSimulator es ±0,02π cada 0,25 s más el corte
   del muestreo (`liberty`, 0,1–1 % por muestra): la hormiga casi nunca
   abandona un rastro.

**Escala.** 1 cm = 4,7 px de AntSimulator (media hormiga). Con eso v = 8,5
cm/s, alcance del muestreo 8,5 cm, hormiguero de 4,3 cm de radio, celda 1 cm.
Tus números (hormiga 1 cm de radio, fuente 10 cm de radio a 3 m) equivalen a
una fuente a 1400 px en el mundo de 1920 px de AntSimulator. Recinto 8 m × 8 m,
hormiguero en (1,5; 1,5), N = 300, Δt = 0,05 s.

**Agregados que no son de AntSimulator:** calidad q de la fuente (multiplica
el marcador a comida y la comida entregada), fuente 2 que aparece en t₀,
fuentes inagotables, y `p_expl` (probabilidad de salir como exploradora).

**Resultados (una semilla cada uno; `prueba2.py`, `prueba2b/c/d.py`):**
- *Una fuente a 3 m:* primer hallazgo a los 120 s. A los 8 min toda la
  colonia está en el rastro: ≈150 de ida y ≈150 de vuelta, ≈260 entregas por
  minuto (300 hormigas / 70 s de ida y vuelta = 257). Nadie queda disperso.
- *Pérdidas:* ≈400 reapariciones por salir del recinto en los primeros 8 min
  (el hormiguero está a 1,5 m de dos paredes), y 37 por autonomía. Después,
  casi ninguna.
- *Fuente 2 a 6 m, aparece en t = 540 s:* **no la descubre nadie en 30 min
  simulados**, con q₂/q₁ = 1, 4 o 12. La colonia queda atrapada del todo.
- *Subiendo el ruido angular* (0,06π a 0,3π) *o `liberty`* (0,03 a 0,3):
  tampoco la descubren. Con 0,3π o `liberty` 0,1 el rastro a la fuente 1 se
  degrada o tarda mucho en formarse; con `liberty` 0,3 la colonia casi no
  junta nada. O sea: en este modelo el ruido rompe el rastro antes de servir
  para explorar.
- *Con exploradoras a propósito* (p_expl = 0,01 / 0,05 / 0,2): la recolección
  baja a 246 / 200 / 112 por minuto y la fuente 2 recién se toca a los 1861 s
  con p_expl = 0,2, sin ninguna entrega.

**Lectura.** Con una autonomía de 300 s y caminata en zigzag, una fuente a 6 m
queda fuera del radio de exploración. La fuente 1 a 3 m ya está cerca del
límite (primer hallazgo a los 120 s con 300 hormigas). El problema dejó de ser
el ruido y pasó a ser la geometría: con d₁ = 3 m y d₂ = 2·d₁ no hay nada que
el ruido pueda descubrir.

Otra diferencia de fondo con el v1: acá el depósito es por máximo, así que un
rastro no se refuerza con más hormigas. Lo que compite en el hormiguero es
q·e^(−k·τ): la fuente 2 le gana a la 1 solo si q₂/q₁ > e^(k(d₂−d₁)/v) ≈ 5,8.
No lo llegué a ver en simulación porque la fuente 2 nunca se descubrió.

**Videos** (`video2.py`): `animaciones/v2_una_fuente.mp4` (3 min, ×3) y
`animaciones/v2_dos_fuentes.mp4` (3 min, ×6, la fuente 2 aparece en t = 540 s
con q₂/q₁ = 8). Los videos del prototipo viejo quedaron en `animaciones/v1/`.

---

## Motor v2 con fuentes cercanas: d₁ = 1,5 m, d₂ = 3 m (2026-11-30, tercera devolución)

Recinto 5 m × 5 m, hormiguero en (1,5; 1,5), N = 300, θ = 90°. El resto igual
que AntSimulator. Scripts: `cerca1.py`, `cerca2.py`, `cerca3.py`,
`fig_cerca3.py`, `videos3.sh`.

**Hipótesis escritas antes del barrido** (a partir de la cuenta del máximo):
en el hormiguero compiten q·e^(−k·τ), así que la fuente 2 debería ganar solo
si q₂/q₁ > e^(k(d₂−d₁)/v) = e^(0,05·17,6) ≈ 2,4. Predicción: con q₂/q₁ = 2 la
colonia no se muda aunque descubra la fuente 2; con 4 y 8 sí.

**Formación del rastro** (4 semillas): primer hallazgo entre 19 y 31 s; a los
4–8 min la colonia entrega 550–557 cargas por minuto y no cambia más. Se fijó
t₀ = 480 s para la aparición de la fuente 2.

**Con el ruido original de AntSimulator** (4 semillas, 40 min): la fuente 2
se descubre en 2 de 4, recién a los 1506 y 1726 s, y la colonia no se muda con
ningún q₂ (0 a 1 entrega por minuto desde la fuente 2).

**Subiendo las perillas propias de AntSimulator** (q₂/q₁ = 8, 3 semillas):
ruido angular 0,06π / 0,12π / 0,2π y `liberty` 0,03 / 0,1. Ninguna mudanza en
40 min; la recolección baja de 555 a ≈540 / 508 / 492.

**Con probabilidad p de salir como exploradora** (agregado mío; 4 semillas,
60 min, R = comida por minuto en los últimos 10 min). Figura
`fig8_v2_recoleccion.png`, tabla `datos/cerca3_tabla.txt`.

| p | una fuente | q₂/q₁ = 2 | q₂/q₁ = 4 | q₂/q₁ = 8 |
|---|---|---|---|---|
| 0 | 554 | 555 | 555 | 583 |
| 0,005 | 530 | 532 | 538 | 1172 |
| 0,01 | 515 | 514 | 527 | 1295 |
| 0,02 | 466 | 465 | **797** | **1673** |
| 0,05 | 389 | 405 | 756 | 1578 |
| 0,1 | 289 | 326 | 592 | 1371 |
| 0,2 | 184 | 226 | 402 | 906 |
| 0,3 | 132 | 168 | 325 | 575 |

- **Una fuente:** R decrece siempre con p.
- **q₂/q₁ = 2:** sin máximo; Φ no pasa de 0,3. Coincide con la predicción.
- **q₂/q₁ = 4:** máximo en p = 0,02 (+44 % sobre p = 0).
- **q₂/q₁ = 8:** máximo en p = 0,02 (×2,9 sobre p = 0).
- A p = 0 la colonia queda atrapada (Φ ≤ 0,04 en las 12 corridas).

**Lo que no cierra todavía.**
- A los 60 min muchas corridas siguen en plena mudanza: con q₂/q₁ = 8 y p
  entre 0,005 y 0,02 hay semillas con Φ = 0,99 y otras con Φ = 0,00–0,19. El
  valor de R y la posición del máximo dependen del horizonte de 60 min. El
  tiempo de mudanza, cuando ocurre, va de 14 a 59 min.
- Solo 4 semillas; las barras a p chico son grandes (±250–380 con q₂/q₁ = 8).
- No barrí N, la autonomía, k ni θ. Con θ = 90° el rastro a la fuente 2 se
  une al de la fuente 1 cerca del hormiguero (se ve en el video); con otro
  ángulo puede cambiar.
- p es un agregado mío: AntSimulator no tiene exploradoras. Sus perillas de
  ruido no producen mudanza en este escenario.
- Las reapariciones (hormigas que salen del recinto o agotan la autonomía)
  suben de ≈200 a ≈3900 por hora entre p = 0 y p = 0,3: es el observable de
  "hormigas perdidas" y sale gratis.

**Videos** (1080p en `animaciones/`, copias de 720p en `animaciones/liviano/`):
- `v3_una_fuente_lento.mp4`: una fuente a 1,5 m, ×3, de t = 0 a 9 min.
- `v3_mudanza_completa.mp4`: q₂/q₁ = 8, p = 0,02, ×9, de t = 0 a 27 min.
- `v3_mudanza_lenta.mp4`: el mismo caso, ×3, de t = 9:20 a 18:20.
Los de 3 m y 6 m quedaron en `animaciones/v2_lejos/`.

---

## Confirmación del máximo: 10 semillas, 120 min simulados (2026-11-30)

`cerca4.py`, `fig_cerca4.py`, tabla `datos/cerca4_tabla.txt`, figura
`fig9_v2_confirmacion.png`. Misma geometría (1,5 m y 3 m), q₂/q₁ = 4 y 8,
p ∈ {0; 0,005; 0,01; 0,02; 0,05; 0,1; 0,2}, 140 corridas.

Tres medidas: R final (comida por minuto en los últimos 10 min) a los 60 y a
los 120 min, y comida acumulada (media por minuto en los 120 min completos).

| p | q=4: R 60 | q=4: R 120 | q=4: acum. | q=8: R 60 | q=8: R 120 | q=8: acum. |
|---|---|---|---|---|---|---|
| 0 | 555 ± 0 | 554 ± 0 | 544 ± 0 | 566 ± 11 | 703 ± 148 | 588 ± 44 |
| 0,005 | 584 ± 36 | 822 ± 79 | 618 ± 34 | 1232 ± 237 | 1969 ± 80 | 1260 ± 127 |
| 0,01 | 577 ± 37 | **925 ± 43** | 662 ± 27 | 1341 ± 200 | **2000 ± 6** | 1294 ± 95 |
| 0,02 | **751 ± 51** | **926 ± 22** | **716 ± 23** | **1637 ± 139** | 1889 ± 38 | **1466 ± 69** |
| 0,05 | 713 ± 22 | 735 ± 20 | 635 ± 12 | 1543 ± 58 | 1666 ± 26 | 1341 ± 46 |
| 0,1 | 580 ± 12 | 605 ± 16 | 524 ± 5 | 1390 ± 22 | 1423 ± 32 | 1193 ± 30 |
| 0,2 | 398 ± 7 | 404 ± 8 | 368 ± 6 | 891 ± 32 | 931 ± 30 | 800 ± 25 |

(± = error estándar de la media entre 10 semillas.)

**Qué se confirma.**
- El máximo existe con las tres medidas y con las dos calidades, fuera de las
  barras de error. Comida acumulada en 120 min: +32 % con q₂/q₁ = 4 y ×2,5
  con q₂/q₁ = 8, las dos en p = 0,02.
- A p = 0 la colonia queda atrapada: 0 de 20 corridas mudadas a los 60 min; a
  los 120 min, 1 de 10 con q₂/q₁ = 8 (descubrimiento espontáneo en el minuto
  95) y 0 de 10 con q₂/q₁ = 4.
- A los 120 min se mudaron 9–10 de 10 corridas con q₂/q₁ = 8 para todo p > 0,
  y 6 a 9 de 10 con q₂/q₁ = 4 para p entre 0,005 y 0,1.

**Qué cambia respecto de la corrida de 4 semillas.**
- **El máximo de R final se corre hacia p más chico cuando el horizonte es más
  largo:** con q₂/q₁ = 8 está en p = 0,02 a los 60 min y en p = 0,005–0,01 a
  los 120 min. Tiene sentido: una vez mudada, la colonia rinde más cuanto
  menos explora; explorar poco solo demora la mudanza. Con tiempo infinito el
  óptimo de R final tendería a p → 0⁺.
- Por eso la medida honesta es la **comida acumulada**, que incluye el costo
  de tardar: su máximo queda en p = 0,02 con las dos calidades.
- **Tiempo de mudanza** (mediana desde que aparece F2, q₂/q₁ = 8): 48 / 44 /
  24 / 16 / 19 / 16 min para p = 0,005 / 0,01 / 0,02 / 0,05 / 0,1 / 0,2. Baja
  con p y se satura en ≈16 min. Con q₂/q₁ = 4: 87 / 75 / 48 / 38 / 46 / 30.

**Sigue sin comprobar:** otros N, autonomía, k y θ; q₂/q₁ = 2 con 10 semillas
(quedó con 4); horizontes más largos que 120 min.

**Decisión del usuario (2026-11-30):** el parámetro de control del trabajo es
p, la probabilidad de salir a explorar.

## 2026-12-08 — Consigna del TP Final

Se redactó `CONSIGNA.md` a partir de `PLAN_ACORDADO.md` y de las correcciones
de la primera parte del final. No se corrió ninguna simulación.

**Qué quedó definido por el usuario (2026-12-08):**
- Las dos fuentes están desde t = 0 y son inagotables en principio.
- Dos disposiciones fijas, 90° y 180°, tratadas como experimentos separados;
  se arranca con la misma distancia a las dos fuentes.
- q₁ = 1 y q₂ en potencias de 2 (1 a 64).
- Feromona R (retorno) y φ (fuente, con la calidad q_i). La vuelta al
  hormiguero sigue la feromona R: misma regla, invertida.
- Bordes reflectantes; se elimina la autonomía.
- N = 300 y v = 8,5 cm/s; los radios de hormiga, fuente y hormiguero dejan de
  ser parámetros.

**Sin confirmar:** los siete puntos de la última sección de `CONSIGNA.md`. En
particular, no se midió si Q(P_e) tiene un máximo interior con las dos
fuentes desde el inicio.
- Confirmado por el usuario: P_e es el eje del barrido, con valores discretos representativos. Se actualizó `LEEME.md` para quien arranca el motor definitivo.
- Decisión del usuario (2026-12-08): hormigas es el tema definitivo. `hormigas` queda como única rama; tribus y epidemia se archivan en las etiquetas `archivo/tribus` y `archivo/epidemia`.

## 2026-12-09 — Motor definitivo (Java) y primeras pruebas

Motor nuevo en `src/ss/hormigas/` (Java 21, cell index method). Decisiones y su
justificación en `docs/DECISIONES.md`.

**Lo que se vio al implementar la consigna al pie de la letra** (A, q₂ = 8,
P_e = 0,05, 20 min, 1 semilla; `out/prueba1`): 113 entregas en 20 min y 1554
abandonos. Con I = I₀·q·e^(−λ·edad) las marcas R más nuevas quedan lejos del
hormiguero, así que seguir la más fuerte no lleva a casa: las vueltas son
caminatas al azar y los rastros φ quedan como lazos.

**Cambio 1:** t₀ de la marca = instante en que la hormiga empezó el tramo (lectura
del pizarrón: la feromona guarda t₀). 351 entregas (`out/prueba2`). Quedan lazos
y hormigas que pasan de largo la fuente.

**Cambio 2:** llegar a una fuente o al hormiguero cuando está a menos del radio
de visión, en cualquier dirección; la que vuelve sin comida sale en una
dirección al azar. Entre 1000 y 9000 entregas en 30 min según λ y α
(`out/sondeo`, 1 semilla por punto).

**Sondeo con 5 semillas y 1 h** (`out/sondeo2`, A, q₂ = 8, P_e = 0,05): el
régimen no es estacionario en sentido estricto. La colonia reparte las
hormigas entre las dos fuentes y a veces cambia de fuente en medio de la
corrida. Con λ = 0,1 s⁻¹ una semilla queda atrapada en F₁ toda la hora (3834
entregas de F₁ contra 6 de F₂ en los últimos 10 min).

### Hipótesis antes del barrido (escritas antes de correrlo)

Parámetros elegidos: λ = 0,05 s⁻¹, α = 0,3 rad, λ̃ = 0,2 cm⁻¹, τ = 0,5 s,
autonomía = ln(1000)/λ = 138 s, cono de 45° de apertura total, dt = 0,1 s.

1. Control (una fuente, y q₂ = 1): Q baja monótonamente con P_e. Explorar no
   tiene nada que descubrir.
2. q₂ grande (≥ 8): con P_e muy chica algunas realizaciones quedan atrapadas en
   F₁, Q baja y la barra de error es grande. Con P_e intermedia se escapa más
   seguido. Con P_e alta el costo de las exploradoras domina. Espero un máximo
   interior de Q en P_e ≈ 0,02–0,05.
3. q₂ = 2: el máximo, si existe, es más chato que con q₂ grande.
4. Disposición B: los rastros a F₁ y F₂ salen en sentidos opuestos y no se
   cruzan, así que pasar de uno a otro depende más de las exploradoras; espero
   el óptimo en una P_e igual o mayor que en A.
5. ⟨T_v⟩ crece con P_e (las exploradoras hacen viajes largos), así que el
   óptimo por tiempo de viaje cae en el borde inferior del rango.

## 2026-12-09 (sigue) — Qué cambio hace falta de verdad

Comparación de variantes en A, q₂ = 8, P_e = 0,02, 1 h, 5 semillas (`analisis/variantes.py`):
consigna literal Q = 0,94 ± 0,18; solo t₀ de tramo 0,70 ± 0,17; solo llegada a d < r_v
25 ± 14; las dos 23 ± 10. **Lo que hace funcionar el modelo es la llegada a menos del radio
de visión; el cambio de t₀ no hace falta.** Se volvió a t₀ = instante del depósito, como en
la consigna, y se relanzó el barrido desde cero (el anterior usaba t₀ de tramo y se borró).
Lo que se escribió arriba sobre el "cambio 1" vale solo con la llegada por cono.

Sondeo de λ y α con el modelo final (`out/sondeo3`, 4 semillas): ningún par da un régimen
distinto; se mantienen λ = 0,05 s⁻¹ y α = 0,3 rad. Las hipótesis de arriba siguen en pie
para el barrido nuevo.

## 2026-12-09 (sigue) — Paso temporal y costo del barrido

Estudio de dt (A, q₂ = 8, P_e = 0,02, 2400 s, 10 semillas, α ∝ √dt): Q = 28 ± 21 con
dt = 0,05 s, 22 ± 15 con 0,1 s y 1,1 ± 0,1 con 0,25 s. Con 0,25 s las hormigas pierden el
rastro (562 llegadas a fuente contra 2981 en la semilla 1). Se queda dt = 0,1 s.

El barrido se lanzó primero con T_sim = 3600 s mientras corrían otros sondeos y avanzaba muy
lento. Una corrida sola de 2400 s tarda 2 a 4 s; se bajó T_sim a 2400 s (ajuste en
[1200, 2400] s), se agregó un modo de lote al motor (varias corridas por JVM) y se relanzó
el barrido de 20 semillas con la máquina libre.

## 2026-12-09 (sigue) — Barrido reducido para que entre en 20 minutos

Aun con la máquina libre y el modo de lote, el barrido de 20 semillas y 7 valores de q₂ se
proyectaba en casi una hora: dentro del barrido cada corrida tarda unos 14 s (hasta 46 s las
de P_e = 0 y las de B), no los 2 a 4 s de una corrida sola, porque las 10 corridas en paralelo
se reparten 4 núcleos de rendimiento y 6 de eficiencia. Se redujo la grilla a
**q₂ ∈ {1, 4, 16, 64}** (un valor por cada factor 4, que alcanza para ver la tendencia) y
**10 semillas**: 72 configuraciones por semilla, 720 corridas. Las corridas ya terminadas del
intento anterior se reusan. Las hipótesis de arriba no cambian; la 3 ("q₂ = 2 más chato") se
mira con q₂ = 4.

## 2026-12-09 (sigue) — Resultados del barrido y control de las hipótesis

Barrido completo: 720 corridas (A y B con q₂ ∈ {1, 4, 16, 64}, una fuente, 8 valores de P_e
contando el 0, 10 semillas, 2400 s), 1189 s de cómputo. Tabla en `out/analisis/barrido.csv`,
números citados en `presentacion/numeros.tex` (los escribe `analisis/figuras_ppt.py`).

- **Hipótesis 1 (control decreciente): se cumplió.** Una fuente: Q = 5,2 ± 2,0 con P_e = 0 y
  0,9 ± 0,3 con P_e = 0,3.
- **Hipótesis 2 (máximo interior en 0,02–0,05 para q₂ grande): no se cumplió.** El máximo de Q
  está en P_e = 0,005 o 0,01 para todos los q₂ y las dos disposiciones. Con P_e = 0,3, Q es el
  16–30 % del máximo. Contra P_e = 0 hay un indicio de que un poco de exploración ayuda (q₂ = 16:
  A 31,5 ± 22,7 contra 64,0 ± 29,9, 2,7 errores estándar; B 44,4 ± 36,5 contra 70,5 ± 32,6, 1,7).
- **Hipótesis 3 (q₂ chico más chato): no se ve.** Las curvas divididas por su máximo tienen la
  misma forma para todos los q₂, también la del control.
- **Hipótesis 4 (óptimo mayor en B): no se cumplió.** Mismo P_e* dentro de la resolución.
- **Hipótesis 5 (⟨T_v⟩ con óptimo en el borde inferior): compatible**, pero ⟨T_v⟩ no distingue
  entre 0,005 y 0,05; lo dominan los rodeos del rastro de cada realización.

Por qué explorar sirve tan poco: (1) las explotadoras sin marcas en el cono caminan al azar, así
que al principio todas exploran; con q₂ = 64 más del 76 % de las entregas viene de F₂ para todo
P_e, también con P_e = 0. (2) Una exploradora llega a una fuente en el 14–17 % de sus salidas; una
explotadora en el 62–89 % (A, q₂ = 16, salidas entre 1200 y 2200 s).

El desvío de Q entre realizaciones es del 17 al 89 % de la media: la colonia elige fuente en los
primeros minutos (con los mismos parámetros, la semilla 8 da Q = 101 y la 1 da Q = 6).

Animaciones: las corridas de 1200 s no repiten la del barrido con la misma semilla, porque el peso
de las marcas usa T_sim/2 como referencia y el redondeo cambia. Las semillas de las animaciones se
eligieron entre 24 corridas de 1200 s (`out/buscar`); la semilla 14 queda en F₁.

## 2026-12-10 — Ruido al seguir el rastro y búsqueda de un régimen con las dos fuentes

**Lo que se verificó en el motor (`Simulacion.direccion`).** El ruido angular U[−α, α] se
aplica solo a la exploradora en la ida y a cualquier hormiga sin marcas en el cono. La hormiga
que sigue un rastro toma exactamente el ángulo de K: no tiene ningún error. Con realimentación
positiva y sin error, la colonia se queda con la fuente que ganó al principio (biestabilidad
anotada el 2026-12-09).

**Qué se va a probar.** Se agrega al motor una opción `--eta`: la que sigue un rastro toma
ángulo de K + U[−η, η]. Con η = 0 el motor es idéntico al del barrido (no se sortea nada
extra). Sondeo corto: A, P_e = 0,02, q₂ ∈ {1, 4}, 2400 s, 4 semillas, ventana [1200, 2400] s.
También, con η = 0, se prueban λ, λ̃, apertura del cono, α y N.

**Hipótesis (escritas antes de correr).**
1. Con η = 0 cada corrida queda en una sola fuente: la fuente minoritaria aporta menos del
   10 % de las entregas en la mayoría de las semillas.
2. Con η intermedio (0,1 a 0,4 rad) las hormigas se salen del rastro seguido y las dos fuentes
   quedan con rastro: la minoritaria supera el 20 % con q₂ = 1, y Q cambia poco entre la
   primera y la segunda mitad de la ventana.
3. Con η grande (≥ 0,8 rad) el rastro se pierde y Q cae al nivel de la búsqueda al azar.
4. Con q₂ = 4 hace falta más η que con q₂ = 1 para que F₁ conserve caudal.
5. De los otros parámetros, espero que solo una memoria más corta (λ mayor) o un cono más
   ancho cambien el reparto; λ̃ y N no.

**Hipótesis para la segunda tanda (escritas antes de correrla).** En la primera tanda, N = 1000
fue la única configuración con las cuatro semillas repartidas (fuente minoritaria 10–40 %).
6. Con N menor (50, 100) el rastro tarda más en formarse o no se forma: menos entregas por
   hormiga, más abandonos y deriva lejos de 1. Con N mayor (2000) el reparto mejora.
7. Cada hormiga que entrega da media vuelta y vuelve por el mismo rastro, así que solo cambia
   de fuente si se pierde o sale como exploradora. Si al entregar sale en una dirección al azar
   (`--salida-con-comida azar`, regla que no está en la consigna), espero más reparto entre
   fuentes con q₂ = 1 y menos caudal.

### Resultados del sondeo (2026-12-10)

Todo con A, P_e = 0,02, 2400 s, 4 semillas por configuración, ventana [1200, 2400] s
(`analisis/sondeo_ruido.py`; tablas por semilla en `datos/sondeo_2026-12-10/tabla_*.csv`).
Con 4 semillas esto es un sondeo: sirve para ver qué cambia de régimen, no para dar valores.
"Menor" es la fracción de las entregas que aporta la fuente minoritaria de cada corrida;
"deriva" es Q de la segunda mitad de la ventana sobre Q de la primera.

**Ruido al seguir el rastro (η), N = 300, q₂ = 1.**

| η (rad) | Q | Entregas | Deriva | Menor, por semilla |
|---|---|---|---|---|
| 0 | 2,1 ± 1,3 | 2464 | 1,51 | 0,12 0,05 0,10 0,17 |
| 0,05 | 5,4 ± 0,4 | 6466 | 1,01 | 0,33 0,09 0,01 0,42 |
| 0,1 | 5,1 ± 2,7 | 6155 | 0,99 | 0,00 0,40 0,01 0,03 |
| 0,2 | 3,3 ± 2,1 | 3921 | 1,20 | 0,01 0,03 0,41 0,01 |
| 0,25 a 0,8 | 0,1 a 0,3 | 150 a 330 | ≈ 1 | 0,42 a 0,50 |

- Hipótesis 1 (η = 0 queda en una fuente): se cumple con q₂ = 1 (minoritaria ≤ 17 %); con
  q₂ = 4 dos de cuatro semillas tienen 31–33 %.
- Hipótesis 2 (η intermedio reparte): **no se cumple.** Un ruido chico (0,05–0,1) sube el caudal
  y lo vuelve estacionario, pero el reparto sigue dependiendo de la semilla.
- Hipótesis 3 (η grande rompe el rastro): se cumple, y antes de lo esperado: entre 0,2 y 0,25 rad
  el caudal cae 10 veces. El semiángulo del cono es 0,39 rad. El reparto parejo de ahí en adelante
  es el de la búsqueda al azar, no el de dos rastros.
- Hipótesis 4: no se ve diferencia entre q₂ = 1 y 4.

**Otros parámetros con η = 0, N = 300.** λ = 0,1 y 0,2, apertura de 90° y 150° y α = 1 no dan
un régimen distinto (deriva de 1,5 a 5,5 o reparto dependiente de la semilla). λ̃ = 1 cm⁻¹ rompe el
rastro (Q = 0,2). **λ̃ = 0** da Q = 6,0 ± 0,8 con q₂ = 1, deriva 1,04 y 326 abandonos (contra
1548). Hipótesis 5: no se cumple; lo que cambió el régimen fueron N y λ̃, no λ ni el cono.

**Cantidad de hormigas (η = 0, q₂ = 1).**

| N | Q | Q/N | Entregas | Deriva |
|---|---|---|---|---|
| 30 | 0,03 | 0,001 | 32 | 0,93 |
| 100 | 0,5 ± 0,7 | 0,005 | 546 | 2,82 |
| 300 | 2,1 ± 1,3 | 0,007 | 2464 | 1,51 |
| 600 | 9,3 ± 2,3 | 0,016 | 11379 | 0,95 |
| 1000 | 18,3 ± 2,8 | 0,018 | 21986 | 1,07 |
| 2000 | 34,1 ± 12,3 | 0,017 | 41344 | 1,03 |

- Hipótesis 6: se cumple. Con N = 30 no se forma rastro; con 100 y 300 el caudal todavía crece
  al final de la corrida; desde 600 es estacionario y el caudal por hormiga se satura en ≈ 0,017 s⁻¹
  (el máximo con viajes directos es v/(2d) = 0,028). **N = 300, el valor del barrido, está en la
  zona donde el rastro no termina de formarse**: eso explica las barras de error grandes y que
  C(t) siga curvándose.
- Aun con N grande el reparto entre fuentes no es estacionario a tiempos largos: mirando las
  entregas cada 300 s, con N = 1000 y 2000 hay semillas donde una fuente se queda de a poco con
  todo (por ejemplo N = 2000, semilla 3: F₂ pasa de 1031 a 17 entregas por tramo).

**Salida en dirección al azar después de entregar** (`--salida-con-comida azar`, regla agregada).

| Configuración | Q | Deriva | Menor, por semilla | Abandonos |
|---|---|---|---|---|
| N = 300, q₂ = 1 | 1,1 ± 0,4 | 0,99 | 0,45 0,45 0,30 0,18 | 1740 |
| N = 1000, q₂ = 1 | 8,3 ± 2,6 | 1,05 | 0,47 0,44 0,45 0,28 | 3441 |
| N = 1000, q₂ = 4 | 17,8 ± 3,3 | 1,22 | 0,22 0,28 0,30 0,07 | 4341 |

- Hipótesis 7: se cumple. Es la única variante en la que las cuatro semillas mantienen las dos
  fuentes, y con q₂ = 4 la fuente rica se lleva el 78 % de las entregas. El costo: la mitad del
  caudal y el triple de abandonos. En el fotograma (`datos/sondeo_2026-12-10/foto_n1000_q4_salida_azar.png`)
  los rastros son lazos largos y hay varios por fuente; con media vuelta
  (`foto_n1000_q4_media_vuelta.png`) hay un rastro limpio a cada fuente.

**No comprobado:** nada de esto con más de 4 semillas ni más de 2400 s; la disposición B; cómo
cambia la curva Q(P_e) con N = 1000; N entre 300 y 600.

## 2026-12-10 (sigue) — Barrido en el régimen nuevo: N = 1000 y salida al azar

**Decisión del usuario:** la dirección al azar se sortea solo al salir del hormiguero a buscar
comida (después de entregar, igual que al arrancar y al volver sin comida). En la fuente sigue la
media vuelta. Se pasa el estudio a N = 1000, donde el rastro se forma (sondeo de arriba).

**Barrido:** A y B, q₂ ∈ {1, 2, 4, 8, 16, 32, 64}, P_e ∈ {0; 0,005; 0,01; 0,02; 0,05; 0,1; 0,2;
0,3}, control con una fuente, 10 semillas, 2400 s, ventana [1200, 2400] s. 1200 corridas en
`out/barrido_n1000`, tabla en `out/analisis/barrido_n1000.csv`. Los demás parámetros, como en
`docs/DECISIONES.md`.

**Hipótesis (escritas antes de correr).**
1. Las dos fuentes mantienen caudal en casi todas las corridas: la minoritaria aporta más del
   5 % de las entregas en más del 80 % de las corridas con q₂ ≤ 4.
2. La fracción de entregas de F₂ crece con q₂ (≈ 0,5 con q₂ = 1, > 0,9 con q₂ = 64) y depende
   poco de P_e.
3. Q baja con P_e para todo q₂, sin máximo interior: como toda hormiga sale en una dirección al
   azar, la explotadora ya explora hasta cruzarse con un rastro. Si aparece un máximo interior,
   espero que sea con q₂ ≥ 16.
4. La barra de error relativa de Q es menor que con N = 300 (allá, 17–89 % de la media): espero
   menos del 30 % en la mayoría de los puntos.
5. Entre A y B no espero diferencia en P_e*; sí puede haberla en la fracción de F₂, porque en A
   los rastros salen cerca uno del otro.

## 2026-12-10 (sigue) — Resultados del barrido con N = 1000 y salida al azar

Terminaron las 1200 corridas (10 semillas por punto, 2400 s, ventana [1200, 2400] s). Tabla por
corrida en `datos/defensa_n1000/barrido_n1000.csv`, medias por punto en
`datos/defensa_n1000/resumen.txt`, curvas agrupadas en `datos/defensa_n1000/agrupado.txt`
(`analisis/agrupado_n1000.py`) y figuras en `datos/defensa_n1000/figuras/`
(`analisis/defensa_n1000.py tabla | figuras | numeros`).

**Contraste con las hipótesis de la entrada anterior.**

1. **Cumplida.** Con q₂ ≤ 4 la fuente minoritaria aporta más del 5 % de las entregas en las 480
   corridas (100 %; esperaba más del 80 %). La minoritaria nunca baja del 8 % en promedio ni
   siquiera con q₂ = 64.
2. **Cumplida a medias.** La fracción de F₂ crece con q₂ y no depende de P_e, pero satura antes
   de lo que esperaba: juntando todos los P_e (80 corridas por punto), en A va de 0,505 ± 0,016
   (q₂ = 1) a 0,882 ± 0,009 (q₂ = 64) y en B de 0,477 ± 0,015 a 0,819 ± 0,011. No llega a 0,9 y
   queda siempre por debajo del reparto proporcional q₂/(1 + q₂) (0,985 con q₂ = 64).
3. **Cumplida.** No hay máximo interior distinguible. Con 10 semillas, el P_e del máximo salta
   entre 0,005 y 0,1 según q₂ y su rango indistinguible llega casi siempre al borde 0,005
   (`resumen.txt`, bloque de óptimos). Agrupando todos los q₂ (Q relativo a la media de cada
   grupo, 140 corridas por P_e): 1,14 ± 0,02 (P_e = 0); 1,13 ± 0,03 (0,005); 1,09 ± 0,02 (0,01);
   1,10 ± 0,02 (0,02); 1,08 ± 0,02 (0,05); 0,97 ± 0,02 (0,1); 0,80 ± 0,02 (0,2); 0,69 ± 0,01
   (0,3). Es una meseta hasta P_e ≈ 0,05 y una caída después: con P_e = 0,3 se pierde un 39 %
   del caudal respecto de P_e = 0. La diferencia entre 0 y 0,05 es de 0,06 ± 0,03, menos de dos
   errores estándar: no alcanza para decir que la meseta baja. Tampoco apareció un máximo con
   q₂ ≥ 16.
4. **Cumplida.** El desvío relativo de Q entre semillas tiene mediana 23 % (mínimo 8 %, máximo
   37 %) y es menor que 30 % en el 92 % de los 112 puntos. Con N = 300 era 17–89 %.
5. **Cumplida.** La curva agrupada de A y la de B coinciden dentro del error en todos los P_e
   (`agrupado.txt`). La fracción de F₂ sí difiere: A queda por encima de B para todo q₂ ≥ 2, y la
   diferencia crece con q₂ (0,04 con q₂ = 2 a 4; 0,06–0,07 con q₂ ≥ 16; error estándar de cada
   una ≈ 0,015).

**Otros números.**

- Dos fuentes iguales rinden más que una, pero no el doble: Q = 7,32 ± 0,17 (q₂ = 1, 160
  corridas) contra 4,49 ± 0,14 (una fuente, 80 corridas), un factor 1,6.
- ⟨T_v⟩ no muestra dependencia con P_e: las medias por punto van de 39 s a 69 s con desvíos de
  5 a 22 s, y el P_e del mínimo no se repite entre q₂ vecinos. Todas están muy por encima de
  d/v = 17,6 s. Como observable para definir un óptimo, con estos datos no sirve.
- Los abandonos por autonomía suben con P_e (3511 por corrida con P_e = 0, 5041 con P_e = 0,3)
  y las entregas bajan (8827 a 5349), en `agrupado.txt`.
- Estacionariedad: la deriva (Q de la segunda mitad de la ventana sobre el de la primera) tiene
  mediana 1,07 y percentiles 10–90 de 0,84 a 1,41. El caudal todavía sube un poco dentro de la
  ventana; no es un estacionario estricto.

**Lectura.** En este régimen explorar no aporta: las dos fuentes se encuentran en segundos y la
salida al azar del hormiguero ya reparte a las explotadoras. Hasta P_e ≈ 0,05 el costo no se
distingue del ruido; a partir de 0,1 cada exploradora es una hormiga que pierde el rastro y
vuelve sin comida. La respuesta a la pregunta del pizarrón, para estas posiciones y calidades,
es que P_e óptima es cualquier valor entre 0 y 0,05, y que no depende de q₂ ni de la
disposición.

**No comprobado:** si la meseta baja de verdad entre 0 y 0,05 (harían falta más semillas); si
aparece un máximo interior cuando una fuente es difícil de encontrar (lejana, o que aparece
después); corridas de más de 2400 s; la sensibilidad a la autonomía.

## 2026-12-10 (sigue) — Sondeo: ¿la forma de Q(P_e) depende de la regla de salida o de los parámetros?

**Preguntas del usuario.** (1) ¿La conclusión sobre P_e cambia si se varían I₀, λ, λ̃, α, τ? Hasta
acá no se midió: los sondeos de parámetros se hicieron todos con P_e = 0,02. (2) ¿Y si se saca la
salida al azar y la hormiga sale siguiendo K con ruido? La variante más cercana que el motor ya
tiene es media vuelta al entregar más ruido η en la explotadora.

**Sondeo** (`analisis/sondeo_ruido.py pe`): A, N = 1000, q₂ = 4, P_e ∈ {0; 0,02; 0,1; 0,3},
4 semillas, 2400 s. Siete variantes: media vuelta con η = 0 y con η = 0,05; salida al azar con
los parámetros del barrido; y salida al azar con λ = 0,02, λ = 0,1, α = 0,6 y λ̃ = 0. Son 112
corridas. I₀ no se varía porque no cambia la dinámica (`docs/DECISIONES.md` §6).

**Hipótesis (escritas antes de correr).**
1. Con media vuelta (con y sin η) el caudal es mayor que con salida al azar (del orden del
   doble) y tampoco hay máximo interior: Q(0,3) < Q(0).
2. Con media vuelta, la fuente minoritaria queda por debajo del 5 % en alguna semilla con
   P_e = 0, y explorar mejora el reparto: la fracción minoritaria sube con P_e. Si en algún caso
   explorar sirve para algo, espero que sea acá.
3. Con salida al azar, ninguna de las cuatro variantes de parámetros cambia la forma: Q(0,02)
   indistinguible de Q(0) y Q(0,3)/Q(0) entre 0,5 y 0,8.
4. Con 4 semillas el error estándar de cada punto es de un 12–15 %: solo se pueden ver efectos
   grandes.

## 2026-12-10 (sigue) — Regla de salida hacia K y prueba sin autonomía

**Pedido del usuario.** (1) Que al salir del hormiguero la hormiga mire las feromonas en todas
las direcciones y salga hacia K con ruido, en lugar de al azar. (2) Probar sin autonomía: las
perdidas siguen caminando al azar.

**Regla nueva en el motor** (`--salida-hormiguero k`, apagada por defecto). En toda salida la
hormiga parte del centro del hormiguero. La explotadora suma las marcas φ a menos de 2·r_v =
16 cm del centro, sin cono, con los mismos pesos de K (intensidad y e^(−λ̃ d)), y sale hacia el
ángulo de K más un ruido U[−α, α]. La exploradora, o la explotadora sin marcas a la vista, sale
al azar. No agrega parámetros: usa r_v, λ̃ y α. El radio 2·r_v sale de que las marcas φ terminan
donde la hormiga llega (a r_v del centro), así que con r_v solo no vería casi ninguna. Como K es
una suma vectorial, con dos rastros a 90° y calidades parecidas K apunta entre los dos.

**Caso mirado antes de barrer** (N = 1000, P_e = 0,02, 1200 s, 1 semilla, entregas en
[600, 1200] s; corridas sueltas, no guardadas): A q₂ = 1: 14540 de F₁ y 16 de F₂; A q₂ = 4: 149
y 3039; B q₂ = 1: 6268 y 40; B q₂ = 4: 22 y 4354. La colonia se va entera a una sola fuente, con
muchas más entregas que con salida al azar.

**Sondeo** (`analisis/sondeo_ruido.py k` y `sinaut`, 4 semillas, 2400 s, P_e ∈ {0; 0,02; 0,1;
0,3}): regla k en A y en B con q₂ = 4; sin autonomía (`--autonomia 1e9`) con salida al azar y
con regla k, A, q₂ = 4. Son 64 corridas. (Se achicó antes de lanzarlo, de 6 a 4 semillas y sin
q₂ = 2, para hacer lugar a la tanda de emisión de la entrada siguiente.)

**Hipótesis (escritas antes de correr, después de mirar el caso de arriba).**
1. Con la regla k una fuente se lleva más del 95 % de las entregas en la mayoría de las corridas,
   y Q es varias veces el de salida al azar.
2. Con q₂ > 1 y P_e = 0 espero que en alguna semilla la colonia quede en F₁, la pobre; y que con
   P_e > 0 eso pase menos (la fracción de F₂ sube con P_e). Si pasa, Q debería tener un máximo
   interior, en 0,02 o 0,1. No estoy seguro de que la colonia quede atrapada en la pobre: K ya
   pesa por calidad y puede alcanzar sin exploradoras.
3. Sin autonomía y con salida al azar, Q cae más fuerte con P_e que con autonomía, y con
   P_e ≥ 0,1 la deriva es menor que 1: las exploradoras perdidas se acumulan.
4. Sin autonomía y con regla k, las perdidas son pocas con P_e bajo, así que el efecto es chico
   ahí y grande con P_e = 0,3.

## 2026-12-10 (sigue) — Resultado del sondeo de Q(P_e) con otras reglas y parámetros

Tabla en `datos/sondeo_2026-12-10/tabla_pe.csv` (A, N = 1000, q₂ = 4, 4 semillas, 2400 s). Q medio
± desvío entre semillas:

| Variante | P_e = 0 | 0,02 | 0,1 | 0,3 |
|---|---|---|---|---|
| Media vuelta, η = 0 | 56 ± 17 | 34 ± 13 | 37 ± 5 | 18,5 ± 2,2 |
| Media vuelta, η = 0,05 | 73 ± 13 | 59 ± 15 | 35 ± 7 | 20,5 ± 1,4 |
| Salida al azar (barrido) | 25,6 ± 6,1 | 17,8 ± 3,3 | 14,1 ± 2,8 | 11,3 ± 3,8 |
| Azar, λ = 0,02 | 8,8 ± 2,9 | 7,6 ± 1,5 | 10,3 ± 3,3 | 6,7 ± 1,8 |
| Azar, λ = 0,1 | 26,3 ± 3,6 | 28,3 ± 7,3 | 24,8 ± 2,5 | 16,4 ± 3,1 |
| Azar, α = 0,6 | 21,0 ± 1,3 | 21,6 ± 6,5 | 19,7 ± 6,4 | 15,5 ± 2,5 |
| Azar, λ̃ = 0 | 31,9 ± 9,4 | 23,8 ± 5,0 | 27,6 ± 3,1 | 21,5 ± 2,3 |

1. **Cumplida.** Con media vuelta el caudal es 2 a 3 veces el de salida al azar con P_e = 0, y
   cae con P_e (a un tercio con 0,3). Sin máximo interior.
2. **Cumplida a medias.** Con media vuelta y P_e = 0 la minoritaria queda en 2 % o menos en 2 de
   4 semillas (con y sin η); con P_e ≥ 0,02 solo en 1 de 12 (η = 0) y 0 de 12 (η = 0,05).
   Explorar mejora el reparto, pero no el caudal.
3. **Cumplida.** Ninguna variante de parámetros muestra un máximo que salga del error. Q(0,3)/Q(0)
   va de 0,62 a 0,76. Con λ = 0,02 el máximo aparente en 0,1 (10,3 ± 3,3 contra 8,8 ± 2,9) está
   dentro de un desvío.
4. Con 4 semillas, cada media tiene un error estándar de la mitad del desvío de la tabla.

## 2026-12-10 (sigue) — Emisión de feromona del hormiguero y de las fuentes

**Corrección del usuario.** El hormiguero y las fuentes deben emitir feromona, al menos dos
órdenes de magnitud más intensa que las marcas de las hormigas (q_i·10² o q_i·10³), para que las
hormigas, y en particular las exploradoras, los encuentren siguiendo K. Sugiere además un cono
más largo que 8 cm. El motor no lo tenía: solo las hormigas dejaban marcas.

**Regla en el motor** (`--emision M`, apagada por defecto; con las opciones apagadas el motor
repite exacta la corrida `A_q1_pe0.05_s3` del barrido). El hormiguero es una marca R fija de
intensidad I₀·M y la fuente i una marca φ fija de intensidad I₀·q_i·M, que no decaen. Entran en
K como cualquier marca, con el factor e^(−λ̃ d) y dentro de la apertura del cono. Decisiones
tomadas al programarla, a revisar:
- **Alcance.** Con el cono de 8 cm la emisión no serviría, porque a 8 cm la hormiga ya llegó. La
  emisión se ve hasta donde q·M·e^(−λ̃ d) = 1, es decir d = ln(q·M)/λ̃: 23 cm con M = 100 y q = 1,
  30 cm con q = 4, 35 cm con M = 1000. El cono para las marcas de las hormigas sigue en 8 cm.
  Se puede fijar a mano con `--radio-emision`.
- **Exploradora.** Sigue ignorando las marcas de las hormigas, pero si tiene la emisión de una
  fuente en el cono va hacia ella.
- **Vuelta.** Toda hormiga con comida suma la emisión del hormiguero a las marcas R.
- Agrega un parámetro, M.

**Casos mirados antes de barrer** (A, q₂ = 4, N = 1000, P_e = 0,02, 1200 s, 1 semilla, entregas
en [600, 1200] s; corridas sueltas, no guardadas). Salida al azar: 3495 entregas y 1979
abandonos sin emisión; 5014 y 751 con M = 100; 7144 y 679 con M = 1000. Con M = 100 y sin
autonomía: 1532 entregas. Con M = 100 y media vuelta: 14280. Con M = 100 y regla k: 15730, casi
todas de F₂.

**Sondeo** (`analisis/sondeo_ruido.py emision`, A, N = 1000, q₂ = 4, P_e ∈ {0; 0,02; 0,1; 0,3},
4 semillas, 2400 s, 112 corridas): salida al azar con M = 100, con M = 1000 y con M = 100 y
alcance de 60 cm; media vuelta con M = 100; regla k con M = 100; y sin autonomía con M = 100,
con salida al azar y con media vuelta.

**Hipótesis (escritas antes de correr, después de mirar los casos de arriba).**
1. La emisión sube el caudal y baja los abandonos con las tres reglas de salida, y más con
   M = 1000 o con alcance de 60 cm que con M = 100.
2. Con salida al azar sigue sin haber máximo interior, pero explorar cuesta menos: Q(0,3)/Q(0)
   mayor que 0,7 (sin emisión, 0,44 en este mismo caso).
3. Con media vuelta o regla k la colonia tiende a una sola fuente. Si con P_e = 0 queda a veces
   en la pobre, puede aparecer un máximo interior; no estoy seguro.
4. Sin autonomía, aun con emisión, el caudal es menor que con autonomía y la deriva es menor que
   1: las perdidas se acumulan más rápido de lo que la emisión las recupera.

## 2026-12-10 (sigue) — Resultados: emisión, salida hacia K y sin autonomía

Tablas en `datos/sondeo_2026-12-10/tabla_emision.csv`, `tabla_k.csv` y `tabla_sinaut.csv` (A salvo
donde dice B, N = 1000, q₂ = 4, 4 semillas, 2400 s, ventana [1200, 2400] s). Q medio ± desvío
entre semillas; la fila sin emisión de salida al azar y la de media vuelta son de `tabla_pe.csv`.

| Variante | P_e = 0 | 0,02 | 0,1 | 0,3 | Q(0,3)/Q(0) |
|---|---|---|---|---|---|
| Azar, sin emisión | 25,6 ± 6,1 | 17,8 ± 3,3 | 14,1 ± 2,8 | 11,3 ± 3,8 | 0,44 |
| Azar, M = 100 | 30,3 ± 3,1 | 29,2 ± 8,7 | 26,9 ± 6,0 | 20,3 ± 2,6 | 0,67 |
| Azar, M = 1000 | 40,4 ± 6,2 | 40,6 ± 7,0 | 33,1 ± 4,8 | 22,1 ± 3,3 | 0,55 |
| Azar, M = 100, alcance 60 cm | 37,7 ± 4,2 | 37,7 ± 6,1 | 36,3 ± 3,7 | 27,3 ± 2,0 | 0,72 |
| Media vuelta, sin emisión | 56 ± 17 | 34 ± 13 | 37 ± 5 | 18,5 ± 2,2 | 0,33 |
| Media vuelta, M = 100 | 68 ± 12 | 75 ± 14 | 42,8 ± 2,6 | 24,1 ± 2,6 | 0,35 |
| Regla k, sin emisión (A) | 84 ± 29 | 61 ± 44 | 46 ± 33 | 14 ± 12 | 0,17 |
| Regla k, sin emisión (B) | 70 ± 32 | 39 ± 29 | 38 ± 20 | 29 ± 17 | 0,41 |
| Regla k, M = 100 | 112 ± 12 | 100 ± 8 | 72,9 ± 4,7 | 29 ± 12 | 0,26 |
| Azar, sin autonomía | 0,2 ± 0,1 | 0,3 ± 0,5 | 2,5 ± 3,7 | 0,1 ± 0,1 | — |
| Regla k, sin autonomía | 10 ± 20 | 9 ± 16 | 2,6 ± 4,8 | 2,3 ± 2,0 | — |
| Azar, M = 100, sin autonomía | 5,3 ± 6,2 | 1,6 ± 2,0 | 1,6 ± 1,7 | 0,4 ± 0,4 | — |
| Media vuelta, M = 100, sin autonomía | 50 ± 23 | 39 ± 22 | 10,6 ± 8,9 | 3,9 ± 3,5 | — |

**Emisión (hipótesis de la entrada anterior).**
1. **Cumplida.** La emisión sube el caudal con las tres reglas de salida (con P_e = 0: azar de
   25,6 a 30,3; media vuelta de 56 a 68; regla k de 84 a 112) y más con M = 1000 (40,4) o con
   alcance de 60 cm (37,7). Los abandonos bajan a la mitad o menos.
2. **Cumplida a medias.** Sigue sin haber máximo interior con salida al azar. Explorar cuesta
   menos, pero Q(0,3)/Q(0) supera 0,7 solo con alcance de 60 cm (0,72); con M = 100 da 0,67 y con
   M = 1000, 0,55. Con alcance de 60 cm la meseta llega hasta P_e = 0,1.
3. **No apareció el máximo.** Con regla k y emisión la colonia va entera a F₂, la rica, en las 16
   corridas (la minoritaria aporta 6 % o menos) y nunca queda en la pobre; Q cae con P_e. Con
   media vuelta y emisión el valor más alto está en P_e = 0,02 (75 ± 14 contra 68 ± 12), dentro
   del error con 4 semillas.
4. **Cumplida.** Sin autonomía el caudal se derrumba aun con emisión, y más cuanto mayor es P_e.

**Regla k y sin autonomía, sin emisión (hipótesis de dos entradas atrás).**
1. **Cumplida.** Con regla k la minoritaria aporta 1 % o menos en 26 de 32 corridas, y con P_e = 0
   el caudal es unas 3 veces el de salida al azar. El desvío entre semillas es grande (35–70 %).
2. **A medias.** En B con P_e = 0, 1 de 4 semillas quedó en F₁, la pobre (fracción media de F₂
   0,75); en A, ninguna. El caudal igual cae con P_e: no hay máximo interior.
3. **Cumplida, y más fuerte de lo esperado.** Sin autonomía y con salida al azar el caudal es
   ≈ 0,2 incluso con P_e = 0 (83 entregas en 1200 s contra 9626 con autonomía): no son solo las
   exploradoras, también las explotadoras que pierden el rastro quedan caminando al azar.
4. **No cumplida.** Con regla k y sin autonomía el caudal también se derrumba con P_e bajo
   (10 ± 20).

**Lectura.**
- En ninguna de las 13 variantes de las dos tandas aparece un máximo interior de Q(P_e) que salga
  del error. El resultado "explorar no conviene cuando las dos fuentes están desde el inicio" no
  depende de la regla de salida, de la emisión, ni de λ, λ̃ o α.
- La emisión hace lo que se buscaba (más caudal, menos perdidas, explorar más barato), pero no
  crea un beneficio de explorar: con 1000 hormigas las dos fuentes se encuentran en segundos.
- La autonomía es necesaria en este modelo: sin ella no hay rastro estable.
- Regla k con emisión es la variante de mayor caudal (112 con P_e = 0) y la única donde la
  calidad decide a qué fuente va la colonia. Es lo opuesto a mantener caudal en las dos fuentes.

**No comprobado:** todo esto con q₂ = 4 y 4 semillas; B solo con regla k sin emisión; N = 300
con emisión; τ; emisión con alcance mayor que 60 cm.

## 2026-12-10 (sigue) — Cono de olfato sin el corte a 8 cm

**Pedido del grupo.** Que la hormiga huela más lejos que 8 cm: sacar el límite del cono y dejar que
la distancia la limite solo el decaimiento e^(−λ̃·d), y que las fuentes que caen en el cono pesen
en la decisión. Buscar una optimización para que las corridas sigan siendo viables.

**Qué se programó** (`--alcance-olfato R|corte`, apagado por defecto).
- Se separa el alcance del olfato (hasta dónde cuentan las marcas del cono) del radio de visión
  (8 cm), que sigue siendo la distancia de llegada a la fuente y al hormiguero. La apertura del
  cono no cambia (45°).
- Con `corte` no hay un límite propio: una marca cuenta mientras e^(−λ̃·d) supere el mismo corte
  de 1/1000 que ya se usa para borrar marcas viejas, es decir hasta ln(1000)/λ̃ = 34,5 cm. No
  agrega un parámetro. Con un número, el alcance es ese (se prueba también 23 cm, donde
  e^(−λ̃·d) = 0,01).
- La emisión de una fuente o del hormiguero se ve con el mismo criterio: hasta el alcance del
  olfato más ln(q·M)/λ̃ (con M = 100: 57,6 cm para q = 1 y 64,5 cm para q = 4).
- Optimización, sin cambiar el modelo: `Feromonas.sumar` descarta celdas enteras que quedan fuera
  del cono antes de recorrer sus marcas.

**Verificación.** Con la opción apagada, `eventos.txt` y `estados.txt` de A, q₂ = 1, P_e = 0,05,
semilla 3 son idénticos byte a byte a los de `out/barrido_n1000/A_q1_pe0.05_s3/`. El descarte de
celdas bajó el tiempo de esa corrida de 61 s a 30 s (la primera medida es del barrido, con las 10
CPU ocupadas, así que la ganancia real es menor).

**Costo medido** (A, N = 1000, q₂ = 4, P_e = 0,02, salida al azar, M = 100, 600 s simulados, una
semilla, tres corridas a la vez): 10,0 s con 8 cm, 26,7 s con 23 cm, 53,8 s con 34,5 cm. Unas 5
veces más: no hace falta bajar N.

**Caso mirado antes de barrer** (esas mismas tres corridas, sin animación): entregas en 600 s
3768, 3015 y 5494; de F₁ 1332, 557 y 2367. Es una semilla y está en el transitorio: no dice nada
todavía.

**Sondeo** (tanda `olfato` de `analisis/sondeo_ruido.py`): A, N = 1000, q₂ = 4, P_e ∈ {0; 0,02;
0,1; 0,3}, 4 semillas, 2400 s. Variantes: salida al azar sin emisión con olfato 34,5 cm; salida al
azar con M = 100 y olfato 23 cm; ídem con 34,5 cm; media vuelta con M = 100 y olfato 34,5 cm. Se
comparan contra las mismas variantes con 8 cm (`tabla_pe.csv` y `tabla_emision.csv`). La regla k
queda afuera por tiempo (con 8 cm ya tardaba 16 min por corrida).

**Hipótesis (escritas antes de correr).**
1. Con salida al azar, el olfato largo sube el caudal y baja los abandonos respecto de 8 cm, con y
   sin emisión: una hormiga engancha un rastro desde más lejos.
2. La fracción de F₂ sube: las marcas de F₂ pesan 4 veces más y ahora se huelen desde más lejos,
   así que más hormigas se pasan al rastro rico cerca del hormiguero.
3. Explorar sigue sin convenir: Q(P_e) no tiene un máximo interior que salga del error. Si aparece
   alguno, lo espero en media vuelta con emisión, donde con 8 cm el valor más alto fue P_e = 0,02.
4. Riesgo: con el cono largo K promedia marcas lejanas de otros rastros o de hormigas perdidas y
   el seguimiento puede empeorar (más abandonos). Si pasa, se verá más con 34,5 cm que con 23 cm.

## 2026-12-10 (sigue) — Suma agregada por celda para el olfato largo

El sondeo anterior se detuvo a los 11 minutos con 10 de 64 corridas terminadas (7 a 10 min cada
una; el total iba a ser de alrededor de una hora y media). Se agregó una optimización.

**Qué es.** Con olfato largo, las celdas del cell index method (2 cm) cuyas marcas están todas a
más del radio de visión (8 cm) se suman como una sola marca de peso Σw ubicada en el centro de
pesos de la celda. Las celdas cercanas se siguen sumando marca por marca. Es una aproximación
(`--olfato-lejano agregado`, por defecto cuando el olfato supera el radio de visión; `exacto` la
apaga). Sin olfato largo no se usa: la corrida de control sigue idéntica byte a byte a la de
`out/barrido_n1000/A_q1_pe0.05_s3/`.

**Validación** (A, N = 1000, q₂ = 4, P_e = 0,02, media vuelta, M = 100, olfato 34,5 cm, 600 s, una
semilla; en la misma corrida se calculó K de las dos formas en cada paso): sobre 5.231.864 sumas,
la dirección de K difiere en promedio 0,0005 rad y a lo sumo 0,39 rad; en 73 una ve marcas y la
otra no. Tiempo de esa corrida: 332 s exacta y 135 s agregada, con la máquina ocupada.

**Qué queda.** Las 10 corridas exactas terminadas se guardaron como
`out/sondeo_ruido/exacto_olf_*` para comparar; el sondeo se relanza entero con la suma agregada.
Las hipótesis de la entrada anterior no cambian.

## 2026-12-11 — Hipótesis del grupo, mecanismo y régimen con trampa

**Qué dijo el grupo (2026-12-10, noche).** La hipótesis es que Q(P_e) tiene un máximo interior
(el valor exacto no importa; la intuición era 10–20 %). El beneficio de explorar que se espera es
**escapar de la fuente pobre**: la colonia queda en F₁ y las exploradoras permiten pasar a F₂. Si
el máximo no aparece, la conclusión no descarta la hipótesis: dice que con este modelo de
detección (cono, alcance fijo, relación desconocida entre la emisión de la fuente y la de las
hormigas) y estos parámetros no se observa.

**Lectura de las tablas que ya hay** (`datos/sondeo_2026-12-10/tabla_pe.csv`, `tabla_k.csv`,
`tabla_emision.csv`; N = 1000, q₂ = 4, 4 semillas por punto). Ese beneficio solo puede existir si
la colonia se concentra en una fuente y a veces es la pobre:
- Con salida al azar la colonia se reparte entre las dos fuentes: no hay trampa de la que escapar.
- Con regla k sin emisión y P_e = 0, quedó en F₁ 1 corrida de 8 (B, semilla 1); con emisión,
  0 de 4. Con las fuentes a la misma distancia y desde t = 0, las marcas de F₂ pesan q₂ veces más
  y la rica gana casi siempre la carrera inicial: no queda nada que la exploración pueda corregir.
- Con regla k y P_e = 0,3 pasa lo contrario de lo esperado: 4 de 8 corridas sin emisión terminan
  en F₁. No comprobado por qué (estimo: las exploradoras ensucian el campo de marcas R y φ).

**Régimen que se prueba.** La fuente pobre más cerca que la rica (punto g de la consigna, opcional):
disposición B, F₁ a 75 cm y F₂ a 150 cm, regla k, sin emisión, N = 1000. Cambio en el motor:
`--distancia1` (distancia de F₁; por defecto igual a `--distancia`). No cambia el modelo y con la
opción sin usar las corridas tienen que salir idénticas.

**Hipótesis (escritas antes de correr).**
1. Con P_e = 0 la colonia queda en F₁ (la cercana y pobre) en la mayoría de las semillas con
   q₂ = 4, y menos veces con q₂ = 16 y 64.
2. Pasar a F₂ multiplica el caudal por q₂·(d₁/d₂) = q₂/2 como mucho. Con q₂ = 4 la ganancia (×2)
   no compensa el costo de explorar medido antes (Q cae 35 % con P_e = 0,1 en regla k): no espero
   máximo interior. Con q₂ = 16 o 64, si hay trampa, sí lo espero.
3. Si aparece el máximo, la P_e* baja al subir q₂: hace falta menos exploradoras para que las
   marcas de F₂ (peso q₂) le ganen a las de F₁ en la salida del hormiguero.
4. Riesgo: que con q₂ ≥ 16 la rica gane igual desde el arranque y no haya trampa, y con q₂ = 4
   haya trampa pero no convenga escapar. En ese caso no hay máximo en ningún q₂.

## 2026-12-11 — Resultados del sondeo con olfato largo

64 corridas (A, N = 1000, q₂ = 4, 4 semillas, 2400 s, ventana [1200, 2400] s), con la suma agregada.
Tabla: `datos/sondeo_2026-12-10/tabla_olfato.csv`. Las filas de 8 cm son de `tabla_pe.csv` y
`tabla_emision.csv`. Caudal Q, media ± desvío entre semillas:

| Variante | Olfato | P_e = 0 | 0,02 | 0,1 | 0,3 |
|---|---|---|---|---|---|
| Azar, sin emisión | 8 cm | 25,6 ± 6,1 | 17,8 ± 3,3 | 14,1 ± 2,8 | 11,3 ± 3,8 |
| Azar, sin emisión | 34,5 cm | 23,0 ± 7,7 | 23,7 ± 10,3 | 15,0 ± 4,5 | 18,0 ± 5,0 |
| Azar, M = 100 | 8 cm | 30,3 ± 3,1 | 29,2 ± 8,7 | 26,9 ± 6,0 | 20,3 ± 2,6 |
| Azar, M = 100 | 23 cm | 28,6 ± 4,7 | 34,0 ± 3,4 | 32,1 ± 2,0 | 25,2 ± 4,4 |
| Azar, M = 100 | 34,5 cm | 25,8 ± 3,9 | 31,0 ± 10,4 | 33,6 ± 14,0 | 26,0 ± 5,4 |
| Media vuelta, M = 100 | 8 cm | 68,0 ± 12,2 | 74,8 ± 13,6 | 42,8 ± 2,6 | 24,1 ± 2,6 |
| Media vuelta, M = 100 | 34,5 cm | 82,9 ± 12,6 | 70,3 ± 18,9 | 46,3 ± 9,7 | 28,8 ± 2,8 |

Abandonos en la ventana, azar con M = 100: 1807, 2754, 2800, 4061 con 8 cm; 1911, 1424, 1884,
2924 con 23 cm; 3081, 2067, 1618, 2749 con 34,5 cm. Fracción de F₂ con olfato largo: entre 0,50 y
0,79 según la variante, sin orden claro.

**Contraste con las hipótesis.**
1. **A medias.** Con salida al azar el caudal sube para P_e > 0 (con M = 100 y 23 cm: 34,0 contra
   29,2 y 32,1 contra 26,9), pero con P_e = 0 no sube (28,6 y 25,8 contra 30,3). Los abandonos
   bajan con P_e > 0 y con P_e = 0 no (con 34,5 cm suben de 1807 a 3081).
2. **No cumplida.** La fracción de F₂ no sube.
3. **En duda, y al revés de lo que esperaba.** En media vuelta el caudal cae con P_e y el indicio
   de máximo que había con 8 cm desapareció. En cambio, en las dos variantes de salida al azar
   con emisión y olfato largo el valor más alto queda en P_e = 0,02–0,1 y no en 0: con 23 cm,
   34,0 ± 3,4 contra 28,6 ± 4,7. Con 4 semillas la diferencia es de unos 2 errores estándar: es
   un indicio, no un resultado.
4. **Cumplida en parte.** Con 34,5 cm el desvío entre semillas es mayor que con 23 cm (10–14
   contra 2–5) y con P_e = 0 hay más abandonos.

**Suma exacta contra agregada** (salida al azar sin emisión, 34,5 cm, mismas semillas; las exactas
son las 10 de `out/sondeo_ruido/exacto_olf_*`, medidas con `medir` de `sondeo_ruido.py`):
P_e = 0, Q = 26,4; 19,6; 20,1; 25,8 (media 23,0) exacta contra 28,0; 14,2; 30,7; 19,1 (media 23,0)
agregada. P_e = 0,02, media 19,9 exacta contra 23,7 agregada. Compatibles dentro del desvío entre
semillas; la corrida no coincide semilla a semilla porque el sistema es caótico.

**Lectura.** Es la primera vez que aparece un indicio de P_e óptimo mayor que cero, y aparece
donde tiene sentido: con olfato largo y emisión la exploradora huele la fuente desde 58–65 cm, así
que explorar es barato, y sin exploradoras la colonia pierde algo. Falta confirmarlo.

**Tiempos.** Salida al azar: 3 a 5 min por corrida. Media vuelta: 5 a 28 min, más cuanto menor P_e.

**Siguiente paso: confirmación** (tanda `olfato_conf`). Salida al azar, M = 100, olfato 23 cm (la
más barata y la de menor desvío), 10 semillas, P_e ∈ {0; 0,02; 0,05; 0,1; 0,3}.
**Hipótesis (antes de correr):** si el máximo es real, con 10 semillas Q(0,02–0,1) supera a Q(0)
en más de 2 errores estándar y Q(0,05) queda entre los más altos. Si es ruido, las medias de
P_e = 0 a 0,1 se acercan a menos de un error estándar. No tengo una apuesta firme: le doy algo
más de chance a que haya una meseta ancha con un máximo débil (10–20 %) que a un máximo nítido.

**No comprobado:** q₂ distinto de 4, disposición B, regla k con olfato largo, N distinto de 1000.

## 2026-12-11 (sigue) — Confirmación con 10 semillas: el indicio de máximo era ruido

Salida al azar, M = 100, olfato 23 cm, A, N = 1000, q₂ = 4, 10 semillas, 2400 s. Tabla:
`datos/sondeo_2026-12-10/tabla_olfato_conf.csv` (las semillas 1 a 4 son las del sondeo anterior).

| P_e | 0 | 0,02 | 0,05 | 0,1 | 0,3 |
|---|---|---|---|---|---|
| Q medio ± error estándar | 33,3 ± 2,3 | 29,7 ± 2,8 | 26,9 ± 1,9 | 32,0 ± 1,9 | 25,5 ± 0,9 |
| Mediana | 34,7 | 31,6 | 26,6 | 33,0 | 25,9 |
| Abandonos | 1617 | 2428 | 2574 | 2046 | 3030 |

**Contraste.** El máximo no se confirmó. Con 10 semillas el valor más alto es P_e = 0 (33,3); las
semillas 5 a 10 de P_e = 0 dieron 22, 40, 37, 40, 39 y 40, contra 22, 32, 29 y 32 de las primeras
cuatro. P_e = 0, 0,02 y 0,1 son indistinguibles (diferencias de 1 error estándar o menos); 0,05
queda 2,2 errores estándar por debajo de 0 y 0,3 queda 3,2 por debajo. Se cumplió la alternativa
"es ruido": hay una meseta de P_e = 0 a 0,1 y una caída en 0,3.

**Lectura.** El olfato largo con emisión abarata explorar (con 8 cm y sin emisión, Q(0,1)/Q(0) era
0,55; acá es 0,96) pero no lo vuelve conveniente. La conclusión sigue en pie: con las dos fuentes
presentes desde el inicio no hay P_e óptimo mayor que cero. El bajón en 0,05 entre dos valores
altos no tiene explicación y puede ser ruido también.

**No comprobado:** lo mismo con 34,5 cm (allí el indicio estaba en P_e = 0,1, con desvío 14) y con
otros q₂.

## 2026-12-11 (sigue) — Análisis extra (costo de explorar) y resultado del régimen con trampa

**Análisis extra.** `analisis/costo_explorar.py` calcula R(P_e) = Q(P_e)/Q(0) para las 18 variantes
de los sondeos (N = 1000, q₂ = 4; 4 semillas, salvo azar con M = 100 y olfato 23 cm, que tiene 10).
Tabla: `datos/sondeo_2026-12-10/costo_explorar.csv`. Figuras: `presentacion/figuras/costo_explorar.png`
y `costo_explorar_barras.png`. Con salida al azar, R(0,1) va de 0,55 ± 0,09 (base) a 0,96 ± 0,09
(M = 100 y olfato 23 cm, 10 semillas). Superan 1 solo dos variantes de 4 semillas, por un error
estándar: M = 100 con olfato 34,5 cm (1,30 ± 0,29) y λ = 0,02 s⁻¹ (1,17 ± 0,27). No confirmadas.

**Régimen con trampa.** Regla k, B, F₁ a 75 cm y F₂ a 150 cm, N = 1000, sin emisión, 2400 s,
ventana [1200, 2400] s. Motor con `--distancia1` (control: sin la opción, `eventos.txt`,
`estados.txt` y `estatico.txt` idénticos byte a byte a los del motor anterior en B, N = 300,
q₂ = 4, P_e = 0,05, semilla 3, 200 s). Script: `analisis/sondeo_trampa.py`. Tabla:
`datos/sondeo_2026-12-11/tabla_trampa.csv`.

El sondeo **quedó incompleto**: se cortó a los 30 minutos por pedido del grupo, con 33 corridas
terminadas de 57, entre 1 y 3 semillas por punto. Una corrida (q₂ = 4, P_e = 0, semilla 3) quedó
dañada porque dos tandas la escribieron a la vez; está apartada y no se cuenta.

| q₂ | P_e = 0 | 0,02 | 0,05 | 0,1 | 0,2 | 0,3 |
|---|---|---|---|---|---|---|
| 4: Q por semilla | 104; 66 | 54; 49; 30 | 94; 76 | 60; 31; 31 | 18; 19; 20 | 12; 33; 13 |
| 4: corridas en F₁ | 1 de 2 | 2 de 3 | 0 de 2 | 2 de 3 | 3 de 3 | 2 de 3 |
| 8: Q por semilla | 66 | 152; 45 | 190; 41 | 89; 151 | 88; 20 | 76; 15 |
| 8: corridas en F₁ | 1 de 1 | 0 de 2 | 1 de 2 | 0 de 2 | 1 de 2 | 1 de 2 |

Con P_e = 0: q₂ = 16, Q = 378; 100; 271 y q₂ = 64, Q = 1392; 1885; 1736, las 6 en F₂.

**Contraste con las hipótesis de la entrada "Hipótesis del grupo…".**
1. **Cumplida, con pocos datos.** Con P_e = 0 la colonia quedó en F₁ en 1 de 2 corridas con
   q₂ = 4 y en 1 de 1 con q₂ = 8; con q₂ = 16 y 64, en 0 de 6. Es el primer régimen con trampa.
2. **Sin decidir.** Con q₂ = 4 no se ve un máximo (medias 85; 44; 85; 41; 19; 20). Con q₂ = 8
   las medias son 66; 99; 115; 120; 54; 45: el valor más alto está en P_e = 0,05–0,1. Con 1 o 2
   semillas por punto y desvíos de 40 a 100 no se puede distinguir de ruido. Es un indicio y
   nada más, igual que el del olfato de 23 cm, que con 10 semillas desapareció.
3. **No se puede evaluar.**
4. **El riesgo se cumplió en parte:** con q₂ ≥ 16 no hay trampa.
- No previsto: con P_e ≥ 0,2 la colonia termina en F₁ en 7 de 10 corridas. Explorar mucho no saca
  a la colonia de la fuente pobre: la deja ahí. No comprobado por qué.

**No comprobado:** todo el régimen con trampa con más semillas; otra distancia de F₁; regla k con
emisión u olfato largo en este régimen; disposición A.

**Documentos.** Conclusión y guía de defensa en `docs/HIPOTESIS_Y_CONCLUSION.md`. Diapositivas
nuevas en `presentacion/presentacion.tex` (hipótesis, análisis extra, por qué el modelo no la
muestra) y conclusiones reescritas. La presentación sigue con los números del barrido de N = 300
en el resto de las diapositivas.

## 2026-12-11 (sigue) — Confirmación del indicio con q₂ = 8 y la fuente pobre más cerca

**Qué se corre.** Regla k, B, F₁ a 75 cm y F₂ a 150 cm, N = 1000, q₂ = 8, sin emisión, 2400 s,
P_e ∈ {0; 0,05; 0,1; 0,3}, semillas 1 a 8 (25 corridas nuevas; las 7 ya terminadas se reusan).
`analisis/sondeo_trampa.py --q2 8 --pe 0 0.05 0.1 0.3 --semillas 8`.

**Criterio, fijado antes de correr.** El máximo se da por confirmado si Q(0,05) o Q(0,1) supera a
Q(0) en más de 2 errores estándar (error combinado de las dos medias). Si no, queda como indicio.

**Hipótesis (antes de correr).**
1. Con P_e = 0 la colonia queda en F₁ en más de la mitad de las semillas, con Q ≈ 66 en esas.
2. Con P_e = 0,05 y 0,1 queda en F₁ en menos semillas que con P_e = 0, y la media de Q es mayor.
3. Con P_e = 0,3 la media de Q es menor que con 0,05 y 0,1.
4. No tengo una apuesta firme sobre si la diferencia pasa los 2 errores estándar: el desvío entre
   semillas con regla k fue de 40 a 100 y con 8 semillas el error de cada media ronda 15 a 35.

## 2026-12-11 (sigue) — Resultado de la confirmación con q₂ = 8: el máximo no se confirma

Regla k, B, F₁ a 75 cm y F₂ a 150 cm, N = 1000, q₂ = 8, 8 semillas, 2400 s. Tabla:
`datos/sondeo_2026-12-11/tabla_trampa.csv` (58 corridas en total; las de esta entrada son las de
q₂ = 8 con P_e = 0; 0,05; 0,1 y 0,3).

| P_e | 0 | 0,05 | 0,1 | 0,3 |
|---|---|---|---|---|
| Q medio ± error estándar | 79 ± 15 | 81 ± 22 | 94 ± 17 | 53 ± 11 |
| Mediana | 66 | 43 | 97 | 72 |
| Corridas que quedan en F₁ | 5 de 8 | 5 de 8 | 2 de 8 | 3 de 8 |
| Q de las que quedan en F₁ | 18 a 66 | 41 a 44 | 31 y 32 | 15 a 21 |
| Q de las que van a F₂ | 76 a 152 | 76 a 190 | 74 a 153 | 72 a 77 |

**Criterio.** No se cumple: Q(0,1) supera a Q(0) en 0,7 errores estándar y Q(0,05) en 0,1. El
máximo **no se confirma**; el valor más alto sigue en P_e = 0,1 pero es indistinguible de P_e = 0.

**Hipótesis.**
1. **Cumplida.** Con P_e = 0 la colonia queda en F₁ en 5 de 8 semillas; cuatro de ellas con
   Q = 65–66 y una con 18.
2. **A medias.** Con P_e = 0,1 quedan en F₁ 2 de 8 y la media es mayor (94 contra 79); con
   P_e = 0,05 quedan 5 de 8 y la media es igual (81). Con 8 semillas, 2 de 8 contra 5 de 8 no es
   una diferencia significativa.
3. **Cumplida.** Con P_e = 0,3 la media es 53.
4. Se cumplió el temor: el error de cada media es de 11 a 22 y no alcanza para separar.

**Lectura.** Se ven los dos efectos que pide el mecanismo, uno contra el otro. Explorar ayuda a
elegir: con P_e = 0,1 menos corridas quedan en la fuente pobre. Y explorar cuesta en cualquiera de
los dos estados: una colonia atrapada en F₁ entrega 66 sin exploradoras, 42 con P_e = 0,05, 31 con
0,1 y 15 a 21 con 0,3; una colonia en F₂ baja a 72–77 con P_e = 0,3. Con q₂ = 8 la ganancia de
escapar y el costo quedan del mismo tamaño que el desvío entre semillas.

**No comprobado:** más semillas (para separar 94 de 79 con este desvío harían falta del orden de
70 por punto: diferencia de 15, desvío de unos 45, 2 errores estándar); q₂ entre 8 y 16; otra distancia de F₁.

## 2026-12-11 (sigue) — Limpieza del motor y presentación pasada a N = 1000

**Motor.** Sin cambios de comportamiento: comentarios al día (regla de llegada y de salida en la
descripción del ciclo, opciones nuevas en `Main`), `--distancia1` en la ayuda, un formateador de
números en lugar de dos. Se recompiló con `./build.sh` y se borró `out/classes_d1`;
`analisis/sondeo_trampa.py` usa ahora `scripts/run_sim.sh` como los demás.
**Control:** `eventos.txt`, `estados.txt` y `estatico.txt` idénticos byte a byte a los del motor
anterior en cuatro corridas de 300 s con N = 300 (base; salida al azar con M = 100 y olfato 23 cm;
regla k; η = 0,05 con llegada por cono y t₀ del tramo), y `eventos.txt` idéntico en una de 200 s
con `--distancia1 75`. La validación de la suma agregada (`-Dhormigas.validar=true`) se dejó.

**Presentación.** `presentacion/presentacion.tex` usaba las figuras y los números del barrido de
N = 300 con media vuelta. Se pasó al barrido de N = 1000 con salida al azar
(`datos/defensa_n1000/`): tabla de parámetros, ciclo de la hormiga, resultados y anexo. Las figuras
se copiaron a `presentacion/figuras/n1000_*.png` desde `datos/defensa_n1000/figuras/`; las
animaciones son las `n1000_*` que ya estaban. Cada número de las diapositivas nuevas sale de
`datos/defensa_n1000/resumen.txt` o `agrupado.txt`. Quedan con N = 300, y lo dicen, las dos
pruebas previas del anexo (regla de llegada y paso temporal).

**Queda viejo:** `docs/guia_oral/` (números, reparto de páginas y guion son del barrido de
N = 300) y `presentacion/numeros.tex` (solo se usan de ahí la cantidad de realizaciones y los
tiempos). Los links de YouTube de las animaciones siguen pendientes.

## 2026-12-11 (sigue) — Guía oral pasada a N = 1000

`docs/guia_oral/` usaba los números, las figuras y el reparto de páginas del barrido de N = 300.
Se reescribieron `resumen.tex` (resumen, reparto y guion con las páginas de la presentación
nueva) y `resultados.tex` (figuras `n1000_*`, números de `datos/defensa_n1000/resumen.txt` y
`agrupado.txt`), y se agregó la sección "La hipótesis del grupo y el análisis extra" con lo de
`docs/HIPOTESIS_Y_CONCLUSION.md`. En `guia_oral.tex` el modelo y la tabla de parámetros dicen
N = 1000 y salida al azar, con la tabla de Q/N de `DECISIONES.md` §13; las pruebas previas de la
regla de llegada y de sensibilidad quedan marcadas como hechas con N = 300. En `preguntas.tex`
se actualizaron las respuestas sobre transitorio, barras de error, tiempos y óptimo, y se
agregaron las de la hipótesis. La guía ya no usa los números de N = 300 de
`presentacion/numeros.tex`.

**Propuesto y sin confirmar por el grupo:** el reparto María 15–26, Ian 27–35 (antes 15–24 y
25–34). **Lectura no comprobada** que figura en `teoria.tex`: que la suma vectorial lineal
equivale al caso n = 1 de Deneubourg y por eso no concentra.

## 2026-12-11 (sigue) — Presentación simplificada

**Pedido del usuario:** la presentación era demasiado compleja y mostraba pocas animaciones;
tienen que estar sí o sí los cuatro gráficos del pizarrón.

**Cuerpo (29 páginas, 22 diapositivas con contenido).** Quedan los cuatro gráficos del pizarrón:
C(t), Q contra P_e (A y B), histograma de T_v y ⟨T_v⟩ contra P_e. Las curvas contra P_e del cuerpo
muestran cuatro calidades (q₂ = 1, 4, 16, 64) en lugar de siete: figuras `*_simple` de
`analisis/defensa_n1000.py simples`, con los mismos datos de `barrido_n1000.csv`. Feromona y
rastro pasaron a una sola diapositiva, la animación de cerca va apenas se explica el modelo, y
Observables dice Q = dC/dt en el estacionario.

**Animaciones: de 5 a 8 videos en el cuerpo.** Dos nuevas (`analisis/videos_n1000.py generales`,
1200 s, semilla 1, A, P_e = 0,02): q₂ = 1 y q₂ = 64, lado a lado. La de P_e = 0 salió del anexo y
va al lado de la de P_e = 0,3. Los porcentajes de esas diapositivas (mitad y mitad; 90 %) son las
medias del barrido (`resumen.txt`: 0,500 y 0,895), no medidas sobre esos videos.

**Al anexo:** caudal relativo agrupado, entregas por fuente, fracción de F₂, óptimo, costo de
explorar según la detección, por qué no aparece la hipótesis, las curvas con las siete calidades
y una diapositiva nueva con la tabla del régimen con la fuente pobre más cerca.

**Guía oral:** reparto y guion con las páginas nuevas (propuesta: Mauro 1–14, María 15–21, Ian
22–29), dos preguntas nuevas (qué es Q; si se puede sacar la autonomía, con los datos de
`tabla_sinaut.csv`). Se sacó de `teoria.tex` la lectura no comprobada sobre Deneubourg que
mencionaba la entrada anterior. Los links de YouTube pendientes ahora son ocho.

## 2026-12-11 (sigue) — Fusión con el trabajo de Ian sobre los tres estados estacionarios

El remoto tenía cuatro commits de Ian del 2026-12-10 (`feccc37`, `ef17fc1`, `eb2e93a`,
`0306bc3`): opciones del motor para variantes del reparto entre fuentes, el análisis de "los tres
estados estacionarios" (`analisis/reparto.py`, `analisis/videos_regimen.py`) y la presentación y
la guía con esos resultados. Parten del estudio con N = 300 y media vuelta, donde cada
realización se quedaba con una fuente; ese régimen fue reemplazado por N = 1000 con salida al
azar (`docs/DECISIONES.md` §13).

**Decisión del usuario:** priorizar el estudio de N = 1000 y no arriesgar la reproducibilidad.
La fusión conserva el árbol de este lado sin cambios: el motor es el mismo que generó
`datos/defensa_n1000/` y los sondeos, byte a byte. Los cuatro commits quedan en la historia del
repositorio, con sus entradas de bitácora, pero sus archivos no están en el árbol actual. Para
verlos: `git show 0306bc3:hormigas/BITACORA.md`, o `git checkout 0306bc3` para el árbol completo.

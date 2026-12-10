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

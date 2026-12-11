# hormigas

**El trabajo a desarrollar está en [`CONSIGNA.md`](CONSIGNA.md).** Es el TP Final acordado con la cátedra: dos fuentes de comida desde el inicio, en dos disposiciones (90° y 180°), y la pregunta es cuál es la probabilidad de explorar óptima según la calidad de las fuentes.

## Para empezar a desarrollar

1. Leer `CONSIGNA.md` completa. La última sección lista lo que está propuesto y falta confirmar con la cátedra.
2. Mirar las fotos de `pizarron/` y `PLAN_ACORDADO.md`, que es la transcripción del pizarrón. Si la consigna y el pizarrón no coinciden, vale la consigna, que incorpora las correcciones posteriores.
3. El motor definitivo se escribe de cero con el estilo de los TPs de la cursada: output en archivo de texto, y análisis y animación como módulos separados. El lenguaje lo decide el grupo.
4. Orden sugerido: hormigas y feromonas puntuales con el cell index method; control con una sola fuente y su animación; después C(t) y el caudal Q; recién entonces los barridos de P_e y q₂.

El motor y el barrido definitivo ya existen (sección siguiente). Régimen vigente: N = 1000 y dirección al azar al salir del hormiguero; resultados en `datos/defensa_n1000/` y en `docs/DECISIONES.md` §13.

## Motor definitivo (Java) y análisis

Decisiones del modelo y de los parámetros: `docs/DECISIONES.md`.

```
src/ss/hormigas/   motor (Java 21, sin dependencias): Main, Parametros, Simulacion, Feromonas, Geometria
build.sh           compila a out/classes
scripts/run_sim.sh corrida individual (--ayuda lista las opciones)
analisis/          Python (.venv con numpy, matplotlib, imageio-ffmpeg)
  _comun.py        lectura de salidas y observables (C(t), Q, T_v)
  barrido.py       barrido principal y tabla out/analisis/barrido.csv
  figuras.py       figuras de resultados en out/analisis/figuras
  dt.py            elección del paso temporal
  variantes.py     comparación de reglas de llegada y de t₀
  animar.py        animaciones y fotogramas de una corrida
  videos.py        corre y anima los casos de la presentación
  figuras_ppt.py   copia figuras a presentacion/ y escribe presentacion/numeros.tex
  sondeo_ruido.py  sondeo de ruido, N y salida al azar (datos/sondeo_2026-12-10)
  costo_explorar.py  análisis extra: Q(Pe)/Q(0) por variante de detección (lee las tablas del sondeo)
  sondeo_trampa.py  fuente pobre cerca y rica lejos, regla k (datos/sondeo_2026-12-11)
  parcial.py       vista parcial de un barrido en curso
  defensa_n1000.py tabla, figuras y números del barrido definitivo (datos/defensa_n1000)
  agrupado_n1000.py  curva Q(Pe) juntando todos los q2 (datos/defensa_n1000/agrupado.txt)
  videos_n1000.py  animaciones del régimen definitivo
presentacion/      diapositivas (beamer); presentacion_entrega.tex y presentacion_oral.tex
docs/guia_oral/    guía de estudio para la presentación y la oral (guia_oral.tex)
out/               corridas y análisis (no se versiona)
```

```bash
./build.sh
python3 -m venv .venv && .venv/bin/pip install numpy matplotlib imageio-ffmpeg
./scripts/run_sim.sh --disposicion A --q2 8 --pe 0.02 --t-sim 900 --salida out/prueba   # chequeo rápido
.venv/bin/python analisis/barrido.py correr --semillas 10    # barrido completo (unos 20 min, usa todos los núcleos)
.venv/bin/python analisis/barrido.py tabla
.venv/bin/python analisis/figuras.py todas
.venv/bin/python analisis/dt.py
# barrido definitivo (N = 1000, salida al azar; unas 3 horas) y su análisis
.venv/bin/python analisis/barrido.py correr --carpeta barrido_n1000 --n 1000 --salida-con-comida azar --q2s 1,2,4,8,16,32,64 --semillas 10
.venv/bin/python analisis/defensa_n1000.py tabla && .venv/bin/python analisis/defensa_n1000.py figuras && .venv/bin/python analisis/defensa_n1000.py numeros
.venv/bin/python analisis/agrupado_n1000.py
.venv/bin/python analisis/videos.py                         # animaciones (unos 5 min)
.venv/bin/python analisis/figuras_ppt.py
cd presentacion && tectonic presentacion_entrega.tex && tectonic presentacion_oral.tex
cd ../docs/guia_oral && tectonic guia_oral.tex
```

Los videos quedan en `presentacion/videos/` y no se versionan (unos 20 MB cada uno).

Salidas de una corrida: `estatico.txt` (parámetros y fuentes), `eventos.txt` (cambios de
tramo: S sale, F llega a la fuente, E entrega, A abandona por autonomía, V vuelve sin comida),
`estados.txt` (x y θ estado tramo carga de cada hormiga cada dt₂), `feromonas.txt` (marcas
vivas, solo con `--dt-feromonas`) y `resumen.txt` (tiempo de cómputo y cantidad de marcas).

## Qué quedó del prototipo

Todo lo que sigue describe el **prototipo anterior, ya superado**: otro modelo de feromona (campos en grilla) y otro escenario (la segunda fuente aparecía después). Sirve como referencia de valores (N, v, distancias) y de scripts de animación, no como base del motor. `motor2.py`, `PLAN_PIZARRON.md` y `VEREDICTO.md` son de ese prototipo.

Colonia de hormigas que se comunica por feromonas. Hay una fuente de comida pobre cerca y, más tarde, aparece una rica más lejos. La variable es la probabilidad `p` de que una hormiga salga del hormiguero a explorar en vez de seguir el rastro.

## Por dónde empezar (prototipo)

- `VEREDICTO.md`: el estado actual está en la primera sección; el resto es del prototipo v1, ya superado.
- `PLAN_PIZARRON.md`: las cinco cosas para el pizarrón, con el motor v2.
- `BITACORA.md`: las 8 etapas, hipótesis y decisiones. La última sección es la más nueva.
- `PROMPT.md`: el encargo original.

## Dos motores

| Motor | Archivo | Estado |
|---|---|---|
| v2 | `motor2.py` | Último del prototipo. Reglas de AntSimulator (johnBuffer, MIT) en numpy y en metros: dos feromonas, depósito por máximo, evaporación lineal. La cabecera del archivo lista qué se copió y qué se agregó. |
| v1 | `hormigas.py` | Superado. Una sola feromona, depósito aditivo. Se conserva porque `VEREDICTO.md` y las figuras 1 a 7 salen de él. |

## Archivos del motor v2

- `cerca1.py`: línea de tiempo por semilla con la geometría vigente (fuentes a 1,5 m y 3 m). Define `GEO` y `T0`.
- `cerca2.py`: barrido de las perillas de ruido propias de AntSimulator.
- `cerca3.py`: **barrido principal**, `p` × calidad, 4 semillas, 60 min. Escribe `datos/cerca3.json`; la tabla legible es `datos/cerca3_tabla.txt`.
- `fig_cerca3.py`: genera `figuras/fig8_v2_recoleccion.png`.
- `cerca4.py` y `fig_cerca4.py`: confirmación con 10 semillas y 120 min. Datos en `datos/cerca4.json`, tabla en `datos/cerca4_tabla.txt`, figura en `figuras/fig9_v2_confirmacion.png`.
- `video2.py` y `videos3.sh`: videos lentos con lupa. Necesitan `ffmpeg`.
- `prueba2*.py`: sondeos con la geometría anterior (fuentes lejos).

## Archivos del motor v1

`barrido.py`, `exp1.py`, `exp2.py`, `exp3.py`, `estacionario.py`, `chequeo0.py`, `figuras.py`, `foto.py`, `anim.py` y `espiral.py` (sondeo de espirales de la muerte).

## Cómo correr

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
```

Chequeo rápido (16 corridas en 8 procesos, algunos minutos):

```bash
.venv/bin/python cerca1.py
```

Barrido principal y su figura (128 corridas de 60 min simulados; tarda bastante):

```bash
.venv/bin/python cerca3.py > datos/cerca3_tabla.txt
```

```bash
.venv/bin/python fig_cerca3.py
```

## Videos

En el repositorio hay uno solo del motor v2, `animaciones/liviano/v3_mudanza_completa_720p.mp4`, y uno del v1. Los demás se regeneran con `./videos3.sh a`, `b` o `c`.

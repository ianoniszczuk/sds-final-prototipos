# hormigas — prototipo descartable

Colonia de hormigas que se comunica por feromonas. Hay una fuente de comida pobre cerca y, más tarde, aparece una rica más lejos. La variable es la probabilidad `p` de que una hormiga salga del hormiguero a explorar en vez de seguir el rastro.

## Por dónde empezar

- `VEREDICTO.md`: el estado actual está en la primera sección; el resto es del prototipo v1, ya superado.
- `PLAN_PIZARRON.md`: las cinco cosas para el pizarrón, con el motor v2.
- `BITACORA.md`: las 8 etapas, hipótesis y decisiones. La última sección es la más nueva.
- `PROMPT.md`: el encargo original.

## Dos motores

| Motor | Archivo | Estado |
|---|---|---|
| v2 | `motor2.py` | **Vigente.** Reglas de AntSimulator (johnBuffer, MIT) en numpy y en metros: dos feromonas, depósito por máximo, evaporación lineal. La cabecera del archivo lista qué se copió y qué se agregó. |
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

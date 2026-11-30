# epidemia — prototipo descartable

Epidemia SIR con partículas que se mueven en un recinto y se contagian por cercanía. La variable es la movilidad, a igual R₀ teórico.

## Por dónde empezar

- `VEREDICTO.md`: conclusión, riesgos y comparación con hormigas.
- `PLAN_PIZARRON.md`: las cinco cosas para el pizarrón.
- `DERIVACION_R0.md`: cómo se calcula R₀ en este modelo.
- `BITACORA.md`: las 8 etapas y la bibliografía verificada.
- `PROMPT.md`: el encargo original.

## Archivos

- `sim.py`: motor. Partículas off-lattice con rapidez constante, vecinos por cell index method, compilado con numba.
- `validar.py`: chequeos rápidos contra la teoría de población bien mezclada.
- `barridos.py`: barridos A (tamaño final contra movilidad), B (umbral de vacunación), C (R₀ de primera generación) y D (curvas). Escribe `resultados/*.npz`.
- `figuras.py`: genera `figuras/` e imprime los números clave.

## Cómo correr

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
```

Chequeo rápido:

```bash
.venv/bin/python validar.py
```

Barridos (usa 9 procesos; tarda bastante) y figuras:

```bash
.venv/bin/python barridos.py base var
```

```bash
.venv/bin/python figuras.py
```

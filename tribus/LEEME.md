# tribus — prototipo descartable

Tres tribus con dominancia cíclica (piedra, papel o tijera) en una grilla. La variable es la movilidad de los individuos.

- `VEREDICTO.md`: conclusión, riesgos, comparación con hormigas. Empezar por acá.
- `PLAN_PIZARRON.md`: las cinco cosas para el pizarrón.
- `BITACORA.md`: las 8 etapas y la bibliografía verificada.
- `PROMPT.md`: el encargo original.
- `rps.py`: motor. `barrido.py`: barridos. `analisis.py` y `figs_patrones.py`: figuras.
  `control_rng.py` y `test_rapido.py`: chequeos.
- `data/`: una fila por realización. `figs/`: figuras.

## Cómo correr

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
```

Chequeo rápido:

```bash
.venv/bin/python test_rapido.py
```

Barrido de tamaño con 8 procesos (tarda bastante) y figuras:

```bash
.venv/bin/python barrido.py tamano 8
```

```bash
.venv/bin/python analisis.py
```

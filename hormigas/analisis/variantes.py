"""Por qué el modelo final difiere de la lectura literal de la consigna.

Cuatro variantes en el mismo caso (A, q2 = 8, Pe = 0,02), 5 semillas, 1 h:
  literal: t0 = instante del depósito, llegada dentro del cono, media vuelta al volver sin comida
  t0_tramo: t0 = inicio del tramo de la hormiga, el resto igual a la literal
  llegada (modelo final): t0 = instante del depósito, llegada a menos de r_v, salida al azar
  tramo_llegada: los dos cambios juntos
Usa scripts/run_variante.sh (clases en out/classes_nuevo, o CLASES).

Uso: python analisis/variantes.py
"""
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comun import OUT, RAIZ, T_TRANSITORIO, caudal, comida_acumulada, leer_eventos
import figuras

VARIANTES = {
    "literal": ["--t0-marca", "deposito", "--llegada", "cono", "--salida-sin-comida", "media_vuelta"],
    "t0_tramo": ["--t0-marca", "tramo", "--llegada", "cono", "--salida-sin-comida", "media_vuelta"],
    "llegada": ["--t0-marca", "deposito", "--llegada", "circulo", "--salida-sin-comida", "azar"],
    "tramo_llegada": ["--t0-marca", "tramo", "--llegada", "circulo", "--salida-sin-comida", "azar"],
}
ETIQUETAS = {"literal": "consigna\nliteral", "t0_tramo": "$t_0$ de\ntramo", "llegada": "llegada\n$d < r_v$\n(final)",
             "tramo_llegada": "las dos"}
CASO = ["--disposicion", "A", "--q2", "8", "--pe", "0.02", "--t-sim", "3600"]
SEMILLAS = range(1, 6)


def correr(v, s):
    d = os.path.join(OUT, "variantes", f"{v}_s{s}")
    if not os.path.exists(os.path.join(d, "resumen.txt")):
        extra = ["--dt2", "1800", "--dt-feromonas", "1800"] if s == 1 else ["--dt2", "3600"]
        subprocess.run([os.path.join(RAIZ, "scripts", "run_variante.sh"), *CASO, *VARIANTES[v], *extra,
                        "--semilla", str(s), "--salida", d], check=True, capture_output=True)
    return d


def main():
    with ThreadPoolExecutor(5) as ex:
        dirs = {(v, s): d for (v, s), d in zip([(v, s) for v in VARIANTES for s in SEMILLAS],
                                               ex.map(lambda vs: correr(*vs), [(v, s) for v in VARIANTES for s in SEMILLAS]))}
    res = {}
    for v in VARIANTES:
        qs, ents = [], []
        for s in SEMILLAS:
            ev = leer_eventos(dirs[(v, s)])
            t, c = comida_acumulada(ev, 8)
            qs.append(caudal(t, c, T_TRANSITORIO)[0])
            ents.append(((ev["tipo"] == "E") & (ev["t"] >= T_TRANSITORIO)).sum())
        res[v] = (np.mean(qs), np.std(qs, ddof=1), np.mean(ents))
        print(f"{v:10s} Q = {np.mean(qs):6.2f} ± {np.std(qs, ddof=1):5.2f}   entregas en el estacionario: {np.mean(ents):.0f}")
    fig, ax = plt.subplots(figsize=(9, 7))
    xs = np.arange(len(VARIANTES))
    ax.bar(xs, [res[v][0] for v in VARIANTES], yerr=[res[v][1] for v in VARIANTES], capsize=8,
           color=["0.65", "0.5", "tab:green", "0.5"])
    ax.set_xticks(xs)
    ax.set_xticklabels([ETIQUETAS[v] for v in VARIANTES])
    ax.set_ylabel(figuras.ETQ_Q)
    figuras.guardar(fig, "variantes_caudal")
    return res


if __name__ == "__main__":
    main()

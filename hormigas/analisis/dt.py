"""Elección del paso temporal: Q y ⟨T_v⟩ para varios dt en un caso fijo.

Para comparar con la misma física se mantiene la difusión angular D_θ = α²/(6 dt) de la
exploradora: α = 0,3·√(dt/0,1). τ = 0,5 s es múltiplo de todos los dt.

Uso: python analisis/dt.py [--semillas 6]
"""
import argparse
import csv
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comun import OUT, T_SIM, T_TRANSITORIO, caudal, comida_acumulada, correr_muchas, leer_eventos, viajes
import figuras  # noqa: F401  (estilo de las figuras)

DTS = [0.05, 0.1, 0.25]
CASO = dict(disposicion="A", q2=8, pe=0.02)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--semillas", type=int, default=6)
    a = ap.parse_args()
    tareas = []
    for dt in DTS:
        for s in range(1, a.semillas + 1):
            tareas.append((f"dt/dt{dt:g}_s{s}", dict(CASO, dt=dt, alfa=0.3 * np.sqrt(dt / 0.1), semilla=s,
                                                     t_sim=T_SIM, dt2=600)))
    correr_muchas(tareas)
    filas = []
    for carpeta, p in tareas:
        d = os.path.join(OUT, carpeta)
        ev = leer_eventos(d)
        t, c = comida_acumulada(ev, CASO["q2"])
        q, _ = caudal(t, c, T_TRANSITORIO)
        v = viajes(ev)
        v = v[v["t1"] >= T_TRANSITORIO]
        ms = float(open(os.path.join(d, "resumen.txt")).read().split()[1])
        filas.append(dict(dt=p["dt"], semilla=p["semilla"], Q=q, tv=v["dur"].mean(), walltime_s=ms / 1000))
    os.makedirs(os.path.join(OUT, "analisis"), exist_ok=True)
    with open(os.path.join(OUT, "analisis", "dt.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0]))
        w.writeheader()
        w.writerows(filas)
    dts = np.array([f["dt"] for f in filas])
    fig, ax = plt.subplots()
    for col, et, color, mk in [("Q", figuras.ETQ_Q, "k", "o")]:
        v = np.array([f[col] for f in filas])
        m = [v[dts == d].mean() for d in DTS]
        s = [v[dts == d].std(ddof=1) for d in DTS]
        ax.errorbar(DTS, m, s, marker=mk, ms=10, capsize=5, color=color, lw=1.5)
        ax.set_ylabel(et)
        for d, mm, ss in zip(DTS, m, s):
            print(f"dt={d:g}  Q={mm:.3f} ± {ss:.3f}")
    ax.set_xscale("log")
    ax.set_xticks(DTS)
    ax.set_xticklabels([f"{d:g}" for d in DTS])
    ax.minorticks_off()
    ax.set_xlabel("Paso temporal $dt$ (s)")
    ax.set_ylim(0, None)
    figuras.guardar(fig, "dt_caudal")
    for d in DTS:
        w = [f["walltime_s"] for f in filas if f["dt"] == d]
        print(f"dt={d:g}  tiempo de cómputo {np.mean(w):.0f} s")


if __name__ == "__main__":
    main()

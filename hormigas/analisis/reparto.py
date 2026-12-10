"""Prueba rápida de variantes del modelo para el reparto del caudal entre las dos fuentes.

Uso:
  python analisis/reparto.py correr [--semillas 4]
  python analisis/reparto.py tabla      # out/analisis/reparto.csv y resumen en pantalla

Cada corrida queda en out/reparto/<variante>/<disp>_q<q2>_pe<pe>_s<semilla>/. La medida es la
fracción de entregas de F2 de cada corrida en el estacionario (t ≥ 1200 s) y cuántas corridas
quedan "todo a una" (menos del 5 % o más del 95 % de las entregas de una misma fuente).
"""
import argparse
import csv
import os
import sys
import time
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comun import OUT, T_SIM, correr_muchas, nombre
from barrido import fila

CARPETA = "reparto"
VARIANTES = {
    "base": {},
    "autonomia25": {"autonomia": 25},
    "autonomia40": {"autonomia": 40},
    "autonomia60": {"autonomia": 60},
    "espera": {"sin_marcas": "espera"},
    "espera_vuelve": {"sin_marcas": "espera_vuelve"},
    "lambda0.02": {"lambda": 0.02},
    "proporcional": {"eleccion": "proporcional"},
    "autonomia40_proporcional": {"autonomia": 40, "eleccion": "proporcional"},
}
Q2S = [1, 4, 16]
PES = [0.01, 0.05, 0.2]


def tareas(semillas, variantes, disp="A"):
    t = []
    for s in range(1, semillas + 1):
        for var in variantes:
            extra = VARIANTES[var]
            for q2 in Q2S:
                for pe in PES:
                    t.append((f"{CARPETA}/{var}/{nombre(disp, q2, pe, s)}",
                              dict(disposicion=disp, q2=q2, pe=pe, semilla=s, t_sim=T_SIM, dt2=60, **extra)))
    return t


def fila_var(carpeta):
    f = fila(carpeta)
    f["variante"] = carpeta.split("/")[1]
    return f


def tabla():
    carpetas = []
    for var in VARIANTES:
        base = os.path.join(OUT, CARPETA, var)
        if os.path.isdir(base):
            carpetas += [f"{CARPETA}/{var}/{c}" for c in sorted(os.listdir(base))
                         if os.path.exists(os.path.join(base, c, "resumen.txt"))]
    with ProcessPoolExecutor() as ex:
        filas = list(ex.map(fila_var, carpetas, chunksize=4))
    destino = os.path.join(OUT, "analisis", "reparto.csv")
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    with open(destino, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["variante"] + [k for k in filas[0] if k != "variante"])
        w.writeheader()
        w.writerows(filas)
    print(f"{len(filas)} corridas -> {destino}\n")
    resumen(filas)


def resumen(filas):
    g = defaultdict(list)
    for f in filas:
        g[(f["variante"], f["disposicion"], f["q2"], f["pe"])].append(f)
    print("fracción de F2 por semilla (%), Q medio, corridas 'todo a una'")
    for var in VARIANTES:
      for disp in ("A", "B"):
        if not any(k[0] == var and k[1] == disp for k in g):
            continue
        print(f"\n== {var} {disp}")
        extremos = total = 0
        for q2 in Q2S:
            for pe in PES:
                fs = g.get((var, disp, float(q2), pe), [])
                if not fs:
                    continue
                fr = []
                for f in fs:
                    tot = f["entregas_f1"] + f["entregas_f2"]
                    fr.append(np.nan if tot == 0 else 100 * f["entregas_f2"] / tot)
                ext = sum(1 for x in fr if not np.isnan(x) and (x < 5 or x > 95))
                extremos += ext
                total += len(fr)
                q = np.mean([f["Q"] for f in fs])
                print(f"  q2={q2:<3} pe={pe:<5} F2% {np.nanmean(fr):3.0f} (desvío {np.nanstd(fr, ddof=1):3.0f})"
                      f"   Q={q:6.1f}   extremos {ext}/{len(fr)}")
        print(f"  total 'todo a una': {extremos}/{total}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("accion", choices=["correr", "tabla"])
    ap.add_argument("--semillas", type=int, default=4)
    ap.add_argument("--variantes", nargs="+", default=list(VARIANTES), choices=list(VARIANTES))
    ap.add_argument("--disposicion", default="A", choices=["A", "B"])
    a = ap.parse_args()
    if a.accion == "correr":
        t0 = time.time()
        t = tareas(a.semillas, a.variantes, a.disposicion)
        correr_muchas(t)
        print(f"{len(t)} corridas, {time.time() - t0:.0f} s")
    tabla()

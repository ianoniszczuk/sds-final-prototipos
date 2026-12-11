"""Sondeo del régimen con trampa: fuente pobre cerca (F1 a D1) y rica lejos (F2 a 150 cm).

Regla de salida k, disposición B, N = 1000, sin emisión. Mide lo mismo que sondeo_ruido.py
(Q, fracción de F2, deriva, abandonos) y cuenta en cuántas semillas la colonia queda en F1.

Uso: python analisis/sondeo_trampa.py --q2 4 16 64 --pe 0 0.1 --semillas 4 [--hilos 5] [--d1 75]
Cada corrida queda en out/sondeo_trampa/<nombre>/ y la tabla en out/sondeo_trampa/tabla_trampa.csv.
Necesita el motor con --distancia1 (./build.sh).
"""
import argparse
import csv
import glob
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comun import OUT, RAIZ, SIM, T_SIM
from sondeo_ruido import medir

CARPETA = os.path.join(OUT, "sondeo_trampa")


def nombre(regla, d1, q2, pe, s):
    return f"{regla}_B_d{d1:g}_q{q2:g}_pe{pe:g}_s{s}"


def correr(regla, d1, q2, pe, s):
    salida = os.path.join(CARPETA, nombre(regla, d1, q2, pe, s))
    if os.path.exists(os.path.join(salida, "resumen.txt")):
        return
    args = [SIM, "--disposicion", "B", "--n", "1000", "--q2", str(q2), "--pe", str(pe), "--distancia1", str(d1),
            "--t-sim", str(T_SIM), "--dt2", "600", "--semilla", str(s), "--salida", salida]
    args += {"k": ["--salida-hormiguero", "k"], "mv": [], "azar": ["--salida-con-comida", "azar"]}[regla]
    subprocess.run(args, check=True, capture_output=True, cwd=RAIZ)


def tabla():
    filas = []
    for d in sorted(glob.glob(os.path.join(CARPETA, "*_s*"))):
        if not os.path.exists(os.path.join(d, "resumen.txt")) or os.path.basename(d).startswith("danada"):
            continue
        regla, _, d1, q2, pe, s = os.path.basename(d).split("_")
        q2 = float(q2[1:])
        try:
            m = medir(d, q2)
        except ValueError:   # eventos.txt dañado (corrida cortada o escrita dos veces): no se cuenta
            print("salteada, eventos dañados:", os.path.basename(d))
            continue
        filas.append(dict(regla=regla, d1=float(d1[1:]), q2=q2, pe=float(pe[2:]), semilla=int(s[1:]), **m))
    filas.sort(key=lambda f: (f["regla"], f["d1"], f["q2"], f["pe"], f["semilla"]))
    with open(os.path.join(CARPETA, "tabla_trampa.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0].keys()))
        w.writeheader()
        w.writerows(filas)
    print(f"{'regla':5s} {'d1':>4s} {'q2':>4s} {'pe':>5s} {'n':>2s} {'Q medio ± desvío':>18s} {'en F1':>6s}  Q/f2 por semilla")
    claves = sorted({(f["regla"], f["d1"], f["q2"], f["pe"]) for f in filas})
    for c in claves:
        g = [f for f in filas if (f["regla"], f["d1"], f["q2"], f["pe"]) == c]
        qs = [f["Q"] for f in g]
        en_f1 = sum(f["f2"] < 0.5 for f in g)
        desvio = np.std(qs, ddof=1) if len(qs) > 1 else float("nan")
        print(f"{c[0]:5s} {c[1]:4g} {c[2]:4g} {c[3]:5g} {len(g):2d} {np.mean(qs):9.1f} ± {desvio:6.1f} {en_f1:3d}/{len(g)}  "
              + " ".join(f"{f['Q']:.0f}/{f['f2']:.2f}" for f in g))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--regla", default="k", choices=["k", "mv", "azar"])
    ap.add_argument("--d1", type=float, default=75)
    ap.add_argument("--q2", type=float, nargs="+", default=[])
    ap.add_argument("--pe", type=float, nargs="+", default=[])
    ap.add_argument("--semillas", type=int, default=4)
    ap.add_argument("--hilos", type=int, default=5)
    a = ap.parse_args()
    tareas = [(a.regla, a.d1, q, pe, s) for s in range(1, a.semillas + 1) for q in a.q2 for pe in a.pe]
    with ThreadPoolExecutor(a.hilos) as ex:
        list(ex.map(lambda t: correr(*t), tareas))
    tabla()


if __name__ == "__main__":
    main()

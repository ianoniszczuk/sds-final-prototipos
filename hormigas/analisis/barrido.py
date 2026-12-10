"""Barrido principal: disposición × q2 × Pe × semillas, más el control con una sola fuente.

Uso:
  python analisis/barrido.py correr [--semillas 10] [--piloto]
  python analisis/barrido.py tabla            # recalcula out/analisis/barrido.csv desde las corridas

Cada corrida queda en out/barrido/<disp>_q<q2>_pe<pe>_s<semilla>/. La tabla tiene una fila
por corrida con Q, ⟨T_v⟩ de ida y de vuelta, y las entregas de cada fuente en el estacionario.
"""
import argparse
import csv
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comun import (DISPOSICIONES, OUT, PES_BARRIDO, Q2S, T_SIM, T_TRANSITORIO, caudal, comida_acumulada,
                    correr_muchas, entregas_por_fuente, leer_estatico, leer_eventos, nombre, viajes)

CARPETA = "barrido"
TABLA = "barrido.csv"
EXTRA = {}
# Modelos: "consigna" es el del primer barrido; "v2" agrega autonomía 40 s y elección
# proporcional del rastro al salir del hormiguero (ver BITACORA, 2026-12-09, reparto entre fuentes).
MODELOS = {
    "consigna": ("barrido", "barrido.csv", {}),
    "v2": ("barrido_v2", "barrido_v2.csv", {"autonomia": 40, "eleccion": "proporcional"}),
}


def tareas(semillas, piloto=False):
    disps = ["A"] if piloto else DISPOSICIONES
    q2s = [1, 8, 64] if piloto else Q2S
    t = []
    for s in range(1, semillas + 1):
        for pe in PES_BARRIDO:
            t.append((f"{CARPETA}/{nombre('U', 1, pe, s)}",
                      dict(disposicion="U", q2=1, pe=pe, semilla=s, t_sim=T_SIM, dt2=60, **EXTRA)))
            for d in disps:
                for q2 in q2s:
                    t.append((f"{CARPETA}/{nombre(d, q2, pe, s)}",
                              dict(disposicion=d, q2=q2, pe=pe, semilla=s, t_sim=T_SIM, dt2=60, **EXTRA)))
    return t


def fila(carpeta):
    d = os.path.join(OUT, carpeta)
    p = leer_estatico(d)
    ev = leer_eventos(d)
    q2 = p["q2"]
    t, c = comida_acumulada(ev, q2, p["t_sim"])
    q, _ = caudal(t, c, T_TRANSITORIO)
    n1, n2 = entregas_por_fuente(ev, T_TRANSITORIO)
    v = viajes(ev)
    est = v[v["t1"] >= T_TRANSITORIO]
    ida, vuelta = est[est["tramo"] == 0]["dur"], est[est["tramo"] == 1]["dur"]
    aband = ((ev["tipo"] == "A") & (ev["t"] >= T_TRANSITORIO)).sum()
    return dict(disposicion=p["disposicion"], q2=q2, pe=p["pe"], semilla=int(p["semilla"]), Q=q,
                tv_ida=ida.mean() if len(ida) else np.nan, tv_vuelta=vuelta.mean() if len(vuelta) else np.nan,
                tv=np.concatenate([ida, vuelta]).mean() if len(ida) + len(vuelta) else np.nan,
                n_ida=len(ida), n_vuelta=len(vuelta), entregas_f1=n1, entregas_f2=n2, abandonos=aband)


def tabla():
    base = os.path.join(OUT, CARPETA)
    carpetas = sorted(f"{CARPETA}/{c}" for c in os.listdir(base)
                      if os.path.exists(os.path.join(base, c, "resumen.txt")))
    with ProcessPoolExecutor() as ex:
        filas = list(ex.map(fila, carpetas, chunksize=4))
    os.makedirs(os.path.join(OUT, "analisis"), exist_ok=True)
    destino = os.path.join(OUT, "analisis", TABLA)
    with open(destino, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0].keys()))
        w.writeheader()
        w.writerows(filas)
    print(f"{len(filas)} corridas -> {destino}")


def leer_tabla():
    destino = os.path.join(OUT, "analisis", "barrido.csv")
    return np.genfromtxt(destino, delimiter=",", names=True, dtype=None, encoding=None)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("accion", choices=["correr", "tabla"])
    ap.add_argument("--semillas", type=int, default=20)
    ap.add_argument("--piloto", action="store_true")
    ap.add_argument("--modelo", choices=list(MODELOS), default="consigna")
    a = ap.parse_args()
    CARPETA, TABLA, EXTRA = MODELOS[a.modelo]
    if a.accion == "correr":
        ts = tareas(a.semillas, a.piloto)
        print(f"{len(ts)} corridas")
        correr_muchas(ts)
    tabla()

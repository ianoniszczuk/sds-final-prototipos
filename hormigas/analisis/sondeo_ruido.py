"""Sondeo corto: ¿con qué parámetros las dos fuentes conservan caudal en el estacionario?

Corre pocas semillas por configuración y mide, en la ventana [T_TRANSITORIO, T_SIM]:
  Q        caudal (pendiente de C(t))
  f2       fracción de las entregas que viene de F2
  menor    fracción de las entregas que aporta la fuente minoritaria de esa corrida
  deriva   Q de la segunda mitad de la ventana / Q de la primera mitad (1 = estacionario)
  aband    abandonos por autonomía en la ventana

Uso: python analisis/sondeo_ruido.py TANDA [--semillas 4]
Las tandas están en TANDAS. Cada corrida queda en out/sondeo_ruido/<nombre>/.
"""
import argparse
import csv
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comun import OUT, T_SIM, T_TRANSITORIO, caudal, comida_acumulada, correr_muchas, leer_eventos

BASE = dict(disposicion="A", pe=0.02, t_sim=T_SIM, dt2=600)


def _eta(valores, q2s=(1, 4), **extra):
    return {f"eta{e:g}_q{q:g}" + "".join(f"_{k}{v:g}" for k, v in extra.items()): dict(eta=e, q2=q, **extra)
            for e in valores for q in q2s}


def _otros():
    c = {}
    for q in (1, 4):
        for nombre, extra in [("lambda0.2", dict(**{"lambda": 0.2})), ("lambda0.1", dict(**{"lambda": 0.1})),
                              ("ltilde0", dict(lambda_tilde=0.0)), ("ltilde1", dict(lambda_tilde=1.0)),
                              ("apertura90", dict(apertura=90)), ("apertura150", dict(apertura=150)),
                              ("alfa1", dict(alfa=1.0)), ("n1000", dict(n=1000))]:
            c[f"{nombre}_q{q}"] = dict(q2=q, **extra)
    return c


TANDAS = {
    "eta": _eta([0, 0.05, 0.1, 0.2, 0.4, 0.8]),
    "otros": _otros(),
    "eta_fino": _eta([0.25, 0.3, 0.35]),
    "n": {f"n{n}_q{q}": dict(n=n, q2=q) for n in (30, 100, 600, 2000) for q in (1, 4)},
    "azar": {f"azar{x}_q{q}": dict(q2=q, salida_con_comida="azar", **e)
             for x, e in [("", {}), ("_n1000", dict(n=1000)), ("_eta0.1", dict(eta=0.1))] for q in (1, 4)},
    "n_mas": {f"n1000_{x}_q{q}": dict(n=1000, q2=q, **e)
              for x, e in [("ltilde0", dict(lambda_tilde=0.0)), ("eta0.05", dict(eta=0.05))] for q in (1, 4, 16)},
}


def medir(d, q2):
    ev = leer_eventos(d)
    t, c = comida_acumulada(ev, q2)
    medio = (T_TRANSITORIO + T_SIM) / 2
    q = caudal(t, c, T_TRANSITORIO)[0]
    qa = caudal(t, c, T_TRANSITORIO, medio)[0]
    qb = caudal(t, c, medio)[0]
    en = ev[(ev["tipo"] == "E") & (ev["t"] >= T_TRANSITORIO)]
    n1, n2 = (en["dato"] == 1).sum(), (en["dato"] == 2).sum()
    tot = max(n1 + n2, 1)
    ab = ((ev["tipo"] == "A") & (ev["t"] >= T_TRANSITORIO)).sum()
    return dict(Q=q, f2=n2 / tot, menor=min(n1, n2) / tot, deriva=qb / qa if qa > 0 else np.nan,
                entregas=n1 + n2, aband=ab)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tanda")
    ap.add_argument("--semillas", type=int, default=4)
    a = ap.parse_args()
    configs = TANDAS[a.tanda]
    tareas = []
    for nombre, extra in configs.items():
        for s in range(1, a.semillas + 1):
            tareas.append((os.path.join("sondeo_ruido", f"{nombre}_s{s}"), {**BASE, **extra, "semilla": s}))
    correr_muchas(tareas)
    filas = []
    print(f"{'config':28s} {'Q':>14s} {'f2':>6s} {'menor (por semilla)':>30s} {'deriva':>7s} {'entregas':>9s} {'aband':>6s}")
    for nombre, extra in configs.items():
        ms = [medir(os.path.join(OUT, "sondeo_ruido", f"{nombre}_s{s}"), extra["q2"]) for s in range(1, a.semillas + 1)]
        for s, m in enumerate(ms, 1):
            filas.append(dict(config=nombre, semilla=s, **m))
        qs = [m["Q"] for m in ms]
        menores = " ".join(f"{m['menor']:.2f}" for m in ms)
        print(f"{nombre:28s} {np.mean(qs):6.1f} ± {np.std(qs, ddof=1):5.1f} {np.mean([m['f2'] for m in ms]):6.2f} "
              f"{menores:>30s} {np.nanmean([m['deriva'] for m in ms]):7.2f} "
              f"{np.mean([m['entregas'] for m in ms]):9.0f} {np.mean([m['aband'] for m in ms]):6.0f}")
    salida = os.path.join(OUT, "sondeo_ruido", f"tabla_{a.tanda}.csv")
    with open(salida, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0].keys()))
        w.writeheader()
        w.writerows(filas)
    print("tabla:", salida)


if __name__ == "__main__":
    main()

"""Corre grillas de configuraciones en paralelo y guarda los escalares en JSON."""
import json, sys, itertools
from dataclasses import replace
from multiprocessing import Pool
import numpy as np
from hormigas import Params, simular, resumen

ETAS = [0, 0.25, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 2 * np.pi]
PS = [0, 0.01, 0.02, 0.05, 0.1, 0.15, 0.2, 0.3, 0.4, 0.6, 0.8, 1.0]


def uno(arg):
    etiqueta, P = arg
    m = resumen(simular(P), frac_trans=0.6)
    return dict(etiqueta=etiqueta, modo=P.modo, ruido=P.ruido, seed=P.seed, **m)


def correr(nombre, casos, seeds=4, procs=9):
    """casos: dict etiqueta -> Params base (se barre el ruido según el modo)."""
    tareas = []
    for et, base in casos.items():
        vals = ETAS if base.modo == "eta" else PS
        for r, s in itertools.product(vals, range(seeds)):
            tareas.append((et, replace(base, ruido=float(r), seed=s)))
    with Pool(procs) as pool:
        out = pool.map(uno, tareas, chunksize=2)
    json.dump(out, open(f"datos/{nombre}.json", "w"))
    return out


def tabla(out):
    for et in dict.fromkeys(o["etiqueta"] for o in out):
        print("==", et)
        rs = sorted({o["ruido"] for o in out if o["etiqueta"] == et})
        for r in rs:
            sel = [o for o in out if o["etiqueta"] == et and o["ruido"] == r]
            R = np.array([o["R"] for o in sel]); ph = np.array([o["phi"] for o in sel])
            ch = np.array([o["chi"] for o in sel])
            print(f"  {r:5.2f}  R={R.mean():6.2f}±{R.std(ddof=1)/np.sqrt(len(R)):4.2f}"
                  f"  Phi={ph.mean():4.2f} [{' '.join(f'{x:.2f}' for x in ph)}]  chi={np.nanmean(ch):6.2f}")

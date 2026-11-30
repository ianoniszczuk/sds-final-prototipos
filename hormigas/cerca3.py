"""Barrido principal del motor v2 (geometría cercana): p_expl x calidad, 4 semillas.

Observables sobre los últimos 10 min de 60 min simulados:
  R   = comida por minuto (entregas ponderadas por q)
  Phi = fracción de entregas que vienen de la fuente 2
  t_mud = primer minuto desde el que Phi > 0,5 de forma sostenida
"""
import json
import numpy as np
from multiprocessing import Pool
from motor2 import P2, Colonia
from cerca1 import GEO, T0

T = 3600.0
PS = [0.0, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.3]


def uno(arg):
    caso, q2, pe, s = arg
    kw = dict(fuentes=(1, 2), t_on2=T0, q2=q2) if caso == "dos" else {}
    c = Colonia(P2(**GEO, p_expl=pe, seed=s, **kw))
    while c.t < T:
        c.step()
    e = np.array(c.entregas, float).reshape(-1, 2)
    por_min = np.array([[np.sum((e[:, 0] // 60 == m) & (e[:, 1] == f)) for f in (1, 2)] for m in range(int(T // 60))])
    fin = por_min[-10:]
    R = float((fin[:, 0] * 1.0 + fin[:, 1] * q2).mean())
    phi = float(fin[:, 1].sum() / max(fin.sum(), 1))
    tot = por_min.sum(1)
    ph_t = np.where(tot > 0, por_min[:, 1] / np.maximum(tot, 1), 0)
    t_mud = None
    for m in range(len(ph_t)):
        if ph_t[m:].mean() > 0.9 and ph_t[m] > 0.5:
            t_mud = m; break
    return dict(caso=caso, q2=q2, p=pe, seed=s, R=R, phi=phi, t_mud=t_mud, halla2=c.primer_hallazgo[1],
                perdidas=len(c.perdidas), por_min=por_min.tolist())


if __name__ == "__main__":
    tareas = [("dos", q2, pe, s) for q2 in (2.0, 4.0, 8.0) for pe in PS for s in range(4)]
    tareas += [("una", 1.0, pe, s) for pe in PS for s in range(4)]
    with Pool(8) as pool:
        out = pool.map(uno, tareas, chunksize=1)
    json.dump(out, open("datos/cerca3.json", "w"))
    for caso, q2 in (("una", 1.0), ("dos", 2.0), ("dos", 4.0), ("dos", 8.0)):
        print(f"== {caso}  q2/q1 = {q2:g}")
        for pe in PS:
            sel = [o for o in out if o["caso"] == caso and o["q2"] == q2 and o["p"] == pe]
            R = np.array([o["R"] for o in sel])
            print(f"  p={pe:5.3f}  R={R.mean():7.0f} ± {R.std(ddof=1) / 2:4.0f}  Phi=[{' '.join('%.2f' % o['phi'] for o in sel)}]"
                  f"  t_mud(min)={[o['t_mud'] for o in sel]}  perdidas={np.mean([o['perdidas'] for o in sel]):.0f}")

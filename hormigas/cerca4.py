"""Confirmación del máximo (motor v2, geometría cercana): 10 semillas, 120 min simulados.

Guarda la serie por minuto de cada corrida para poder medir R con distintos
horizontes y el tiempo de mudanza.
"""
import json, sys, time
import numpy as np
from multiprocessing import Pool
from motor2 import P2, Colonia
from cerca1 import GEO, T0

T = 7200.0
PS = [0.0, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2]
SEMILLAS = range(10)


def uno(arg):
    q2, pe, s = arg
    c = Colonia(P2(**GEO, p_expl=pe, seed=s, fuentes=(1, 2), t_on2=T0, q2=q2))
    while c.t < T:
        c.step()
    e = np.array(c.entregas, float).reshape(-1, 2)
    m = (e[:, 0] // 60).astype(int)
    por_min = np.zeros((int(T // 60), 2), int)
    np.add.at(por_min, (np.minimum(m, len(por_min) - 1), e[:, 1].astype(int) - 1), 1)
    perd = np.array([t for t, _ in c.perdidas])
    return dict(q2=q2, p=pe, seed=s, halla2=c.primer_hallazgo[1], por_min=por_min.tolist(),
                perdidas_ultima_hora=int(np.sum(perd > T - 3600)))


if __name__ == "__main__":
    tareas = [(q2, pe, s) for q2 in (4.0, 8.0) for pe in PS for s in SEMILLAS]
    out, t0 = [], time.time()
    with Pool(9) as pool:
        for i, r in enumerate(pool.imap_unordered(uno, tareas)):
            out.append(r)
            if (i + 1) % 10 == 0:
                json.dump(out, open("datos/cerca4.json", "w"))
                print(f"{i + 1}/{len(tareas)}  {time.time() - t0:.0f} s", flush=True)
    json.dump(out, open("datos/cerca4.json", "w"))
    print("LISTO", flush=True)

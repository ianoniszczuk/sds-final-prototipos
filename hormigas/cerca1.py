"""Geometría cercana (d1 = 1,5 m, d2 = 3 m, recinto 5 m): línea de tiempo por semilla.

Fase A: una sola fuente -> cuándo se estabiliza el rastro.
Fase B: la fuente 2 aparece en t0 -> ¿se descubre?, ¿la colonia se muda?
"""
import sys
import numpy as np
from multiprocessing import Pool
from motor2 import P2, Colonia

GEO = dict(L=5.0, nido=(1.5, 1.5), d1=1.5, d2=3.0)
T0, T = 480.0, 2400.0


def uno(arg):
    nombre, kw = arg
    c = Colonia(P2(**GEO, **kw))
    while c.t < T:
        c.step()
    e = np.array(c.entregas, float).reshape(-1, 2)
    fila = []
    for a in range(0, int(T), 240):
        s = e[(e[:, 0] >= a) & (e[:, 0] < a + 240), 1]
        fila.append(f"{np.sum(s == 1) / 4:4.0f}/{np.sum(s == 2) / 4:<4.0f}")
    ph = c.primer_hallazgo
    f = lambda x: "nunca" if x is None else f"{x:5.0f}"
    return f"{nombre:30s} halla F1 {f(ph[0])} F2 {f(ph[1])}  perd={len(c.perdidas):4d} | " + " ".join(fila)


if __name__ == "__main__":
    casos = [(f"una fuente, semilla {s}", dict(seed=s)) for s in range(4)]
    for q2 in (1.0, 4.0, 8.0):
        for s in range(4):
            casos.append((f"dos, q2={q2:g}, semilla {s}", dict(fuentes=(1, 2), t_on2=T0, q2=q2, seed=s)))
    print("entregas por minuto F1/F2 en tramos de 4 min (F2 aparece en t = 480 s)")
    for l in Pool(8).map(uno, casos):
        print(l, flush=True)

"""Motor v2 con la segunda fuente apareciendo en t = 540 s (d2 = 2 d1)."""
import sys
import numpy as np
from multiprocessing import Pool
from motor2 import P2, Colonia, BUSCA, VUELVE, RECARGA

def uno(q2):
    c = Colonia(P2(fuentes=(1, 2), t_on2=540.0, q2=q2, seed=0))
    filas = []
    n1 = n2 = 0
    while c.t < 1800:
        c.step()
        if c.paso % int(120 / c.p.dt) == 0:
            e1 = sum(1 for _, s in c.entregas if s == 1); e2 = len(c.entregas) - e1
            filas.append(f"  t={c.t:5.0f}  F1/min={(e1-n1)/2:6.1f}  F2/min={(e2-n2)/2:6.1f}  buscan={np.sum(c.fase==BUSCA)} recargan={np.sum(c.fase==RECARGA)} perdidas={len(c.perdidas)}")
            n1, n2 = e1, e2
    return q2, c.primer_hallazgo, filas

if __name__ == "__main__":
    for q2, ph, filas in Pool(3).map(uno, [1.0, 4.0, 12.0]):
        print(f"== q2/q1 = {q2}  primer hallazgo F1, F2 = {ph}")
        print("\n".join(filas))

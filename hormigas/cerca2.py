"""Geometría cercana: barrido de las tres perillas de ruido, q2/q1 = 8, 3 semillas."""
import numpy as np
from multiprocessing import Pool
from cerca1 import uno, T0

if __name__ == "__main__":
    casos = []
    base = dict(fuentes=(1, 2), t_on2=T0, q2=8.0)
    for r in (0.06, 0.12, 0.2):
        for s in range(3):
            casos.append((f"ruido_dir={r}π s{s}", dict(ruido_dir=r * np.pi, seed=s, **base)))
    for l in (0.03, 0.1):
        for s in range(3):
            casos.append((f"liberty={l} s{s}", dict(liberty=(l, l), seed=s, **base)))
    for pe in (0.02, 0.1, 0.3):
        for s in range(3):
            casos.append((f"p_expl={pe} s{s}", dict(p_expl=pe, seed=s, **base)))
    print("entregas por minuto F1/F2 en tramos de 4 min (F2 aparece en t = 480 s), q2/q1 = 8")
    for l in Pool(8).map(uno, casos):
        print(l, flush=True)

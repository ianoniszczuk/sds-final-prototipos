"""Motor v2: ¿cuánto ruido hace falta para descubrir la fuente 2 (aparece en t = 540 s)?

Perilla agregada: p_expl, prob. de salir del hormiguero como exploradora. Se mide por tramos de 5 min.
"""
import numpy as np
from multiprocessing import Pool
from motor2 import P2, Colonia, BUSCA

T = 2400.0

def uno(arg):
    nombre, kw = arg
    c = Colonia(P2(fuentes=(1, 2), t_on2=540.0, seed=0, **kw))
    while c.t < T:
        c.step()
    e = np.array(c.entregas).reshape(-1, 2)
    fila = []
    for a in range(0, int(T), 300):
        s = e[(e[:, 0] >= a) & (e[:, 0] < a + 300), 1]
        fila.append(f"{np.sum(s == 1) / 5:4.0f}/{np.sum(s == 2) / 5:<4.0f}")
    ph = c.primer_hallazgo[1]
    return f"{nombre:28s} halla F2: {('%5.0f s' % ph) if ph else '  nunca'}  perdidas={len(c.perdidas):4d}  F1/F2 por min, cada 5 min: " + " ".join(fila)

if __name__ == "__main__":
    casos = []
    for q2 in (4.0, 8.0):
        for pe in (0.01, 0.05, 0.2):
            casos.append((f"q2={q2:g} p_expl={pe}", dict(q2=q2, p_expl=pe)))
    for linea in Pool(5).map(uno, casos):
        print(linea, flush=True)

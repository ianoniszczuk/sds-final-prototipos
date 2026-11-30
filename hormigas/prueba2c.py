"""Motor v2: ¿cuánto ruido hace falta para descubrir la fuente 2 (aparece en t = 540 s)?

Dos perillas de AntSimulator: ruido_dir (amplitud angular, def. 1) y liberty
(prob. de cortar el muestreo, def. 2). Se mide por tramos de 5 min.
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
        for r in (0.02, 0.06, 0.12, 0.2, 0.3):
            casos.append((f"q2={q2:g} ruido_dir={r}π", dict(q2=q2, ruido_dir=r * np.pi)))
        for l in (0.03, 0.1, 0.3):
            casos.append((f"q2={q2:g} liberty={l}", dict(q2=q2, liberty=(l, l))))
    for linea in Pool(5).map(uno, casos):
        print(linea, flush=True)

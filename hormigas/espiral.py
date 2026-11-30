"""Subtema 2, sondeo rápido: ¿aparecen "espirales de la muerte" con reglas mínimas?

Sin hormiguero ni comida. Una sola feromona que todas depositan y todas siguen
(sensores en cono, regla del máximo, ruido angular eta como en la def. 1).
Recinto periódico. Observable: fracción de hormigas "girando", definidas como
las que en una ventana W acumulan más de 2 vueltas netas de dirección.
"""
import sys
from multiprocessing import Pool
import numpy as np


def simular(N=200, L=60, eta=0.0, cone=np.pi / 3, r_s=3.0, K=7, lam=0.02,
            c_min=0.05, T=6000, W=500, seed=0, snap=False):
    rng = np.random.default_rng(seed)
    G = int(L)
    c = np.zeros((G, G))
    pos = rng.uniform(0, L, (N, 2))
    ang = rng.uniform(0, 2 * np.pi, N)
    offs = [0.0]
    for j in range(1, K // 2 + 1):
        a = cone * j / (K // 2)
        offs += [-a, a]
    offs = np.array(offs)
    giro = np.zeros(N)           # giro neto acumulado en la ventana
    fr = []
    for t in range(T):
        a = ang[:, None] + offs[None, :]
        sx = ((pos[:, 0, None] + r_s * np.cos(a)) % L).astype(int) % G
        sy = ((pos[:, 1, None] + r_s * np.sin(a)) % L).astype(int) % G
        cs = c[sy, sx]
        k = np.argmax(cs, 1)
        ve = cs[np.arange(N), k] > c_min
        d = np.where(ve, offs[k], 0.0) + rng.uniform(-eta / 2, eta / 2, N)
        ang += d
        giro += d
        np.add.at(c, (pos[:, 1].astype(int) % G, pos[:, 0].astype(int) % G), 1.0)
        pos[:, 0] = (pos[:, 0] + np.cos(ang)) % L
        pos[:, 1] = (pos[:, 1] + np.sin(ang)) % L
        c *= 1 - lam
        if (t + 1) % W == 0:
            fr.append(np.mean(np.abs(giro) > 2 * 2 * np.pi))
            giro[:] = 0
    out = dict(frac=float(np.mean(fr[len(fr) // 2:])), serie=fr)
    if snap:
        out.update(c=c, pos=pos, ang=ang)
    return out


def _uno(a):
    return a, simular(**a)["frac"]


if __name__ == "__main__":
    tareas = []
    for cone in (np.pi / 6, np.pi / 3, np.pi / 2):
        for eta in (0, 0.1, 0.2, 0.4, 0.8, 1.5):
            for N in (50, 200):
                for s in range(3):
                    tareas.append(dict(cone=cone, eta=eta, N=N, seed=s))
    with Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 8) as p:
        res = p.map(_uno, tareas)
    import json
    json.dump([[a, f] for a, f in res], open("datos/espiral.json", "w"))
    print("cono  eta   N   fracción girando (3 semillas)")
    for i in range(0, len(res), 3):
        a = res[i][0]
        print(f"{np.degrees(a['cone']):4.0f}  {a['eta']:4.1f} {a['N']:4d}  "
              + " ".join(f"{f:.2f}" for _, f in res[i:i + 3]))

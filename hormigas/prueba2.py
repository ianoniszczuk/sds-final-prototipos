"""Línea de tiempo del motor v2 con una fuente: ¿cuándo se descubre y se forma el rastro?"""
import sys, time
import numpy as np
from motor2 import P2, Colonia, BUSCA, VUELVE, RECARGA

def correr(T=900, **kw):
    c = Colonia(P2(**kw)); t0 = time.time(); n_ent = 0
    print(" t(s)  entregas/min  buscan vuelven recargan  dist.media(m)  perdidas(borde,auton)")
    while c.t < T:
        c.step()
        if c.paso % int(60 / c.p.dt) == 0:
            e = len(c.entregas) - n_ent; n_ent = len(c.entregas)
            d = np.hypot(*(c.pos - c.nido).T).mean()
            pb = sum(1 for _, m in c.perdidas if m == 0); pa = len(c.perdidas) - pb
            print(f"{c.t:5.0f}  {e:8d}  {np.sum(c.fase==BUSCA):8d} {np.sum(c.fase==VUELVE):6d} {np.sum(c.fase==RECARGA):6d}"
                  f"  {d:10.2f}   {pb},{pa}", flush=True)
    print("primer hallazgo:", c.primer_hallazgo, " cpu:", round(time.time() - t0, 1), "s")
    return c

if __name__ == "__main__":
    correr(seed=int(sys.argv[1]) if len(sys.argv) > 1 else 0)

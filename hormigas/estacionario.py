"""¿Cuándo es estacionario el rastro a la fuente 1? Fija t_on2 con un criterio.

Corre la colonia con una sola fuente y ruido p al salir. Para cada realización
busca t_est = primer instante desde el cual R(t) (ventanas de 100 pasos) queda
dentro de una banda alrededor de su valor estacionario (media del último
tercio): ±2 % o ±3 desvíos de la propia fluctuación estacionaria, lo que sea
mayor (con ruido, la fluctuación de conteo supera el 2 %).
"""
import json, sys
from multiprocessing import Pool
import numpy as np
from hormigas import Params, simular

BIN, T = 100, 8000
PS = [0.0, 0.05, 0.3]


def uno(arg):
    p, s = arg
    r = simular(Params(fuentes=(1,), modo="p", ruido_en="salida", ruido=p, T=T, bin=BIN, seed=s))
    return p, s, (r["ent"][:, 0] / BIN).tolist()


def t_est(serie, tol=0.02, suav=5):
    x = np.convolve(serie, np.ones(suav) / suav, mode="same")
    cola = x[2 * len(x) // 3:-suav]
    fin = cola.mean()
    banda = max(tol * fin, 3 * cola.std())      # 2 % o 3 sigma del propio estacionario
    fuera = np.nonzero(np.abs(x[:-suav] - fin) > banda)[0]
    return (fuera[-1] + 1) * BIN if fuera.size else 0


if __name__ == "__main__":
    if "--replot" in sys.argv:
        out = json.load(open("datos/estacionario.json"))
    else:
        with Pool(8) as pool:
            out = pool.map(uno, [(p, s) for p in PS for s in range(8)])
        json.dump(out, open("datos/estacionario.json", "w"))
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(8, 4.2))
    t = (np.arange(T // BIN) + 0.5) * BIN
    for p, col in zip(PS, ("C0", "C2", "C3")):
        ser = np.array([o[2] for o in out if o[0] == p])
        te = np.array([t_est(s) for s in ser])
        for s in ser:
            ax.plot(t, s, color=col, alpha=0.25, lw=0.8)
        ax.plot(t, ser.mean(0), color=col, lw=1.8, label=f"p = {p}: t_est = {te.mean():.0f} ± {te.std(ddof=1):.0f} (máx {te.max()})")
        print(f"p={p}: t_est por realización = {te.tolist()}  media {te.mean():.0f}  máx {te.max()}")
    ax.axvline(4000, color="k", ls="--", lw=1, label="t₀ = 4000 usado en el prototipo")
    ax.set_xlabel("t (pasos)"); ax.set_ylabel("R(t), una sola fuente (comida / paso)")
    ax.set_title("Formación del rastro a la fuente 1 (8 realizaciones por p; banda = máx(2 %, 3σ))")
    ax.legend(fontsize=8); ax.grid(alpha=0.3)
    fig.tight_layout(); fig.savefig("figuras/fig7_estacionario.png", dpi=140)

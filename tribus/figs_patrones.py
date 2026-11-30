"""Figuras de patrones: espirales, densidades en el tiempo, longitud de correlación contra M."""
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from rps import run

CMAP = ListedColormap(["black", "#e6194b", "#f5d033", "#3c78d8"])
NOMBRES = ["A", "B", "C"]; COL = ["#e6194b", "#c9a400", "#3c78d8"]

def corr_length(grid):
    """Radio donde la autocorrelación de la tribu A (promedio radial) cae a 1/e."""
    L = grid.shape[0]
    f = (grid == 1).astype(float); f -= f.mean()
    C = np.fft.ifft2(np.abs(np.fft.fft2(f)) ** 2).real; C /= C[0, 0]
    idx = np.minimum(np.arange(L), L - np.arange(L))
    rr = np.hypot(idx[:, None], idx[None, :]).round().astype(int)
    prof = np.bincount(rr.ravel(), C.ravel()) / np.bincount(rr.ravel())
    k = np.argmax(prof < 1 / np.e)
    return (k - 1) + (prof[k - 1] - 1 / np.e) / (prof[k - 1] - prof[k])

# 1. Espirales
L = 300; Ms = [3e-6, 3e-5, 1e-4, 3e-4, 1e-3]
fig, ax = plt.subplots(1, len(Ms), figsize=(16, 3.6))
for a, M in zip(ax, Ms):
    r = run(L, M, 11, t_max=800)
    a.imshow(r["grid"], cmap=CMAP, vmin=0, vmax=3, interpolation="nearest")
    ext = "" if r["t_ext"] < 0 else f"\nextinción en t={r['t_ext']:.0f}"
    a.set_title(f"M = {M:g}{ext}", fontsize=11); a.set_xticks([]); a.set_yticks([])
fig.suptitle(f"L = {L}, t = 800 generaciones (rojo A, amarillo B, azul C, negro vacío)")
fig.tight_layout(); fig.savefig("figs/espirales.png", dpi=130); plt.close(fig)

# 2. Densidades en el tiempo
L = 100; N = L * L
fig, ax = plt.subplots(3, 1, figsize=(9, 8), sharex=True)
for a, M in zip(ax, [1e-4, 4.5e-4, 2e-3]):
    r = run(L, M, 5, n_samples=2000); s = r["samples"]
    for k in range(3): a.plot(s[:, 0], s[:, k + 1] / N, color=COL[k], lw=0.8, label=NOMBRES[k])
    fin = "sin extinción hasta t = N" if r["t_ext"] < 0 else f"extinción en t = {r['t_ext']:.0f}"
    a.set_title(f"M = {M:g}  ({fin})", fontsize=11); a.set_ylabel("densidad"); a.set_ylim(0, 1)
ax[0].legend(ncol=3); ax[-1].set_xlabel("t (generaciones)"); ax[-1].set_xscale("log")
fig.suptitle(f"L = {L}: densidad de cada tribu en el tiempo"); fig.tight_layout()
fig.savefig("figs/densidades.png", dpi=130); plt.close(fig)

# 3. Longitud de correlación contra M
L = 300; Ms = np.array([1e-5, 2e-5, 4e-5, 8e-5, 1.5e-4, 3e-4]); nrep = 4
ell = np.array([[corr_length(run(L, M, 100 + k, t_max=600)["grid"]) for k in range(nrep)] for M in Ms]) / L
m, e = ell.mean(1), ell.std(1, ddof=1) / np.sqrt(nrep)
p = np.polyfit(np.log(Ms[1:]), np.log(m[1:]), 1)
np.savetxt("data/corr.csv", np.c_[Ms, m, e], header="M ell/L err", fmt="%.5g")
fig, a = plt.subplots(figsize=(6, 4.5))
a.errorbar(Ms, m, e, fmt="o", capsize=3, label="simulación (L = 300, t = 600)")
a.plot(Ms, np.exp(p[1]) * Ms ** p[0], "--", label=f"ajuste: pendiente {p[0]:.2f}")
a.plot(Ms, m[2] * (Ms / Ms[2]) ** 0.5, ":", color="gray", label="pendiente 0,5 (√M)")
a.set_xscale("log"); a.set_yscale("log"); a.set_xlabel("movilidad M"); a.set_ylabel("longitud de correlación ℓ / L")
a.legend(); fig.tight_layout(); fig.savefig("figs/correlacion.png", dpi=130)
print("pendiente", p[0]); print(np.c_[Ms, m, e])

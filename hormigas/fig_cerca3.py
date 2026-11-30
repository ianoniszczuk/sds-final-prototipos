"""Figura del barrido principal del motor v2 (datos/cerca3.json)."""
import json
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

out = json.load(open("datos/cerca3.json"))
plt.rcParams.update({"font.size": 11, "axes.grid": True, "grid.alpha": 0.3, "axes.spines.top": False, "axes.spines.right": False})
CASOS = [("una", 1.0, "gray", "una sola fuente (control)"), ("dos", 2.0, "C2", "q₂/q₁ = 2"),
         ("dos", 4.0, "C0", "q₂/q₁ = 4"), ("dos", 8.0, "C4", "q₂/q₁ = 8")]
fig, axs = plt.subplots(1, 3, figsize=(15, 4.4))
for caso, q2, col, lab in CASOS:
    sel = [o for o in out if o["caso"] == caso and o["q2"] == q2]
    ps = sorted({o["p"] for o in sel})
    x = np.array(ps) + 0.002                         # corrimiento para el eje log
    for ax, campo in zip(axs[:2], ("R", "phi")):
        if campo == "phi" and caso == "una":
            continue
        v = np.array([[o[campo] for o in sel if o["p"] == p] for p in ps])
        m, e = v.mean(1), v.std(1, ddof=1) / np.sqrt(v.shape[1])
        if campo == "R":
            e, m = e / m[0], m / m[0]
        ax.errorbar(x, m, e, marker="o", ms=4, capsize=2, color=col, label=lab)
        if campo == "phi":
            ax.scatter(np.repeat(x, v.shape[1]), v.ravel(), s=9, color=col, alpha=0.35)
axs[0].axhline(1, color="k", lw=0.8)
axs[0].set_ylabel("R(p) / R(0)   (comida por minuto, últimos 10 de 60 min)")
axs[1].set_ylabel("Φ (fracción de entregas desde la fuente 2)")
for ax in axs[:2]:
    ax.set_xscale("log"); ax.set_xticks([0.002, 0.007, 0.012, 0.022, 0.052, 0.102, 0.302])
    ax.set_xticklabels(["0", "0,005", "0,01", "0,02", "0,05", "0,1", "0,3"], fontsize=8)
    ax.set_xlabel("probabilidad p de salir como exploradora")
axs[0].legend(fontsize=9)
# evolución temporal, q2 = 8
ax = axs[2]
for p, col in ((0.0, "k"), (0.02, "C3"), (0.1, "C1"), (0.3, "C8")):
    sel = [o for o in out if o["caso"] == "dos" and o["q2"] == 8.0 and o["p"] == p]
    for o in sel:
        pm = np.array(o["por_min"], float)
        R = np.convolve(pm[:, 0] + 8 * pm[:, 1], np.ones(3) / 3, mode="same")
        ax.plot(np.arange(len(R))[1:-1], R[1:-1], color=col, alpha=0.6, lw=1, label=f"p = {p:g}" if o is sel[0] else None)
ax.axvline(8, color="gray", ls=":"); ax.text(8.5, 50, "aparece F2", fontsize=8, color="gray")
ax.set_xlabel("t (min)"); ax.set_ylabel("comida por minuto, q₂/q₁ = 8 (4 semillas por p)"); ax.legend(fontsize=9)
fig.suptitle("Motor v2 (reglas de AntSimulator): d₁ = 1,5 m, d₂ = 3 m, N = 300, la fuente 2 aparece a los 8 min")
fig.tight_layout(); fig.savefig("figuras/fig8_v2_recoleccion.png", dpi=140)

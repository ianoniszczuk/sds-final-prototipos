"""Foto del campo de feromona antes y después de la mudanza."""
import numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from hormigas import Params, simular
P = Params(q2=12, ruido_en="salida", modo="p", ruido=0.3, t_on2=4000, T=16000, seed=1)
r = simular(P, snapshot_at={3900, 15900})
fig, axs = plt.subplots(1, 2, figsize=(10, 5))
for ax, t, tit in zip(axs, (3900, 15900), ("t = 3900: solo existe la fuente pobre", "t = 15900: la colonia se mudó a la rica")):
    c, pos, carga = r["snaps"][t]
    ax.imshow(np.log1p(c), origin="lower", cmap="magma", extent=(0, P.L, 0, P.L))
    ax.scatter(pos[:, 0], pos[:, 1], s=3, c=np.where(carga > 0, "lime", "cyan"))
    ax.add_patch(plt.Circle(r["nest"], P.r_h, fc="none", ec="w"))
    for i, col in ((0, "orange"), (1, "red")):
        if i == 0 or t > P.t_on2:
            ax.add_patch(plt.Circle(r["src"][i], P.r_f, fc="none", ec=col, lw=2))
    ax.set_title(tit, fontsize=10); ax.set_xticks([]); ax.set_yticks([])
fig.suptitle("Feromona (log) y hormigas — q₂/q₁ = 12, def. 2, p = 0,3 al salir. Naranja: fuente pobre; rojo: rica")
fig.tight_layout(); fig.savefig("figuras/fig4_foto.png", dpi=130)

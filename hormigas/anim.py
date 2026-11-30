"""Animaciones de los casos clave (mp4) + una tira de cuadros para revisar.

Izquierda: feromona (log) y hormigas. Derecha: Φ(t) y R(t) hasta ese instante.
"""
import sys
from multiprocessing import Pool
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, FFMpegWriter
from hormigas import Params, simular

CADA, T, T0 = 50, 14000, 4000
BASE = dict(t_on2=T0, T=T, bin=CADA, ruido_en="salida", modo="p")
CASOS = {
    "A_atrapada_p0": (Params(q2=12, ruido=0.0, seed=1, **BASE),
                      "Regla del máximo, q₂/q₁ = 12, p = 0: queda atrapada"),
    "B_mudanza_p030": (Params(q2=12, ruido=0.3, seed=1, **BASE),
                       "Regla del máximo, q₂/q₁ = 12, p = 0,3: se muda"),
    "C_desorden_p080": (Params(q2=12, ruido=0.8, seed=1, **BASE),
                        "Regla del máximo, q₂/q₁ = 12, p = 0,8: demasiado ruido"),
    "D_proporcional_p005": (Params(q2=6, ruido=0.05, eleccion="prop", seed=1, **BASE),
                            "Regla proporcional, q₂/q₁ = 6, p = 0,05: se muda con poco ruido"),
}
COL = np.array(["#35d0ff", "#ffa200", "#ff3b3b"])   # busca, vuelve de F1, vuelve de F2


def hacer(nombre):
    P, titulo = CASOS[nombre]
    ts = list(range(0, T, CADA))
    r = simular(P, snapshot_at=set(ts))
    ent = r["ent"]
    w = 8                                            # suavizado: 8 ventanas = 400 pasos
    k = np.ones(w) / w
    tot = np.convolve(ent.sum(1), k, mode="same")
    phi = np.convolve(ent[:, 1], k, mode="same") / np.maximum(tot, 1e-9)
    R = np.convolve(ent @ r["q"], k, mode="same") / CADA
    tt = np.array(ts) + CADA / 2
    vmax = np.log1p(max(s[0].max() for s in r["snaps"].values()))

    fig = plt.figure(figsize=(11, 5.6))
    gs = fig.add_gridspec(2, 2, width_ratios=[1.25, 1], hspace=0.12, wspace=0.18)
    ax = fig.add_subplot(gs[:, 0]); a1 = fig.add_subplot(gs[0, 1]); a2 = fig.add_subplot(gs[1, 1], sharex=a1)
    im = ax.imshow(np.zeros((int(P.L), int(P.L))), origin="lower", cmap="magma",
                   extent=(0, P.L, 0, P.L), vmin=0, vmax=vmax)
    sc = ax.scatter([], [], s=5)
    ax.add_patch(plt.Circle(r["nest"], P.r_h, fc="none", ec="w", lw=1.5))
    ax.add_patch(plt.Circle(r["src"][0], P.r_f, fc="none", ec=COL[1], lw=2))
    c2 = plt.Circle(r["src"][1], P.r_f, fc="none", ec="gray", lw=1.5, ls=":")
    ax.add_patch(c2)
    ax.text(r["src"][0][0], r["src"][0][1] - 6, "F1 pobre", color=COL[1], ha="center", fontsize=8)
    tx2 = ax.text(r["src"][1][0] + 5, r["src"][1][1], "F2 rica (todavía no existe)", color="gray", va="center", fontsize=8)
    ax.set_xticks([]); ax.set_yticks([])
    reloj = ax.set_title("")
    l1, = a1.plot([], [], color=COL[2]); l2, = a2.plot([], [], color="k")
    for a in (a1, a2):
        a.axvline(T0, color="gray", ls=":"); a.set_xlim(0, T); a.grid(alpha=0.3)
    a1.set_ylim(-0.03, 1.03); a1.set_ylabel("Φ (entregas desde la rica)")
    a2.set_ylim(0, 1.1 * R.max()); a2.set_ylabel("R (comida / paso)"); a2.set_xlabel("t (pasos)")
    a1.text(T0 + 150, 0.5, "aparece F2", color="gray", fontsize=8)
    plt.setp(a1.get_xticklabels(), visible=False)
    fig.suptitle(titulo, fontsize=12)
    fig.text(0.07, 0.03, "celeste: busca · naranja: vuelve de F1 · rojo: vuelve de F2 · círculo blanco: hormiguero",
             fontsize=8, color="0.3")

    def cuadro(i):
        c, pos, carga = r["snaps"][ts[i]]
        im.set_data(np.log1p(c))
        sc.set_offsets(pos); sc.set_color(COL[carga])
        if ts[i] >= T0:
            c2.set_edgecolor(COL[2]); c2.set_linestyle("-"); c2.set_linewidth(2)
            tx2.set_text("F2 rica"); tx2.set_color(COL[2])
        else:
            c2.set_edgecolor("gray"); c2.set_linestyle(":"); c2.set_linewidth(1.5)
            tx2.set_text("F2 rica (todavía no existe)"); tx2.set_color("gray")
        reloj.set_text(f"t = {ts[i]}")
        j = max(min(i + 1, len(ts) - w // 2), 0)     # no dibujar el borde del suavizado
        l1.set_data(tt[:j], phi[:j]); l2.set_data(tt[:j], R[:j])
        return im, sc

    anim = FuncAnimation(fig, cuadro, frames=len(ts), blit=False)
    anim.save(f"animaciones/{nombre}.mp4", writer=FFMpegWriter(fps=20, bitrate=1800,
              extra_args=["-pix_fmt", "yuv420p"]), dpi=110)
    # tira de 4 cuadros para revisar sin abrir el video
    from PIL import Image
    import io
    ims = []
    for t in (T0 - CADA, T0 + 1000, T0 + 4000, T - CADA):
        cuadro(ts.index(t)); b = io.BytesIO(); fig.savefig(b, dpi=70); ims.append(Image.open(b))
    wd, hg = ims[0].size
    tira = Image.new("RGB", (2 * wd, 2 * hg), "white")
    for j, im_ in enumerate(ims):
        tira.paste(im_, ((j % 2) * wd, (j // 2) * hg))
    tira.save(f"animaciones/{nombre}_tira.png")
    plt.close(fig)
    fin = slice(-40, None)
    return nombre, float(ent[fin, 1].sum() / max(ent[fin].sum(), 1)), float((ent[fin] @ r["q"]).sum() / (40 * CADA))


if __name__ == "__main__":
    nombres = sys.argv[1:] or list(CASOS)
    with Pool(4) as pool:
        for n, ph, R in pool.map(hacer, nombres):
            print(f"{n}: Phi final = {ph:.2f}, R final = {R:.2f}")

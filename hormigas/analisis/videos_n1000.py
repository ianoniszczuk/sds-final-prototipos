"""Animaciones del régimen N = 1000 con salida al azar del hormiguero (barrido_n1000).

Uso:
  python analisis/videos_n1000.py generales [caso ...]   # vista completa del recinto, 60x
  python analisis/videos_n1000.py lupa                   # tramo lento (4x) con una hormiga seguida

Los videos van a presentacion/videos/ con prefijo n1000_ y los fotogramas a presentacion/figuras/.
Las corridas son nuevas, de 1200 s, con los mismos parámetros fijos que el barrido.
"""
import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comun import OUT, RAIZ, correr, leer_estatico, leer_feromonas
from animar import AZUL, ROJO

PY = sys.executable
PPT = os.path.join(RAIZ, "presentacion")
T_VIDEO = 1200
FOTOGRAMA = 1100
REGIMEN = dict(n=1000, salida_con_comida="azar")

CASOS = {
    "n1000_una_fuente": dict(disposicion="U", q2=1, pe=0.02, semilla=1),
    "n1000_A_q4_pe0": dict(disposicion="A", q2=4, pe=0.0, semilla=1),
    "n1000_A_q4_pe0.02": dict(disposicion="A", q2=4, pe=0.02, semilla=1),
    "n1000_A_q4_pe0.3": dict(disposicion="A", q2=4, pe=0.3, semilla=1),
    "n1000_B_q4_pe0.02": dict(disposicion="B", q2=4, pe=0.02, semilla=1),
    "n1000_A_q1_pe0.02": dict(disposicion="A", q2=1, pe=0.02, semilla=1),
    "n1000_A_q64_pe0.02": dict(disposicion="A", q2=64, pe=0.02, semilla=1),
}


def general(item):
    nombre, prm = item
    carpeta = f"videos/{nombre}"
    correr(carpeta, **prm, **REGIMEN, t_sim=T_VIDEO, dt2=2, dt_feromonas=10)
    d = os.path.join(OUT, carpeta)
    mp4 = os.path.join(PPT, "videos", nombre + ".mp4")
    subprocess.run([PY, os.path.join(RAIZ, "analisis", "animar.py"), d, mp4, "--fps", "30"], check=True)
    fotos = os.path.join(d, "fotos")
    subprocess.run([PY, os.path.join(RAIZ, "analisis", "animar.py"), d, fotos, "--foto", str(FOTOGRAMA)],
                   check=True)
    shutil.copy2(os.path.join(fotos, f"t{FOTOGRAMA:05d}.png"), os.path.join(PPT, "figuras", f"foto_{nombre}.png"))
    os.remove(os.path.join(d, "feromonas.txt"))   # ~1 GB por corrida; el video ya está hecho
    return nombre


# ---------------------------------------------------------------------------------------------
# Lupa: tramo corto, lento, con una hormiga seguida
# ---------------------------------------------------------------------------------------------

def estados_en_ventana(d, desde, hasta):
    """Lee estados.txt sin cargarlo entero. Devuelve (tiempos, arreglo T×N×6)."""
    ts, cuadros = [], []
    with open(os.path.join(d, "estados.txt")) as f:
        while True:
            cab = f.readline()
            if not cab:
                break
            t, n = cab.split()
            t, n = float(t), int(n)
            if t > hasta + 1e-9:
                break
            if t < desde - 1e-9:
                for _ in range(n):
                    f.readline()
                continue
            a = np.empty((n, 6))
            for i in range(n):
                x, y, th, e, m, c = f.readline().split()
                a[i] = (float(x), float(y), float(th), 1.0 if e == "e" else 0.0, float(m), float(c))
            ts.append(t)
            cuadros.append(a)
    return np.array(ts), np.array(cuadros)


def elegir_hormiga(cuadros):
    """Una explotadora que en la ventana sale del hormiguero, carga y entrega: la que más ciclos hace."""
    carga = cuadros[:, :, 5]
    cambios = (np.diff(carga, axis=0) != 0).sum(axis=0)
    cambios[cuadros[0, :, 3] == 1] = 0
    return int(np.argmax(cambios))


def lupa(nombre="n1000_A_q4_pe0.02", desde=1000.0, hasta=1090.0, fps=20,
         ventana=(-0.45, 1.95, -0.45, 1.95)):
    prm = CASOS[nombre]
    carpeta = f"videos/{nombre}_lupa"
    correr(carpeta, **prm, **REGIMEN, t_sim=T_VIDEO, dt2=0.2, dt_feromonas=5)
    d = os.path.join(OUT, carpeta)
    p = leer_estatico(d)
    lam, rv = p["lambda"], p["radio_vision"] / 100
    ts, cuadros = estados_en_ventana(d, desde, hasta)
    seguida = elegir_hormiga(cuadros)
    x0, x1, y0, y1 = ventana
    bins = (int((y1 - y0) / 0.02), int((x1 - x0) / 0.02))

    def mapa(marcas, tipo, t):
        m = marcas[marcas[:, 0] == tipo]
        inten = m[:, 3] * np.exp(-lam * (t - m[:, 4]))
        h, _, _ = np.histogram2d(m[:, 2] / 100, m[:, 1] / 100, bins=bins, range=[[y0, y1], [x0, x1]],
                                 weights=inten)
        return np.log10(1 + 1000 * h)

    fer = leer_feromonas(d)
    t_fer, marcas = next(fer)
    sig = next(fer, (None, None))

    import imageio_ffmpeg
    fig, ax = plt.subplots(figsize=(8.4, 8.4), dpi=100)
    fig.subplots_adjust(0.1, 0.08, 0.98, 0.98)
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)
    ax.set_aspect("equal")
    ax.set_xlabel("Posición x (m)", fontsize=16)
    ax.set_ylabel("Posición y (m)", fontsize=16)
    ax.tick_params(labelsize=14)
    ext = [x0, x1, y0, y1]
    im_r = ax.imshow(np.zeros(bins), origin="lower", extent=ext, cmap=AZUL, vmin=0, vmax=4, zorder=1,
                     interpolation="nearest")
    im_f = ax.imshow(np.zeros(bins), origin="lower", extent=ext, cmap=ROJO, vmin=0, vmax=4, zorder=2,
                     interpolation="nearest")
    # Hormiguero y fuentes con su radio de llegada (8 cm), a escala
    ax.add_patch(plt.Circle((0, 0), rv, fc="peru", ec="k", lw=1.5, alpha=0.85, zorder=3))
    ax.annotate("hormiguero", (0, 0), xytext=(-12, -30), textcoords="offset points", fontsize=13, zorder=7)
    for k, (fx, fy, q) in enumerate(p["fuentes"]):
        ax.add_patch(plt.Circle((fx / 100, fy / 100), rv, fc="limegreen", ec="k", lw=1.5, alpha=0.85, zorder=3))
        ax.annotate(f"$F_{k + 1}$, q = {q:g}", (fx / 100, fy / 100), xytext=(12, 12), textcoords="offset points",
                    fontsize=14, zorder=7)
    sc_busca = ax.scatter([], [], s=16, c="k", zorder=4, linewidths=0)
    sc_carga = ax.scatter([], [], s=20, c="darkviolet", zorder=4, linewidths=0)
    sc_expl = ax.scatter([], [], s=24, c="darkorange", zorder=4, linewidths=0)
    estela, = ax.plot([], [], color="gold", lw=2.5, zorder=5)
    sc_seg = ax.scatter([], [], s=150, facecolors="none", edgecolors="gold", linewidths=2.5, zorder=6)
    reloj = ax.text(0.02, 0.97, "", transform=ax.transAxes, fontsize=15, va="top",
                    bbox=dict(fc="white", ec="none", alpha=0.85), zorder=8)
    ax.plot([1.35, 1.85], [-0.3, -0.3], color="k", lw=3, zorder=8)
    ax.text(1.6, -0.27, "50 cm", ha="center", fontsize=13, zorder=8)
    ax.legend(handles=[
        Line2D([], [], marker="o", ls="", color="k", ms=6, label="busca comida (explotadora)"),
        Line2D([], [], marker="o", ls="", color="darkorange", ms=7, label="busca comida (exploradora)"),
        Line2D([], [], marker="o", ls="", color="darkviolet", ms=6, label="vuelve con comida"),
        Line2D([], [], marker="s", ls="", color=(0.2, 0.45, 0.85), ms=9, label="feromona R (retorno)"),
        Line2D([], [], marker="s", ls="", color=(0.85, 0.1, 0.1), ms=9, label="feromona φ (fuente)"),
        Line2D([], [], marker="o", ls="", mfc="none", mec="gold", mew=2.5, ms=11, label="hormiga seguida"),
    ], loc="upper right", fontsize=11.5, framealpha=0.9)
    fig.canvas.draw()
    w, h = fig.canvas.get_width_height()
    mp4 = os.path.join(PPT, "videos", nombre + "_lupa.mp4")
    escritor = imageio_ffmpeg.write_frames(mp4, (w, h), fps=fps, quality=7, macro_block_size=2)
    escritor.send(None)
    cola = int(12 / (ts[1] - ts[0]))   # estela de 12 s
    for k, t in enumerate(ts):
        while sig[0] is not None and sig[0] <= t + 1e-9:
            t_fer, marcas = sig
            sig = next(fer, (None, None))
        est = cuadros[k]
        im_r.set_data(mapa(marcas, 0, t))
        im_f.set_data(mapa(marcas, 1, t))
        con = est[:, 5] > 0
        expl = (est[:, 3] == 1) & ~con
        busca = ~con & ~expl
        sc_busca.set_offsets(est[busca, :2] / 100)
        sc_carga.set_offsets(est[con, :2] / 100)
        sc_expl.set_offsets(est[expl, :2] / 100)
        tramo = cuadros[max(0, k - cola):k + 1, seguida, :2] / 100
        estela.set_data(tramo[:, 0], tramo[:, 1])
        sc_seg.set_offsets(est[seguida, :2] / 100)
        reloj.set_text(f"t = {t:6.1f} s   (video a {fps * (ts[1] - ts[0]):.0f}x)")
        fig.canvas.draw()
        escritor.send(np.asarray(fig.canvas.buffer_rgba())[:, :, :3].copy())
        if k == len(ts) // 2:
            fig.savefig(os.path.join(PPT, "figuras", f"foto_{nombre}_lupa.png"))
    escritor.close()
    plt.close(fig)
    os.remove(os.path.join(d, "feromonas.txt"))
    os.remove(os.path.join(d, "estados.txt"))
    return mp4


if __name__ == "__main__":
    que = sys.argv[1] if len(sys.argv) > 1 else "generales"
    os.makedirs(os.path.join(PPT, "figuras"), exist_ok=True)
    os.makedirs(os.path.join(PPT, "videos"), exist_ok=True)
    if que == "lupa":
        print("listo", lupa())
    else:
        elegidos = sys.argv[2:] or list(CASOS)
        with ThreadPoolExecutor(2) as ex:
            for n in ex.map(general, [(n, CASOS[n]) for n in elegidos]):
                print("listo", n)

"""Animación de una corrida: hormigas, fuentes, hormiguero y los dos tipos de feromona.

Uso:
  python analisis/animar.py CARPETA_CORRIDA SALIDA.mp4 [--fps 20] [--desde 0] [--hasta T] [--cada N] [--foto t1,t2,...]

La corrida tiene que tener estados cada 1 s (--dt2 1) y feromonas (--dt-feromonas). La
intensidad de cada marca en el instante del cuadro se recalcula con su t0:
I/I0 = q·e^(−λ(t − t0)). Los mapas de feromona son la suma de esas intensidades en celdas de
2 cm, en escala logarítmica.
"""
import argparse
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comun import leer_estados, leer_estatico, leer_feromonas

AZUL = LinearSegmentedColormap.from_list("r", [(1, 1, 1, 0), (0.2, 0.45, 0.85, 1)])
ROJO = LinearSegmentedColormap.from_list("f", [(1, 1, 1, 0), (0.85, 0.1, 0.1, 1)])


def mapa(marcas, tipo, t, lam, lado, bins):
    m = marcas[marcas[:, 0] == tipo]
    if len(m) == 0:
        return np.zeros((bins, bins))
    inten = m[:, 3] * np.exp(-lam * (t - m[:, 4]))
    h, _, _ = np.histogram2d(m[:, 2], m[:, 1], bins=bins, range=[[-lado / 2, lado / 2]] * 2, weights=inten)
    return np.log10(1 + 1000 * h)   # 0 donde no hay nada; ~3 para una marca recién puesta


def preparar_figura(p):
    lado = p["lado"]
    fig, ax = plt.subplots(figsize=(7.2, 7.2), dpi=110)
    fig.subplots_adjust(0.11, 0.09, 0.98, 0.98)
    ax.set_xlim(-lado / 2 / 100, lado / 2 / 100)
    ax.set_ylim(-lado / 2 / 100, lado / 2 / 100)
    ax.set_aspect("equal")
    ax.set_xlabel("Posición x (m)", fontsize=16)
    ax.set_ylabel("Posición y (m)", fontsize=16)
    ax.tick_params(labelsize=14)
    return fig, ax


def dibujar(ax, p, t, est, marcas, bins=250):
    lado, lam = p["lado"], p["lambda"]
    ext = [-lado / 200, lado / 200, -lado / 200, lado / 200]
    artistas = []
    if marcas is not None:
        artistas.append(ax.imshow(mapa(marcas, 0, t, lam, lado, bins), origin="lower", extent=ext, cmap=AZUL,
                                  vmin=0, vmax=4, interpolation="nearest", zorder=1))
        artistas.append(ax.imshow(mapa(marcas, 1, t, lam, lado, bins), origin="lower", extent=ext, cmap=ROJO,
                                  vmin=0, vmax=4, interpolation="nearest", zorder=2))
    artistas.append(ax.scatter([0], [0], s=260, marker="o", c="saddlebrown", edgecolors="k", zorder=5))
    for k, (fx, fy, q) in enumerate(p["fuentes"]):
        artistas.append(ax.scatter([fx / 100], [fy / 100], s=120 + 60 * np.log2(q), marker="s", c="forestgreen",
                                   edgecolors="k", zorder=5))
        artistas.append(ax.annotate(f"$F_{k + 1}$  q = {q:g}", (fx / 100, fy / 100), xytext=(8, 8),
                                    textcoords="offset points", fontsize=14, zorder=6))
    exp = est[:, 3] == 1
    artistas.append(ax.scatter(est[~exp, 0] / 100, est[~exp, 1] / 100, s=7, c="k", zorder=4, linewidths=0))
    artistas.append(ax.scatter(est[exp, 0] / 100, est[exp, 1] / 100, s=14, c="darkorange", zorder=4,
                               linewidths=0))
    artistas.append(ax.text(0.02, 0.97, f"t = {t:.0f} s", transform=ax.transAxes, fontsize=16, va="top",
                            bbox=dict(fc="white", ec="none", alpha=0.8), zorder=7))
    return artistas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("corrida")
    ap.add_argument("salida")
    ap.add_argument("--fps", type=int, default=20)
    ap.add_argument("--desde", type=float, default=0)
    ap.add_argument("--hasta", type=float, default=np.inf)
    ap.add_argument("--foto", default="", help="instantes para fotogramas PNG en vez de video")
    ap.add_argument("--cada", type=int, default=1, help="usar uno de cada N estados (video más rápido)")
    a = ap.parse_args()
    p = leer_estatico(a.corrida)
    estados = [(t, e) for t, e in leer_estados(a.corrida) if a.desde <= t <= a.hasta][::a.cada]
    fer = leer_feromonas(a.corrida)
    t_fer, marcas = next(fer, (None, None))
    sig = next(fer, (None, None))

    fotos = [float(x) for x in a.foto.split(",") if x]
    if fotos:
        os.makedirs(a.salida, exist_ok=True)
    escritor = None
    if not fotos:
        import imageio_ffmpeg
        fig, ax = preparar_figura(p)
        fig.canvas.draw()
        w, h = fig.canvas.get_width_height()
        escritor = imageio_ffmpeg.write_frames(a.salida, (w, h), fps=a.fps, quality=7, macro_block_size=2)
        escritor.send(None)
        plt.close(fig)
    for t, est in estados:
        while sig[0] is not None and sig[0] <= t + 1e-9:
            t_fer, marcas = sig
            sig = next(fer, (None, None))
        if fotos and not any(abs(t - f) < 0.5 for f in fotos):
            continue
        fig, ax = preparar_figura(p)
        dibujar(ax, p, t, est, marcas)
        if fotos:
            fig.savefig(os.path.join(a.salida, f"t{t:05.0f}.png"))
        else:
            fig.canvas.draw()
            escritor.send(np.asarray(fig.canvas.buffer_rgba())[:, :, :3].copy())
        plt.close(fig)
    if escritor:
        escritor.close()


if __name__ == "__main__":
    main()

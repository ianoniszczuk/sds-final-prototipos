"""Vista parcial de un barrido en curso: usa solo las corridas ya terminadas.

Uso: python analisis/parcial.py [CARPETA]      (por defecto barrido_n1000)

Recalcula la tabla out/analisis/<CARPETA>.csv y dibuja out/analisis/parcial_<CARPETA>.png:
caudal Q y fracción de entregas de F2 contra Pe, una curva por q2, para A y B. Cada punto es
la media de las semillas terminadas hasta ahora (barra: desvío entre semillas si hay más de una).
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import barrido
from _comun import OUT


def main(carpeta):
    barrido.CARPETA = carpeta
    barrido.tabla()
    t = barrido.leer_tabla()
    q2s = sorted(set(t["q2"][t["disposicion"] != "U"]))
    pes = sorted(set(t["pe"]))
    xs = np.arange(len(pes))
    colores = plt.cm.viridis(np.linspace(0, 1, len(q2s)))
    fig, ejes = plt.subplots(2, 2, figsize=(15, 10), sharex=True)
    total = 0
    for j, disp in enumerate(["A", "B"]):
        for q2, color in zip(q2s, colores):
            mq, sq, mf, sf, nn = [], [], [], [], []
            for pe in pes:
                m = (t["disposicion"] == disp) & (t["q2"] == q2) & (t["pe"] == pe)
                q = t["Q"][m]
                f = t["entregas_f2"][m] / np.maximum(t["entregas_f1"][m] + t["entregas_f2"][m], 1)
                nn.append(len(q))
                mq.append(q.mean() if len(q) else np.nan)
                sq.append(q.std(ddof=1) if len(q) > 1 else 0)
                mf.append(f.mean() if len(q) else np.nan)
                sf.append(f.std(ddof=1) if len(q) > 1 else 0)
            total += sum(nn)
            ejes[0, j].errorbar(xs, mq, yerr=sq, marker="o", capsize=3, color=color, label=f"$q_2$ = {q2:g}")
            ejes[1, j].errorbar(xs, mf, yerr=sf, marker="o", capsize=3, color=color)
        m = t["disposicion"] == "U"
        mu = [t["Q"][m & (t["pe"] == pe)].mean() if (m & (t["pe"] == pe)).any() else np.nan for pe in pes]
        ejes[0, j].plot(xs, mu, "s--", color="0.4", label="una fuente")
        ejes[0, j].set_yscale("log")
        ejes[0, j].set_title(f"Disposición {disp} ({'90°' if disp == 'A' else '180°'})")
        ejes[1, j].set_ylim(-0.05, 1.05)
        ejes[1, j].set_xticks(xs)
        ejes[1, j].set_xticklabels([f"{pe:g}".replace(".", ",") for pe in pes])
        ejes[1, j].set_xlabel("Probabilidad de explorar $P_e$")
    ejes[0, 0].set_ylabel("Caudal Q (s$^{-1}$)")
    ejes[1, 0].set_ylabel("Entregas de $F_2$ (fracción)")
    ejes[0, 1].legend(fontsize=9, ncol=2)
    fig.suptitle(f"Parcial de {carpeta}: {len(t)} corridas terminadas")
    fig.tight_layout()
    destino = os.path.join(OUT, "analisis", f"parcial_{carpeta}.png")
    fig.savefig(destino, dpi=110)
    print(destino)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "barrido_n1000")

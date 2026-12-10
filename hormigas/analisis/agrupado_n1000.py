"""Curva Q(Pe) agrupando todos los q2 del barrido N = 1000 (datos/defensa_n1000/barrido_n1000.csv).

Uso: python analisis/agrupado_n1000.py      # escribe datos/defensa_n1000/agrupado.txt

Cada corrida se divide por la media de su grupo (disposición, q2) sobre todos los Pe, así las
curvas de distinto q2 se pueden promediar. Con 70 corridas por Pe y disposición (140 juntando A
y B) el error estándar baja a un 2-3 %, contra el 8 % de un punto suelto de 10 semillas.
También compara la fracción de entregas de F2 entre A y B para cada q2 (80 corridas por punto).
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comun import PES_BARRIDO, RAIZ

DATOS = os.path.join(RAIZ, "datos", "defensa_n1000")


def main():
    t = np.genfromtxt(os.path.join(DATOS, "barrido_n1000.csv"), delimiter=",", names=True, dtype=None, encoding=None)
    rel = np.full(len(t), np.nan)
    for disp in ("A", "B"):
        for q2 in np.unique(t["q2"]):
            m = (t["disposicion"] == disp) & (t["q2"] == q2)
            rel[m] = t["Q"][m] / t["Q"][m].mean()
    lineas = ["# Q relativo a la media de su grupo (disposición, q2); media ± error estándar; n corridas",
              "pe A dA B dB AB dAB n_AB entregas_AB abandonos_AB"]
    for pe in PES_BARRIDO:
        fila = [f"{pe:g}"]
        for disps in (("A",), ("B",), ("A", "B")):
            m = np.isin(t["disposicion"], disps) & np.isclose(t["pe"], pe)
            fila += [f"{rel[m].mean():.3f}", f"{rel[m].std(ddof=1) / np.sqrt(m.sum()):.3f}"]
        fila += [str(m.sum()), f"{(t['entregas_f1'][m] + t['entregas_f2'][m]).mean():.0f}",
                 f"{t['abandonos'][m].mean():.0f}"]
        lineas.append(" ".join(fila))
    lineas += ["", "# Fracción de entregas de F2 por q2, juntando todos los Pe; media ± error estándar (80 corridas)",
               "q2 A dA B dB proporcional"]
    for q2 in np.unique(t["q2"]):
        fila = [f"{q2:g}"]
        for disp in ("A", "B"):
            m = (t["disposicion"] == disp) & (t["q2"] == q2)
            f = t["entregas_f2"][m] / (t["entregas_f1"][m] + t["entregas_f2"][m])
            fila += [f"{f.mean():.3f}", f"{f.std(ddof=1) / np.sqrt(m.sum()):.3f}"]
        fila.append(f"{q2 / (1 + q2):.3f}")
        lineas.append(" ".join(fila))
    u = t[t["disposicion"] == "U"]
    dos = t[(t["disposicion"] != "U") & (t["q2"] == 1)]
    lineas += ["", "# Una fuente contra dos fuentes iguales (q2 = 1), todos los Pe",
               f"Q una fuente: {u['Q'].mean():.2f} ± {u['Q'].std(ddof=1) / np.sqrt(len(u)):.2f} ({len(u)} corridas)",
               f"Q dos fuentes q2=1: {dos['Q'].mean():.2f} ± {dos['Q'].std(ddof=1) / np.sqrt(len(dos)):.2f} ({len(dos)} corridas)"]
    texto = "\n".join(lineas) + "\n"
    with open(os.path.join(DATOS, "agrupado.txt"), "w") as f:
        f.write(texto)
    print(texto)


if __name__ == "__main__":
    main()

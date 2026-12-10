"""Copia las figuras a presentacion/figuras y escribe presentacion/numeros.tex.

Uso: python analisis/figuras_ppt.py

numeros.tex define los números que citan la presentación y la guía, todos sacados de
out/analisis/barrido.csv: así un número de las diapositivas siempre coincide con la tabla.
"""
import os
import shutil
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comun import OUT, PES, Q2S, RAIZ, T_SIM, T_TRANSITORIO, leer_eventos, nombre, viajes

from figuras import FIG, UMBRAL, agrupar, conteo_estados, estado, optimos, tabla

PPT = os.path.join(RAIZ, "presentacion")


def coma(x, dec=1):
    return f"{x:.{dec}f}".replace(".", "{,}")


def pe_tex(p):
    return f"{p:g}".replace(".", "{,}")


def exito_salidas(disp, q2, pes, semillas=range(1, 11), t_ini=1200, t_fin=2200):
    """Fracción de las salidas que llegan a una fuente, para explotadoras (0) y exploradoras (1)."""
    res = {}
    for pe in pes:
        sal, ok = np.zeros(2), np.zeros(2)
        for s in semillas:
            ev = leer_eventos(os.path.join(OUT, "barrido", nombre(disp, q2, pe, s)))
            S = ev[(ev["tipo"] == "S") & (ev["t"] >= t_ini) & (ev["t"] < t_fin)]
            v = viajes(ev)
            ida = v[(v["tramo"] == 0) & (v["t0"] >= t_ini) & (v["t0"] < t_fin)]
            for k in (0, 1):
                sal[k] += np.sum(S["dato"] == k)
                ok[k] += np.sum(ida["exploradora"] == k)
        res[pe] = ok / sal
        print(f"# éxito {disp} q2={q2} Pe={pe}: explotadoras {res[pe][0]:.3f}, exploradoras {res[pe][1]:.3f}")
    return res


def main():
    os.makedirs(os.path.join(PPT, "figuras"), exist_ok=True)
    for f in sorted(os.listdir(FIG)):
        if f.endswith(".png"):
            shutil.copy2(os.path.join(FIG, f), os.path.join(PPT, "figuras", f))

    t = tabla()
    n_min = min(int(np.sum((t["disposicion"] == d) & np.isclose(t["q2"], q) & np.isclose(t["pe"], p)))
                for d in ("A", "B") for q in Q2S for p in PES)
    lineas = [
        "% Generado por analisis/figuras_ppt.py a partir de out/analisis/barrido.csv. No editar a mano.",
        rf"\newcommand{{\realizaciones}}{{{n_min}}}",
        rf"\newcommand{{\ttrans}}{{{T_TRANSITORIO:.0f}}}",
        rf"\newcommand{{\tsim}}{{{T_SIM:.0f}}}",
    ]
    letras = "abcdefgh"
    for disp in ("A", "B"):
        for col, maximo, nom in (("Q", True, "Q"), ("tv", False, "Tv")):
            filas = []
            for k, (q2, pe, lo, hi) in enumerate(optimos(t, disp, col, maximo)):
                m, s, n = agrupar(t, disp, q2, col)
                j = PES.index(pe)
                rango = pe_tex(lo) if lo == hi else f"{pe_tex(lo)}--{pe_tex(hi)}"
                filas.append(f"{q2} & {pe_tex(pe)} & {rango} & {coma(m[j])} $\\pm$ {coma(s[j])} \\\\")
                lineas.append(rf"\newcommand{{\opt{nom}{disp}{letras[k]}}}{{{pe_tex(pe)}}}")
            lineas.append(rf"\newcommand{{\tablaOpt{nom}{disp}}}{{" + " ".join(filas) + "}")
    # control: Q de una fuente con el Pe más chico y el más grande
    m, s, _ = agrupar(t, "U", 1, "Q")
    lineas.append(rf"\newcommand{{\QUmin}}{{{coma(m[0])} \pm {coma(s[0])}}}")
    lineas.append(rf"\newcommand{{\QUmax}}{{{coma(m[-1])} \pm {coma(s[-1])}}}")
    m0, s0, _ = agrupar(t, "U", 1, "Q", [0.0])
    lineas.append(rf"\newcommand{{\QUcero}}{{{coma(m0[0])} \pm {coma(s0[0])}}}")
    # caída de Q entre el máximo y Pe = 0,3, para todas las curvas de A y B
    caidas = []
    for disp in ("A", "B"):
        for q2 in Q2S:
            m, _, _ = agrupar(t, disp, q2, "Q")
            caidas.append(m[-1] / np.nanmax(m))
    lineas.append(rf"\newcommand{{\caidaMin}}{{{round(100 * min(caidas))}}}")
    lineas.append(rf"\newcommand{{\caidaMax}}{{{round(100 * max(caidas))}}}")
    # sin exploradoras contra el óptimo, A y B con q2 = 16
    for disp in ("A", "B"):
        m0, s0, _ = agrupar(t, disp, 16, "Q", [0.0])
        m, s, _ = agrupar(t, disp, 16, "Q")
        k = int(np.nanargmax(m))
        lineas.append(rf"\newcommand{{\Qcero{disp}}}{{{coma(m0[0])} \pm {coma(s0[0])}}}")
        lineas.append(rf"\newcommand{{\Qopt{disp}}}{{{coma(m[k])} \pm {coma(s[k])}}}")
    # fracción de entregas de F2 con q2 = 64 y abandonos por hormiga en el estacionario
    fr = [agrupar(t, d, 64, "frac_f2", [0.0] + PES)[0] for d in ("A", "B")]
    lineas.append(rf"\newcommand{{\fracMin}}{{{round(100 * np.nanmin(fr))}}}")
    ab = {pe: agrupar(t, "A", 16, "abandonos", [pe])[0][0] for pe in (PES[0], PES[-1])}
    lineas.append(rf"\newcommand{{\abandMin}}{{{ab[PES[0]]:.0f}}}")
    lineas.append(rf"\newcommand{{\abandMax}}{{{ab[PES[-1]]:.0f}}}")
    # desvío relativo de Q entre realizaciones, en todos los puntos de A y B
    cv = np.concatenate([np.divide(*agrupar(t, d, q2, "Q", [0.0] + PES)[1::-1]) for d in ("A", "B") for q2 in Q2S])
    lineas.append(rf"\newcommand{{\cvMin}}{{{round(100 * np.nanmin(cv))}}}")
    lineas.append(rf"\newcommand{{\cvMax}}{{{round(100 * np.nanmax(cv))}}}")
    # éxito de una salida (llega a una fuente) según el tipo, A, q2 = 16, salidas en [1200, 2200] s
    exito = exito_salidas("A", 16, (0.01, 0.1, 0.3))
    exp = [e[1] for e in exito.values()]
    epl = [e[0] for e in exito.values()]
    lineas.append(rf"\newcommand{{\exitoExpMin}}{{{round(100 * min(exp))}}}")
    lineas.append(rf"\newcommand{{\exitoExpMax}}{{{round(100 * max(exp))}}}")
    lineas.append(rf"\newcommand{{\exitoEplMin}}{{{round(100 * min(epl))}}}")
    lineas.append(rf"\newcommand{{\exitoEplMax}}{{{round(100 * max(epl))}}}")
    # estados estacionarios: cantidad de realizaciones solo F1 / las dos / solo F2
    lineas.append(rf"\newcommand{{\umbral}}{{{round(100 * UMBRAL)}}}")
    lineas.append(rf"\newcommand{{\umbralAlto}}{{{round(100 * (1 - UMBRAL))}}}")
    nom_q = {1: "Uno", 64: "Sesenta"}
    nom_pe = {0.0: "Cero", PES[0]: "Min", PES[-1]: "Max"}
    for disp in ("A", "B"):
        for q2 in (1, 64):
            for pe in (0.0, PES[0], PES[-1]):
                c = conteo_estados(t, disp, q2, pe)
                lineas.append(rf"\newcommand{{\e{disp}q{nom_q[q2]}Pe{nom_pe[pe]}}}{{{c[0]}/{c[1]}/{c[2]}}}")
    # fracción media de entregas de F2 con q2 = 64 en el P_e más chico y el más grande (A y B)
    for disp in ("A", "B"):
        for pe, nom_ in ((PES[0], "Min"), (PES[-1], "Max")):
            m = agrupar(t, disp, 64, "frac_f2", [pe])[0][0]
            lineas.append(rf"\newcommand{{\f{disp}qSesentaPe{nom_}}}{{{round(100 * m)}}}")
    # sensibilidad al umbral: realizaciones "las dos" con q2 = 1 y P_e = 0,3 en A, umbral 5 y 20 %
    sel = (t["disposicion"] == "A") & np.isclose(t["q2"], 1) & np.isclose(t["pe"], PES[-1])
    f = t["frac_f2"][sel]
    for u, nom_ in ((0.05, "Cinco"), (0.20, "Veinte")):
        lineas.append(rf"\newcommand{{\dosUmbral{nom_}}}{{{int(np.sum((f >= u) & (f <= 1 - u)))}}}")
    with open(os.path.join(PPT, "numeros.tex"), "w") as f:
        f.write("\n".join(lineas) + "\n")
    print("\n".join(lineas))


if __name__ == "__main__":
    main()

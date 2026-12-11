"""Análisis extra: cómo cambia el efecto de explorar al cambiar el modelo de detección.

Para cada variante del sondeo (N = 1000, q2 = 4, 4 semillas salvo la de confirmación, que tiene 10;
ventana [1200, 2400] s) calcula
  R(Pe) = Q(Pe) / Q(0)      caudal relativo al de la colonia sin exploradoras
  R > 1  -> explorar conviene (máximo interior);  R < 1 -> explorar cuesta.
El error de R propaga el error estándar de Q(Pe) y de Q(0) entre semillas.

Uso: python analisis/costo_explorar.py
Lee datos/sondeo_2026-12-10/tabla_{pe,emision,k,olfato,olfato_conf}.csv (las que existan).
Escribe datos/sondeo_2026-12-10/costo_explorar.csv y presentacion/figuras/costo_explorar.png (dos paneles) y costo_explorar_barras.png (diapositiva).
"""
import csv
import os
import sys
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comun import RAIZ

DATOS = os.path.join(RAIZ, "datos", "sondeo_2026-12-10")
FIGURA = os.path.join(RAIZ, "presentacion", "figuras", "costo_explorar.png")

# prefijo de la config en las tablas -> (regla de salida, etiqueta de la variante de detección)
VARIANTES = [
    ("pe_azar", "azar", "base (cono 8 cm, sin emisión)"),
    ("pe_azar_lambda0.02", "azar", "λ = 0,02 s⁻¹ (marcas duran más)"),
    ("pe_azar_lambda0.1", "azar", "λ = 0,1 s⁻¹ (marcas duran menos)"),
    ("pe_azar_alfa0.6", "azar", "α = 0,6 rad"),
    ("pe_azar_ltilde0", "azar", "λ̃ = 0 (sin atenuación espacial)"),
    ("olf_azar_corte", "azar", "olfato 34,5 cm"),
    ("em_azar_M100", "azar", "emisión M = 100"),
    ("em_azar_M1000", "azar", "emisión M = 1000"),
    ("em_azar_M100_r60", "azar", "emisión M = 100, alcance 60 cm"),
    ("olf_azar_M100_23", "azar", "emisión M = 100 + olfato 23 cm"),
    ("olf_azar_M100_corte", "azar", "emisión M = 100 + olfato 34,5 cm"),
    ("pe_mv", "media vuelta", "base (cono 8 cm, sin emisión)"),
    ("pe_mv_eta0.05", "media vuelta", "η = 0,05 rad al seguir el rastro"),
    ("em_mv_M100", "media vuelta", "emisión M = 100"),
    ("olf_mv_M100_corte", "media vuelta", "emisión M = 100 + olfato 34,5 cm"),
    ("k_A", "regla k", "base, disposición A"),
    ("k_B", "regla k", "base, disposición B"),
    ("em_k_M100", "regla k", "emisión M = 100"),
]
COLORES = {"azar": "#1f6fb4", "media vuelta": "#c8651b", "regla k": "#3a8f4d"}
PE_BARRAS = 0.1


def leer():
    """config sin el sufijo _pe.._q4 -> {pe: [Q por semilla]}. Una corrida (config, semilla) que está en
    dos tablas (olfato y olfato_conf comparten las semillas 1 a 4) se cuenta una sola vez."""
    visto = {}
    for t in ("pe", "emision", "k", "olfato", "olfato_conf"):
        archivo = os.path.join(DATOS, f"tabla_{t}.csv")
        if not os.path.exists(archivo):
            continue
        for r in csv.DictReader(open(archivo)):
            visto[(r["config"], r["semilla"])] = float(r["Q"])
    d = defaultdict(lambda: defaultdict(list))
    for (config, _), q in visto.items():
        base, resto = config.rsplit("_pe", 1)
        d[base][float(resto.split("_")[0])].append(q)
    return d


def razon(qs, q0s):
    m, m0 = np.mean(qs), np.mean(q0s)
    e, e0 = np.std(qs, ddof=1) / np.sqrt(len(qs)), np.std(q0s, ddof=1) / np.sqrt(len(q0s))
    r = m / m0
    return r, r * np.hypot(e / m, e0 / m0)


def main():
    d = leer()
    filas = []
    for prefijo, regla, etiqueta in VARIANTES:
        if prefijo not in d or 0.0 not in d[prefijo]:
            continue
        for pe in sorted(d[prefijo]):
            r, er = razon(d[prefijo][pe], d[prefijo][0.0])
            filas.append(dict(config=prefijo, regla=regla, variante=etiqueta, pe=pe, semillas=len(d[prefijo][pe]),
                              Q=np.mean(d[prefijo][pe]), desvio_Q=np.std(d[prefijo][pe], ddof=1), R=r, error_R=er))
    with open(os.path.join(DATOS, "costo_explorar.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0].keys()))
        w.writeheader()
        w.writerows(filas)

    fig, (a, b) = plt.subplots(1, 2, figsize=(13, 5.6), gridspec_kw=dict(width_ratios=[1, 1.25]))
    # (a) curvas R(Pe) de la variante base de cada regla y de la variante de detección más favorable
    for prefijo, estilo in [("pe_azar", "o-"), ("em_azar_M100", "o--"), ("olf_azar_M100_23", "o:"),
                            ("pe_mv", "s-"), ("em_mv_M100", "s--"), ("k_A", "^-"), ("em_k_M100", "^--")]:
        g = [f for f in filas if f["config"] == prefijo]
        if not g:
            continue
        a.errorbar([f["pe"] for f in g], [f["R"] for f in g], yerr=[f["error_R"] if f["pe"] > 0 else 0 for f in g], fmt=estilo,
                   color=COLORES[g[0]["regla"]], capsize=3, lw=1.6, ms=5,
                   label=f"{g[0]['regla']}: {g[0]['variante']}")
    a.axhline(1, color="k", lw=0.8)
    a.set_xlabel("Probabilidad de explorar $P_e$")
    a.set_ylabel("Caudal relativo $Q(P_e)\\,/\\,Q(0)$")
    a.set_ylim(0, 1.5)
    a.legend(fontsize=7.5, loc="upper right")
    a.set_title("Por encima de 1, explorar conviene", fontsize=10)

    # (b) R(0,1) de todas las variantes
    g = [f for f in filas if abs(f["pe"] - PE_BARRAS) < 1e-9][::-1]
    y = np.arange(len(g))
    b.barh(y, [f["R"] for f in g], xerr=[f["error_R"] for f in g], color=[COLORES[f["regla"]] for f in g],
           capsize=3, height=0.7)
    b.set_yticks(y)
    b.set_yticklabels([f"{f['regla']}: {f['variante']} (n = {f['semillas']})" for f in g], fontsize=8)
    b.axvline(1, color="k", lw=0.8)
    b.set_xlim(0, 1.5)
    b.set_xlabel(f"$Q(P_e = {PE_BARRAS:g})\\,/\\,Q(0)$".replace(".", "{,}"))
    b.set_title("Cada variante del modelo de detección ($q_2 = 4$, n realizaciones)", fontsize=10)
    fig.tight_layout()
    fig.savefig(FIGURA, dpi=200)

    # versión para la diapositiva: solo las barras, con letra grande
    fig, b = plt.subplots(figsize=(9.2, 6.4))
    b.barh(y, [f["R"] for f in g], xerr=[f["error_R"] for f in g], color=[COLORES[f["regla"]] for f in g],
           capsize=3, height=0.72)
    b.set_yticks(y)
    b.set_yticklabels([f"{f['regla']}: {f['variante']} (n = {f['semillas']})" for f in g], fontsize=10.5)
    b.axvline(1, color="k", lw=1)
    b.set_xlim(0, 1.5)
    b.tick_params(axis="x", labelsize=12)
    b.set_xlabel(f"$Q(P_e = {PE_BARRAS:g})\\,/\\,Q(0)$".replace(".", "{,}"), fontsize=13)
    b.set_title("A la derecha de 1, explorar conviene", fontsize=12, loc="right")
    fig.tight_layout()
    fig.subplots_adjust(right=0.97)
    fig.savefig(FIGURA.replace(".png", "_barras.png"), dpi=200)

    print(f"{'variante':52s} " + " ".join(f"R({pe:g})".rjust(13) for pe in (0.02, 0.05, 0.1, 0.3)))
    for prefijo, regla, etiqueta in VARIANTES:
        g = {f["pe"]: f for f in filas if f["config"] == prefijo}
        if g:
            print(f"{(regla + ': ' + etiqueta):52s} "
                  + " ".join(f"{g[pe]['R']:5.2f} ± {g[pe]['error_R']:4.2f}".rjust(13) if pe in g else " " * 13
                             for pe in (0.02, 0.05, 0.1, 0.3)))
    print("figura:", FIGURA)


if __name__ == "__main__":
    main()

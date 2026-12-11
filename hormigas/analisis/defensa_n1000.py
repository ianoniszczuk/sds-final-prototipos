"""Tabla, figuras y números del barrido en el régimen N = 1000 con salida al azar (out/barrido_n1000).

Uso:
  python analisis/defensa_n1000.py tabla      # datos/defensa_n1000/barrido_n1000.csv (una fila por corrida)
  python analisis/defensa_n1000.py figuras    # datos/defensa_n1000/figuras/*.png
  python analisis/defensa_n1000.py simples    # caudal y tiempo de viaje contra P_e con q2 = 1, 4, 16, 64
  python analisis/defensa_n1000.py numeros    # datos/defensa_n1000/resumen.txt (medias ± desvío por punto)

Funciona con el barrido a medio correr: usa las corridas que tengan resumen.txt.
"""
import csv
import glob
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from numpy.lib import recfunctions as rfn

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import figuras as F
from _comun import (OUT, PES, PES_BARRIDO, RAIZ, T_SIM, T_TRANSITORIO, caudal, comida_acumulada,
                    entregas_por_fuente, leer_estatico, leer_eventos, nombre, viajes)

CARPETA = "barrido_n1000"
DATOS = os.path.join(RAIZ, "datos", "defensa_n1000")
CSV = os.path.join(DATOS, "barrido_n1000.csv")
Q2S = [1, 2, 4, 8, 16, 32, 64]
F.Q2S = Q2S
F.FIG = os.path.join(DATOS, "figuras")
MEDIO = (T_TRANSITORIO + T_SIM) / 2


def fila(d):
    p = leer_estatico(d)
    ev = leer_eventos(d)
    q2 = p["q2"]
    t, c = comida_acumulada(ev, q2, p["t_sim"])
    q = caudal(t, c, T_TRANSITORIO)[0]
    qa = caudal(t, c, T_TRANSITORIO, MEDIO)[0]
    qb = caudal(t, c, MEDIO)[0]
    n1, n2 = entregas_por_fuente(ev, T_TRANSITORIO)
    v = viajes(ev)
    est = v[v["t1"] >= T_TRANSITORIO]
    ida, vuelta = est[est["tramo"] == 0]["dur"], est[est["tramo"] == 1]["dur"]
    en = ev["t"] >= T_TRANSITORIO
    sal = ev[(ev["tipo"] == "S") & en]
    return dict(disposicion=p["disposicion"], q2=q2, pe=p["pe"], semilla=int(p["semilla"]), n=int(p["n"]), Q=q,
                Q_mitad1=qa, Q_mitad2=qb,
                tv_ida=ida.mean() if len(ida) else np.nan, tv_vuelta=vuelta.mean() if len(vuelta) else np.nan,
                tv=np.concatenate([ida, vuelta]).mean() if len(ida) + len(vuelta) else np.nan,
                n_ida=len(ida), n_vuelta=len(vuelta), entregas_f1=n1, entregas_f2=n2,
                abandonos=((ev["tipo"] == "A") & en).sum(), salidas=len(sal))


def tabla():
    carpetas = sorted(os.path.dirname(r) for r in glob.glob(os.path.join(OUT, CARPETA, "*", "resumen.txt")))
    with ProcessPoolExecutor(int(os.environ.get("HILOS", "4"))) as ex:
        filas = list(ex.map(fila, carpetas, chunksize=8))
    os.makedirs(DATOS, exist_ok=True)
    with open(CSV, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0].keys()))
        w.writeheader()
        w.writerows(filas)
    print(f"{len(filas)} corridas -> {CSV}")


def leer():
    t = np.genfromtxt(CSV, delimiter=",", names=True, dtype=None, encoding=None)
    tot = t["entregas_f1"] + t["entregas_f2"]
    frac = np.where(tot > 0, t["entregas_f2"] / np.maximum(tot, 1), np.nan)
    menor = np.minimum(frac, 1 - frac)
    deriva = t["Q_mitad2"] / t["Q_mitad1"]
    return rfn.append_fields(t, ["frac_f2", "menor", "deriva", "Q_por_hormiga"],
                             [frac, menor, deriva, t["Q"] / t["n"]], usemask=False)


def sel(t, disp, q2, pe):
    return t[(t["disposicion"] == disp) & np.isclose(t["q2"], q2) & np.isclose(t["pe"], pe)]


# ---------------------------------------------------------------------------------------------
# Figuras de series temporales (corridas individuales)
# ---------------------------------------------------------------------------------------------

def comida(disp, q2, pe, semillas, archivo):
    """C(t) de varias realizaciones del mismo punto, con el ajuste lineal de una."""
    fig, ax = plt.subplots()
    hecho = False
    for s in semillas:
        d = os.path.join(OUT, CARPETA, nombre(disp, q2, pe, s))
        if not os.path.exists(os.path.join(d, "resumen.txt")):
            continue
        tt, cc = comida_acumulada(leer_eventos(d), q2, paso=5)
        ax.plot(tt, cc, color="0.55" if hecho else "k", lw=1.4 if hecho else 2.4, zorder=2 if hecho else 3)
        if not hecho:
            q, b = caudal(tt, cc)
            m = tt >= T_TRANSITORIO
            ax.plot(tt[m], q * tt[m] + b, color="crimson", lw=2.5, ls="--", zorder=4,
                    label=f"ajuste lineal, $Q$ = {q:.1f} s$^{{-1}}$".replace(".", ","))
            hecho = True
    ax.axvspan(0, T_TRANSITORIO, color="0.92", zorder=0)
    ax.text(T_TRANSITORIO / 2, 0.93 * ax.get_ylim()[1], "transitorio", ha="center", fontsize=18, color="0.35")
    ax.set_xlabel("Tiempo $t$ (s)")
    ax.set_ylabel("Comida acumulada $C$")
    ax.set_xlim(0, T_SIM)
    ax.set_ylim(0, None)
    ax.legend(frameon=False, loc="lower right")
    F.guardar(fig, archivo)


def entregas_por_ventana(disp, q2, pe, semilla, archivo, ventana=120):
    d = os.path.join(OUT, CARPETA, nombre(disp, q2, pe, semilla))
    if not os.path.exists(os.path.join(d, "resumen.txt")):
        return
    ent = leer_eventos(d)
    ent = ent[ent["tipo"] == "E"]
    bordes = np.arange(0, T_SIM + ventana, ventana)
    fig, ax = plt.subplots()
    for f, col, et in [(1, "tab:blue", "$F_1$ ($q_1$ = 1)"), (2, "tab:red", f"$F_2$ ($q_2$ = {q2})")]:
        h, _ = np.histogram(ent["t"][ent["dato"] == f], bordes)
        ax.step(bordes[:-1], h / ventana, where="post", color=col, lw=2.4, label=et)
    ax.axvspan(0, T_TRANSITORIO, color="0.92", zorder=0)
    ax.set_xlabel("Tiempo $t$ (s)")
    ax.set_ylabel("Entregas por segundo (s$^{-1}$)")
    ax.set_xlim(0, T_SIM)
    ax.set_ylim(0, None)
    ax.legend(frameon=False)
    F.guardar(fig, archivo)


def histograma_viaje(disp, q2, pe, archivo):
    durs = {0: [], 1: []}
    for s in range(1, 11):
        d = os.path.join(OUT, CARPETA, nombre(disp, q2, pe, s))
        if not os.path.exists(os.path.join(d, "resumen.txt")):
            continue
        v = viajes(leer_eventos(d))
        v = v[v["t1"] >= T_TRANSITORIO]
        for k in (0, 1):
            durs[k].append(v["dur"][v["tramo"] == k])
    if not durs[0]:
        return
    ida, vuelta = np.concatenate(durs[0]), np.concatenate(durs[1])
    todos = np.concatenate([ida, vuelta])
    bordes = np.arange(0, 142, 2)
    fig, ax = plt.subplots()
    ax.hist([ida, vuelta], bordes, stacked=True, color=["tab:olive", "tab:purple"], label=["ida", "vuelta"])
    ax.set_yscale("log")
    ax.axvline(todos.mean(), color="k", ls="--", lw=2.2)
    ax.text(todos.mean() + 2, ax.get_ylim()[1] * 0.3, r"$\langle T_v \rangle$", fontsize=22)
    ax.axvline(150 / 8.5, color="0.5", ls=":", lw=2)
    ax.text(150 / 8.5 - 1, ax.get_ylim()[1] * 0.3, "$d/v$", fontsize=20, color="0.4", ha="right")
    ax.set_xlabel("Tiempo de viaje $T_v$ (s)")
    ax.set_ylabel("Cantidad de viajes")
    ax.legend(frameon=False)
    F.guardar(fig, archivo)
    return todos.mean(), ida.mean(), vuelta.mean(), len(todos)


def contra_q2(t, col, etiqueta, archivo, pes=(0.0, 0.02, 0.3), ideal=False, ylim=None, log_y=False):
    """col contra q2 para algunos Pe, las dos disposiciones (A lleno, B vacío)."""
    fig, ax = plt.subplots()
    colores = dict(zip(pes, ["k", "tab:green", "tab:orange", "tab:purple"]))
    for disp, mk, relleno, ls in [("A", "o", True, "-"), ("B", "s", False, "--")]:
        for pe in pes:
            m, s = [], []
            for q2 in Q2S:
                v = sel(t, disp, q2, pe)[col]
                v = v[np.isfinite(v)]
                m.append(v.mean() if len(v) else np.nan)
                s.append(v.std(ddof=1) if len(v) > 1 else 0)
            x = np.array(Q2S) * (0.96 if disp == "A" else 1.04)
            ax.errorbar(x, m, s, marker=mk, ms=9, capsize=4, lw=1.5, ls=ls, color=colores[pe],
                        mfc=colores[pe] if relleno else "white",
                        label=f"{disp}, $P_e$ = {pe:g}".replace(".", ","))
    if ideal:
        q = np.array(Q2S, float)
        ax.plot(q, q / (1 + q), color="0.6", lw=2, ls=":", label="reparto proporcional a $q$")
    ax.set_xscale("log", base=2)
    if log_y:
        ax.set_yscale("log")
    ax.set_xticks(Q2S)
    ax.set_xticklabels([str(q) for q in Q2S])
    if ylim:
        ax.set_ylim(*ylim)
    ax.set_xlabel("Calidad de $F_2$, $q_2$")
    ax.set_ylabel(etiqueta)
    ax.legend(frameon=False, fontsize=14, ncol=2)
    F.guardar(fig, archivo)


def figuras():
    t = leer()
    for d in ("A", "B"):
        if not np.any(t["disposicion"] == d):
            continue
        F.contra_pe(t, d, "Q", F.ETQ_Q, f"caudal_pe_{d}", q2s=Q2S, log_y=True)
        F.contra_pe(t, d, "Q", r"Caudal relativo $Q\,/\,Q_{\max}$", f"caudal_rel_pe_{d}", q2s=Q2S, relativo=True)
        F.contra_pe(t, d, "frac_f2", "Entregas de $F_2$ (fracción)", f"fraccion_f2_pe_{d}", q2s=Q2S,
                    control=False, ylim=(-0.05, 1.05))
        F.contra_pe(t, d, "tv", F.ETQ_TV, f"viaje_pe_{d}", q2s=Q2S)
        F.contra_pe(t, d, "tv_ida", r"Ida $\langle T_v \rangle$ (s)", f"viaje_ida_pe_{d}", q2s=Q2S)
        F.contra_pe(t, d, "tv_vuelta", r"Vuelta $\langle T_v \rangle$ (s)", f"viaje_vuelta_pe_{d}", q2s=Q2S)
        F.contra_pe(t, d, "abandonos", "Abandonos en el estacionario", f"abandonos_pe_{d}", q2s=Q2S, log_y=True)
    F.figura_optimo(t, "Q", True, "optimo_caudal", "$P_e^*$ por caudal")
    F.figura_optimo(t, "tv", False, "optimo_viaje", "$P_e^*$ por tiempo de viaje")
    contra_q2(t, "frac_f2", "Entregas de $F_2$ (fracción)", "fraccion_f2_q2", ideal=True, ylim=(0, 1.05))
    contra_q2(t, "Q", F.ETQ_Q, "caudal_q2", log_y=True)
    comida("A", 4, 0.02, range(1, 11), "comida_A")
    comida("B", 4, 0.02, range(1, 11), "comida_B")
    comida("U", 1, 0.02, range(1, 11), "comida_U")
    entregas_por_ventana("A", 4, 0.02, 1, "entregas_A_q4")
    entregas_por_ventana("A", 1, 0.02, 1, "entregas_A_q1")
    entregas_por_ventana("B", 4, 0.02, 1, "entregas_B_q4")
    entregas_por_ventana("A", 64, 0.02, 1, "entregas_A_q64")
    h = histograma_viaje("A", 4, 0.02, "histograma_viaje_A")
    print("histograma A q4 pe0.02 (media, ida, vuelta, n):", h)
    print("figuras en", F.FIG)


def simples():
    """Las dos figuras del pizarrón con cuatro calidades, para la presentación."""
    t = leer()
    q2s = [1, 4, 16, 64]
    for d in ("A", "B"):
        F.contra_pe(t, d, "Q", F.ETQ_Q, f"caudal_pe_{d}_simple", q2s=q2s, log_y=True)
        F.contra_pe(t, d, "tv", F.ETQ_TV, f"viaje_pe_{d}_simple", q2s=q2s, control=False)


def numeros():
    t = leer()
    lineas = [f"# {len(t)} corridas de out/{CARPETA}; ventana [{T_TRANSITORIO:g}, {T_SIM:g}] s; media ± desvío entre semillas",
              "disp q2 pe n_sem Q dQ Q_err_rel frac_f2 d_frac menor deriva tv d_tv tv_ida tv_vuelta abandonos entregas"]
    for disp in ("U", "A", "B"):
        for q2 in ([1] if disp == "U" else Q2S):
            for pe in PES_BARRIDO:
                s = sel(t, disp, q2, pe)
                if len(s) == 0:
                    continue
                dq = s["Q"].std(ddof=1) if len(s) > 1 else np.nan
                lineas.append(f"{disp} {q2} {pe:g} {len(s)} {s['Q'].mean():.2f} {dq:.2f} {dq / s['Q'].mean():.2f} "
                              f"{np.nanmean(s['frac_f2']):.3f} {np.nanstd(s['frac_f2'], ddof=1) if len(s) > 1 else np.nan:.3f} "
                              f"{np.nanmean(s['menor']):.3f} {np.nanmean(s['deriva']):.2f} {np.nanmean(s['tv']):.1f} "
                              f"{np.nanstd(s['tv'], ddof=1) if len(s) > 1 else np.nan:.1f} {np.nanmean(s['tv_ida']):.1f} "
                              f"{np.nanmean(s['tv_vuelta']):.1f} {s['abandonos'].mean():.0f} "
                              f"{(s['entregas_f1'] + s['entregas_f2']).mean():.0f}")
    lineas.append("")
    lineas.append("# Óptimos (Pe del máximo de la media de Q y del mínimo de <T_v>, sobre Pe > 0; rango indistinguible a 1 error estándar)")
    for disp in ("A", "B"):
        for (q2, pe, lo, hi), (_, pt, lot, hit) in zip(F.optimos(t, disp, "Q", True), F.optimos(t, disp, "tv", False)):
            lineas.append(f"{disp} q2={q2}: Pe*_Q={pe:g} [{lo:g}, {hi:g}]   Pe*_Tv={pt:g} [{lot:g}, {hit:g}]")
    lineas.append("")
    lineas.append("# Control de hipótesis del 2026-12-10")
    dos = t[t["disposicion"] != "U"]
    b = dos[dos["q2"] <= 4]
    lineas.append(f"H1: corridas con q2<=4 y fuente minoritaria > 5 %: {np.mean(b['menor'] > 0.05):.2f} de {len(b)}")
    rel = []
    for disp in ("A", "B"):
        for q2 in Q2S:
            for pe in PES_BARRIDO:
                s = sel(t, disp, q2, pe)
                if len(s) > 1:
                    rel.append(s["Q"].std(ddof=1) / s["Q"].mean())
    rel = np.array(rel)
    lineas.append(f"H4: desvío relativo de Q: mediana {np.median(rel):.2f}, mín {rel.min():.2f}, máx {rel.max():.2f}; "
                  f"puntos con menos de 30 %: {np.mean(rel < 0.3):.2f} de {len(rel)}")
    lineas.append(f"Deriva (Q 2da mitad / 1ra mitad), todas las corridas con dos fuentes: mediana {np.nanmedian(dos['deriva']):.2f}, "
                  f"percentiles 10-90: {np.nanpercentile(dos['deriva'], 10):.2f}-{np.nanpercentile(dos['deriva'], 90):.2f}")
    texto = "\n".join(lineas) + "\n"
    with open(os.path.join(DATOS, "resumen.txt"), "w") as f:
        f.write(texto)
    print(texto)



def colapso():
    """Q de cada corrida dividido por la media de su (disposición, q2) en Pe <= 0,05: todas las
    calidades en una sola curva por disposición. Barras: error estándar (70 corridas por punto)."""
    t = leer()
    fig, a0, a1 = F.ejes_con_cero()
    lineas = ["# Q / <Q>(Pe<=0,05) de su (disp, q2); media, error estándar y n, juntando los 7 q2",
              "disp pe media err n"]
    for disp, mk, col in [("A", "o", "tab:green"), ("B", "s", "tab:purple"), ("U", "^", "0.45")]:
        m, e = [], []
        for pe in PES_BARRIDO:
            v = []
            for q2 in ([1] if disp == "U" else Q2S):
                base = np.mean([sel(t, disp, q2, p)["Q"].mean() for p in (0.0, 0.005, 0.01, 0.02, 0.05)])
                v.extend(sel(t, disp, q2, pe)["Q"] / base)
            v = np.array(v)
            m.append(v.mean())
            e.append(v.std(ddof=1) / np.sqrt(len(v)))
            lineas.append(f"{disp} {pe:g} {m[-1]:.3f} {e[-1]:.3f} {len(v)}")
        a0.errorbar([{"A": -0.4, "B": 0, "U": 0.4}[disp]], m[:1], e[:1], marker=mk, ms=9, capsize=4, color=col)
        a1.errorbar(PES, m[1:], e[1:], marker=mk, ms=9, capsize=4, lw=1.6, color=col,
                    ls="--" if disp == "U" else "-", label=F.NOMBRE_DISP[disp])
    for ax in (a0, a1):
        ax.axhline(1, color="0.7", lw=1.2, zorder=0)
    a1.set_ylim(0.4, 1.2)
    a1.set_xlabel(F.ETQ_PE)
    a0.set_ylabel(r"Caudal relativo $Q\,/\,\langle Q \rangle_{P_e \leq 0{,}05}$")
    a1.legend(frameon=False, loc="lower left")
    F.guardar(fig, "caudal_colapso")
    with open(os.path.join(DATOS, "colapso.txt"), "w") as f:
        f.write("\n".join(lineas) + "\n")
    print("\n".join(lineas))

if __name__ == "__main__":
    {"tabla": tabla, "figuras": figuras, "simples": simples, "numeros": numeros, "colapso": colapso}[sys.argv[1]]()

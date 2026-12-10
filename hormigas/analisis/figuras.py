"""Figuras de resultados a partir de out/analisis/barrido.csv y de corridas individuales.

Uso: python analisis/figuras.py [estacionario|serie|estados|caudal|viaje|optimo|todas]

Formato (correcciones de la cátedra): ejes "Nombre símbolo (unidad)", letra grande, sin título
dentro de la figura, marcadores con barras de error (desvío estándar entre realizaciones),
paleta gradual con barra de colores para q2.
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.cm import ScalarMappable
from matplotlib.colors import LogNorm

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comun import (OUT, PES, Q2S, T_SIM, T_TRANSITORIO, caudal, comida_acumulada, leer_estatico,
                    leer_eventos, nombre, viajes)

FIG = os.path.join(OUT, "analisis", "figuras")
plt.rcParams.update({"font.size": 20, "axes.labelsize": 22, "xtick.labelsize": 19, "ytick.labelsize": 19,
                     "legend.fontsize": 17, "figure.figsize": (10, 7), "savefig.bbox": "tight",
                     "axes.spines.top": False, "axes.spines.right": False})
NORMA = LogNorm(vmin=1, vmax=64)
CMAP = plt.get_cmap("viridis")
ETQ_PE = "Probabilidad de explorar $P_e$"
ETQ_Q = "Caudal $Q$ (s$^{-1}$)"
ETQ_TV = r"Tiempo de viaje $\langle T_v \rangle$ (s)"
NOMBRE_DISP = {"A": "A (90°)", "B": "B (180°)", "U": "una fuente"}


def guardar(fig, nombre_archivo):
    os.makedirs(FIG, exist_ok=True)
    fig.savefig(os.path.join(FIG, nombre_archivo + ".png"), dpi=150)
    plt.close(fig)


# Casos de las series temporales (disposición, q2, Pe, semilla), elegidos mirando barrido.csv:
# CASO usa casi solo F2 (Q = 101); ATRAPADA queda en F1 (Q = 6, 1 % de entregas de F2).
CASO = ("A", 16, 0.01, 8)
ATRAPADA = ("A", 16, 0.02, 1)


# Estado estacionario de una realización según la fracción f2 de entregas de F2 desde 1200 s:
# solo F1 si f2 < UMBRAL, solo F2 si f2 > 1 − UMBRAL, las dos en el medio.
UMBRAL = 0.10
ESTADOS = [("solo $F_1$", "#257de0", None), ("las dos", "#00b894", "//"), ("solo $F_2$", "#f47230", None)]
# Casos de las animaciones de los tres estados (analisis/videos_regimen.py).
REGIMENES = [("solo $F_1$", ("A", 1, 0.0, 7)), ("las dos", ("A", 1, 0.3, 1)), ("solo $F_2$", ("A", 16, 0.05, 3))]
PES0 = [0.0] + PES


def estado(f2):
    return np.where(f2 < UMBRAL, 0, np.where(f2 > 1 - UMBRAL, 2, 1))


def tabla():
    """Tabla del barrido con una columna derivada: fracción de entregas que vienen de F2."""
    from numpy.lib import recfunctions as rfn
    from barrido import leer_tabla
    t = leer_tabla()
    tot = t["entregas_f1"] + t["entregas_f2"]
    frac = np.where(tot > 0, t["entregas_f2"] / np.maximum(tot, 1), np.nan)
    return rfn.append_fields(t, "frac_f2", frac, usemask=False)


def agrupar(t, disp, q2, col, pes=PES):
    """Medias, desvíos y cantidad de realizaciones de una columna para cada Pe."""
    m, s, n = [], [], []
    for pe in pes:
        sel = (t["disposicion"] == disp) & np.isclose(t["q2"], q2) & np.isclose(t["pe"], pe)
        v = t[col][sel]
        v = v[np.isfinite(v)]
        m.append(v.mean() if len(v) else np.nan)
        s.append(v.std(ddof=1) if len(v) > 1 else np.nan)
        n.append(len(v))
    return np.array(m), np.array(s), np.array(n)


def ejes_con_cero(figsize=(11, 7)):
    """Dos ejes que comparten y: uno angosto para Pe = 0 y uno logarítmico para Pe > 0."""
    fig = plt.figure(figsize=figsize)
    gs = fig.add_gridspec(1, 2, width_ratios=[1, 9], wspace=0.06)
    a0 = fig.add_subplot(gs[0])
    a1 = fig.add_subplot(gs[1], sharey=a0)
    a0.set_xlim(-1, 1)
    a0.set_xticks([0])
    a0.set_xticklabels(["0"])
    a1.set_xscale("log")
    a1.set_xlim(0.0038, 0.4)
    a1.set_xticks(PES)
    a1.set_xticklabels([f"{p:g}".replace(".", ",") for p in PES])
    a1.minorticks_off()
    a1.spines["left"].set_visible(False)
    a1.tick_params(axis="y", left=False, labelleft=False)
    a0.spines["right"].set_visible(False)
    # marcas de corte del eje
    k = dict(transform=fig.transFigure, color="k", clip_on=False, lw=1.3)
    for ax in (a0, a1):
        ax.spines["top"].set_visible(False)
    fig.canvas.draw()
    p0, p1 = a0.get_position(), a1.get_position()
    for x in (p0.x1, p1.x0):
        fig.add_artist(plt.Line2D([x - 0.006, x + 0.006], [p0.y0 - 0.012, p0.y0 + 0.012], **k))
    return fig, a0, a1


def barra_q2(fig, ax):
    sm = ScalarMappable(norm=NORMA, cmap=CMAP)
    cb = fig.colorbar(sm, ax=ax, pad=0.02)
    cb.set_label("Calidad de $F_2$, $q_2$")
    cb.set_ticks(Q2S)
    cb.set_ticklabels([str(q) for q in Q2S])
    cb.minorticks_off()


# ---------------------------------------------------------------------------------------------
# Estacionario y C(t)
# ---------------------------------------------------------------------------------------------

def caudal_vs_inicio(t, disp, q2s):
    """Q medio (sobre semillas y Pe) ajustando desde distintos inicios: dónde se estabiliza."""
    inicios = np.arange(300, 1801, 150)
    fig, ax = plt.subplots()
    for q2 in q2s:
        sel = (t["disposicion"] == disp) & np.isclose(t["q2"], q2)
        carpetas = [f"barrido/{nombre(disp, q2, pe, s)}" for pe, s in zip(t["pe"][sel], t["semilla"][sel])]
        qs = np.zeros((len(carpetas), len(inicios)))
        for k, c in enumerate(carpetas):
            ev = leer_eventos(os.path.join(OUT, c))
            tt, cc = comida_acumulada(ev, q2)
            for j, ti in enumerate(inicios):
                qs[k, j] = caudal(tt, cc, ti)[0]
        rel = qs / qs[:, [inicios.tolist().index(int(T_TRANSITORIO))]]
        ax.errorbar(inicios, np.nanmean(rel, 0), np.nanstd(rel, 0, ddof=1) / np.sqrt(len(carpetas)),
                    marker="o", ms=8, capsize=4, color=CMAP(NORMA(q2)), label=f"$q_2$ = {q2}")
    ax.axvline(T_TRANSITORIO, color="0.5", ls="--")
    ax.set_xlabel("Inicio del ajuste $t_i$ (s)")
    ax.set_ylabel(r"$Q(t_i)\,/\,Q(1200\ \mathrm{s})$")
    ax.legend(frameon=False)
    guardar(fig, f"estacionario_inicio_{disp}")


def comida(disp, q2, pe, semilla, archivo):
    d = os.path.join(OUT, "barrido", nombre(disp, q2, pe, semilla))
    ev = leer_eventos(d)
    tt, cc = comida_acumulada(ev, q2, paso=5)
    q, b = caudal(tt, cc)
    fig, ax = plt.subplots()
    ax.plot(tt, cc, color="k", lw=2.2)
    m = tt >= T_TRANSITORIO
    ax.plot(tt[m], q * tt[m] + b, color="crimson", lw=2.5, ls="--", label="ajuste lineal")
    ax.axvspan(0, T_TRANSITORIO, color="0.9", zorder=0)
    ax.text(T_TRANSITORIO / 2, 0.92 * cc.max(), "transitorio", ha="center", fontsize=18, color="0.35")
    ax.set_xlabel("Tiempo $t$ (s)")
    ax.set_ylabel("Comida acumulada $C$")
    ax.set_xlim(0, T_SIM)
    ax.set_ylim(0, None)
    ax.legend(frameon=False, loc="lower right")
    guardar(fig, archivo)
    return q


def entregas_por_ventana(disp, q2, pe, semilla, archivo, ventana=120):
    """Entregas de cada fuente por unidad de tiempo, en ventanas: muestra cuál fuente se usa."""
    d = os.path.join(OUT, "barrido", nombre(disp, q2, pe, semilla))
    ev = leer_eventos(d)
    ent = ev[ev["tipo"] == "E"]
    bordes = np.arange(0, T_SIM + ventana, ventana)
    fig, ax = plt.subplots()
    for f, col, et in [(1, "tab:blue", "$F_1$"), (2, "tab:red", "$F_2$")]:
        h, _ = np.histogram(ent["t"][ent["dato"] == f], bordes)
        ax.step(bordes[:-1], h / ventana, where="post", color=col, lw=2.2, label=et)
    ax.axvspan(0, T_TRANSITORIO, color="0.9", zorder=0)
    ax.set_xlabel("Tiempo $t$ (s)")
    ax.set_ylabel("Entregas por segundo (s$^{-1}$)")
    ax.set_xlim(0, T_SIM)
    ax.legend(frameon=False)
    guardar(fig, archivo)


# ---------------------------------------------------------------------------------------------
# Estados estacionarios: solo F1, las dos, solo F2
# ---------------------------------------------------------------------------------------------

def conteo_estados(t, disp, q2, pe):
    sel = (t["disposicion"] == disp) & np.isclose(t["q2"], q2) & np.isclose(t["pe"], pe) & np.isfinite(t["frac_f2"])
    e = estado(t["frac_f2"][sel])
    return np.array([(e == k).sum() for k in range(3)])


def etiquetas_pe(ax):
    ax.set_xticks(range(len(PES0)))
    ax.set_xticklabels([f"{p:g}".replace(".", ",") for p in PES0], rotation=60)


def mapa_estados(t, disp, archivo):
    """Fracción de realizaciones en cada estado, contra Pe, un panel por q2."""
    fig, axs = plt.subplots(1, len(Q2S), figsize=(20, 6.5), sharey=True)
    x = np.arange(len(PES0))
    for ax, q2 in zip(axs, Q2S):
        c = np.array([conteo_estados(t, disp, q2, pe) for pe in PES0], float)
        frac = c / np.maximum(c.sum(1, keepdims=True), 1)
        base = np.zeros(len(PES0))
        for k, (et, col, hatch) in enumerate(ESTADOS):
            ax.bar(x, frac[:, k], 0.82, bottom=base, color=col, hatch=hatch, edgecolor="white", lw=1.5,
                   label=et)
            base += frac[:, k]
        ax.set_title(f"$q_2$ = {q2}", fontsize=22)
        etiquetas_pe(ax)
        ax.set_ylim(0, 1)
        ax.set_xlabel(ETQ_PE)
    axs[0].set_ylabel("Fracción de realizaciones")
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h, l, loc="upper center", ncol=3, frameon=False, bbox_to_anchor=(0.5, 1.07))
    fig.tight_layout()
    guardar(fig, archivo)


def fraccion_semillas(t, disp, archivo):
    """f2 de cada realización contra Pe (un punto por semilla), con las bandas de cada estado."""
    fig, axs = plt.subplots(1, len(Q2S), figsize=(20, 6.5), sharey=True)
    rng = np.random.default_rng(0)
    for ax, q2 in zip(axs, Q2S):
        ax.axhspan(-0.05, UMBRAL, color=ESTADOS[0][1], alpha=0.15, lw=0)
        ax.axhspan(1 - UMBRAL, 1.05, color=ESTADOS[2][1], alpha=0.15, lw=0)
        for i, pe in enumerate(PES0):
            sel = (t["disposicion"] == disp) & np.isclose(t["q2"], q2) & np.isclose(t["pe"], pe)
            f = t["frac_f2"][sel]
            ax.scatter(i + rng.uniform(-0.22, 0.22, len(f)), f, s=55, color="k", alpha=0.75, lw=0)
        ax.set_title(f"$q_2$ = {q2}", fontsize=22)
        etiquetas_pe(ax)
        ax.set_ylim(-0.05, 1.05)
        ax.set_xlabel(ETQ_PE)
    axs[0].set_ylabel("Entregas de $F_2$ (fracción)")
    fig.tight_layout()
    guardar(fig, archivo)


def fraccion_tiempo(archivo, ventana=100):
    """Fracción de entregas de F2 en ventanas de tiempo, para las tres animaciones."""
    fig, ax = plt.subplots(figsize=(11, 6.5))
    bordes = np.arange(0, T_SIM + ventana, ventana)
    for (et, (disp, q2, pe, sem)), (_, col, _) in zip(REGIMENES, ESTADOS):
        ev = leer_eventos(os.path.join(OUT, "barrido", nombre(disp, q2, pe, sem)))
        ent = ev[ev["tipo"] == "E"]
        n1, _ = np.histogram(ent["t"][ent["dato"] == 1], bordes)
        n2, _ = np.histogram(ent["t"][ent["dato"] == 2], bordes)
        f = np.where(n1 + n2 > 0, n2 / np.maximum(n1 + n2, 1), np.nan)
        ax.step(bordes[:-1], f, where="post", color=col, lw=2.6,
                label=f"{et}: $q_2$ = {q2}, $P_e$ = {pe:g}".replace(".", ","))
    ax.axvspan(0, T_TRANSITORIO, color="0.92", zorder=0)
    ax.set_xlabel("Tiempo $t$ (s)")
    ax.set_ylabel("Entregas de $F_2$ (fracción)")
    ax.set_xlim(0, T_SIM)
    ax.set_ylim(-0.03, 1.03)
    ax.legend(frameon=False, fontsize=16, loc="center right", bbox_to_anchor=(1.0, 0.27))
    guardar(fig, archivo)


# ---------------------------------------------------------------------------------------------
# Caudal y tiempo de viaje contra Pe
# ---------------------------------------------------------------------------------------------

def barras(m, s, log_y):
    """Desvío como barra de error. En escala log la barra de abajo se corta en el 10 % del valor
    (un desvío mayor que la media no se puede dibujar en log); la de arriba queda entera."""
    s = np.nan_to_num(s)
    if not log_y:
        return s
    return np.vstack([np.minimum(s, 0.9 * m), s])


def contra_pe(t, disp, col, etiqueta, archivo, q2s=Q2S, control=True, log_y=False, relativo=False, ylim=None):
    """col contra Pe, una curva por q2. relativo: cada curva dividida por su máximo (sobre Pe > 0),
    para comparar dónde cae el óptimo con q2 distintos."""
    fig, a0, a1 = ejes_con_cero()
    hay_cero = np.any(np.isclose(t["pe"], 0))
    curvas = [(q2, disp, CMAP(NORMA(q2)), "o", "-") for q2 in q2s]
    if control and np.any(t["disposicion"] == "U"):
        curvas.append((1, "U", "0.45", "s", "--"))
    for q2, d, color, mk, ls in curvas:
        m, s, n = agrupar(t, d, q2, col)
        if np.all(n == 0):
            continue
        esc = np.nanmax(m) if relativo else 1.0
        m, s = m / esc, s / esc
        a1.errorbar(PES, m, barras(m, s, log_y), marker=mk, ms=8, capsize=4, lw=1.4, color=color, ls=ls,
                    label="una fuente" if d == "U" else None)
        if hay_cero:
            m0, s0, n0 = agrupar(t, d, q2, col, [0.0])
            m0, s0 = m0 / esc, s0 / esc
            a0.errorbar([0], m0, barras(m0, s0, log_y), marker=mk, ms=8, capsize=4, color=color)
    if control:
        a1.legend(frameon=False, loc="best")
    if log_y:
        a1.set_yscale("log")
        a1.tick_params(axis="y", which="both", left=False)
    if ylim:
        a1.set_ylim(*ylim)
    a1.set_xlabel(ETQ_PE)
    a0.set_ylabel(etiqueta)
    barra_q2(fig, [a0, a1])
    guardar(fig, archivo)


def histograma_viaje(disp, q2, pe, semillas, archivo):
    """Histograma de T_v en el estacionario (ida y vuelta juntas), con ⟨T_v⟩ marcado."""
    durs = {0: [], 1: []}
    for s in semillas:
        v = viajes(leer_eventos(os.path.join(OUT, "barrido", nombre(disp, q2, pe, s))))
        v = v[v["t1"] >= T_TRANSITORIO]
        for k in (0, 1):
            durs[k].append(v["dur"][v["tramo"] == k])
    ida, vuelta = np.concatenate(durs[0]), np.concatenate(durs[1])
    todos = np.concatenate([ida, vuelta])
    bordes = np.arange(0, 150 + 2, 2)
    fig, ax = plt.subplots()
    ax.hist([ida, vuelta], bordes, stacked=True, color=["tab:olive", "tab:purple"], label=["ida", "vuelta"])
    ax.set_yscale("log")
    ax.axvline(todos.mean(), color="k", ls="--", lw=2.2)
    ax.text(todos.mean() + 2, ax.get_ylim()[1] * 0.3, r"$\langle T_v \rangle$", fontsize=22)
    ax.text(150 / 8.5 - 1, ax.get_ylim()[1] * 0.3, "$d/v$", fontsize=20, color="0.4", ha="right")
    ax.axvline(150 / 8.5, color="0.5", ls=":", lw=2)
    ax.set_xlabel("Tiempo de viaje $T_v$ (s)")
    ax.set_ylabel("Cantidad de viajes")
    ax.legend(frameon=False)
    guardar(fig, archivo)
    return todos.mean(), ida.mean(), vuelta.mean(), len(todos)


# ---------------------------------------------------------------------------------------------
# Óptimo
# ---------------------------------------------------------------------------------------------

def optimos(t, disp, col, maximo=True):
    """Pe* para cada q2: el Pe del máximo (o mínimo) de la media. Devuelve también el rango de
    Pe cuyas medias están a menos de un error estándar del óptimo (los indistinguibles)."""
    res = []
    for q2 in Q2S:
        m, s, n = agrupar(t, disp, q2, col)
        if np.all(n == 0):
            continue
        k = np.nanargmax(m) if maximo else np.nanargmin(m)
        err = s / np.sqrt(np.maximum(n, 1))
        tol = np.hypot(err, err[k])
        indist = np.abs(m - m[k]) <= tol
        res.append((q2, PES[k], min(np.array(PES)[indist]), max(np.array(PES)[indist])))
    return res


def figura_optimo(t, col, maximo, archivo, etiqueta):
    fig, ax = plt.subplots()
    for disp, mk, col_ in [("A", "o", "tab:green"), ("B", "s", "tab:purple")]:
        r = optimos(t, disp, col, maximo)
        if not r:
            continue
        q2, pe, lo, hi = map(np.array, zip(*r))
        ax.errorbar(q2 * (1.04 if disp == "B" else 0.96), pe, [pe - lo, hi - pe], marker=mk, ms=10, capsize=5,
                    lw=1.6, color=col_, label=NOMBRE_DISP[disp])
    ax.set_xscale("log", base=2)
    ax.set_yscale("log")
    ax.set_ylim(0.0038, 0.4)
    ax.set_yticks(PES)
    ax.set_yticklabels([f"{p:g}".replace(".", ",") for p in PES])
    ax.minorticks_off()
    ax.axhspan(0.0038, PES[0] * 1.15, color="0.92", zorder=0)
    ax.text(Q2S[0], PES[0] * 0.9, "borde del rango", fontsize=15, color="0.4", va="top")
    ax.set_xticks(Q2S)
    ax.set_xticklabels([str(q) for q in Q2S])
    ax.set_xlabel("Calidad de $F_2$, $q_2$")
    ax.set_ylabel(etiqueta)
    ax.legend(frameon=False)
    guardar(fig, archivo)


def main(que):
    t = tabla()
    disps = [d for d in ["A", "B"] if np.any(t["disposicion"] == d)]
    if que in ("estacionario", "todas"):
        for d in disps:
            caudal_vs_inicio(t, d, [1, 16, 64])
    if que in ("serie", "todas"):
        disp, q2, pe, sem = CASO
        comida(disp, q2, pe, sem, f"comida_{disp}")
        entregas_por_ventana(disp, q2, pe, sem, f"entregas_{disp}")
        entregas_por_ventana(*ATRAPADA, f"entregas_{disp}_atrapada")
        comida("U", 1, pe, 1, "comida_U")
    if que in ("estados", "todas"):
        for d in disps:
            mapa_estados(t, d, f"estados_pe_{d}")
            fraccion_semillas(t, d, f"fraccion_semillas_{d}")
        fraccion_tiempo("fraccion_tiempo_regimenes")
    if que in ("caudal", "todas"):
        for d in disps:
            contra_pe(t, d, "Q", ETQ_Q, f"caudal_pe_{d}", log_y=True)
            contra_pe(t, d, "Q", r"Caudal relativo $Q\,/\,Q_{\max}$", f"caudal_rel_pe_{d}", relativo=True)
            contra_pe(t, d, "frac_f2", "Entregas de $F_2$ (fracción)", f"fraccion_f2_pe_{d}", control=False,
                      ylim=(-0.05, 1.05))
    if que in ("viaje", "todas"):
        disp, q2, pe, _ = CASO
        histograma_viaje(disp, q2, pe, range(1, 11), f"histograma_viaje_{disp}")
        for d in disps:
            contra_pe(t, d, "tv", ETQ_TV, f"viaje_pe_{d}")
            contra_pe(t, d, "tv_ida", r"Ida $\langle T_v \rangle$ (s)", f"viaje_ida_pe_{d}")
            contra_pe(t, d, "tv_vuelta", r"Vuelta $\langle T_v \rangle$ (s)", f"viaje_vuelta_pe_{d}")
    if que in ("optimo", "todas"):
        figura_optimo(t, "Q", True, "optimo_caudal", "$P_e^*$ por caudal")
        figura_optimo(t, "tv", False, "optimo_viaje", "$P_e^*$ por tiempo de viaje")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "todas")

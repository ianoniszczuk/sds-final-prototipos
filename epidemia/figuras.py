"""Figuras del prototipo a partir de resultados/*.npz. Imprime además los números clave."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.integrate import solve_ivp
from sim import kmk_final_size

RES = Path(__file__).parent / "resultados"
FIG = Path(__file__).parent / "figuras"
FIG.mkdir(exist_ok=True)
plt.rcParams.update({"font.size": 12, "axes.grid": True, "grid.alpha": 0.3, "figure.dpi": 130})
XTELE = 1000.0  # posición en x del control bien mezclado
UMBRAL_A = 0.05


def load(name):
    f = RES / name
    return np.load(f) if f.exists() else None


def xs(vs):
    return np.where(vs < 0, XTELE, vs)


def eje_v(ax):
    ax.set_xscale("symlog", linthresh=0.1)
    ax.set_xlabel(r"movilidad  $v^* = v\,\tau/r$")
    ax.set_xticks([0, 0.1, 1, 10, 100, XTELE])
    ax.set_xticklabels(["0", "0,1", "1", "10", "100", "bien\nmezclado"])
    ax.axvline(500, color="gray", lw=0.8, ls=":")
    ax.set_xlim(-0.03, 1800)


def curva_A(d):
    A = d["res"][..., 0]
    return xs(d["vs"]), np.median(A, 1), np.percentile(A, 25, 1), np.percentile(A, 75, 1)


def v_mitad(d):
    """v* donde la mediana de A cruza la mitad del valor de campo medio."""
    x, med, _, _ = curva_A(d)
    half = 0.5 * kmk_final_size(float(d["R0"]))
    m = (x > 0) & (x < XTELE)
    x, med = x[m], med[m]
    for i in range(1, len(x)):
        if med[i - 1] < half <= med[i]:
            f = (half - med[i - 1]) / (med[i] - med[i - 1])
            return float(np.exp(np.log(x[i - 1]) + f * (np.log(x[i]) - np.log(x[i - 1]))))
    return float("nan")


# ---------- Fig 1: curvas S, I, R ----------
d = load("D_curvas.npz")
if d is not None:
    fig, axs = plt.subplots(1, 3, figsize=(15, 4.2), sharey=True)
    sol = solve_ivp(lambda t, y: [-3 * y[0] * y[1], 3 * y[0] * y[1] - y[1]], (0, 60), [1 - 1e-3, 1e-3], dense_output=True, rtol=1e-8)
    for ax, v, tit in zip(axs, ("-1.0", "20.0", "8.0"), ("bien mezclado", r"$v^*=20$", r"$v^*=8$")):
        Sx, Ix = d[f"S_{v}"], d[f"I_{v}"]
        t = np.arange(len(Sx)) * float(d["dt"])
        ax.plot(t, Sx, "C0", label="S")
        ax.plot(t, Ix, "C3", label="I")
        ax.plot(t, 1 - Sx - Ix, "C2", label="R")
        if v == "-1.0":
            tt = np.linspace(0, 60, 600)
            ax.plot(tt, sol.sol(tt)[0], "k--", lw=1, label="Kermack–McKendrick")
            ax.plot(tt, sol.sol(tt)[1], "k--", lw=1)
        ax.set_title(f"{tit}   (R₀ = 3, k = 2)")
        ax.set_xlabel(r"tiempo / $\tau$")
        ax.set_xlim(0, min(t[-1], 80))
    axs[0].set_ylabel("fracción de la población")
    axs[0].legend()
    fig.tight_layout()
    fig.savefig(FIG / "fig1_curvas_SIR.png")
    plt.close(fig)

# ---------- Fig 2: tamaño final vs movilidad ----------
base = load("A_k2_Dr1.npz")
if base is not None:
    fig, axs = plt.subplots(1, 3, figsize=(17, 4.6), sharey=True)
    ax = axs[0]
    x, med, q1, q3 = curva_A(base)
    A = base["res"][..., 0]
    for i in range(len(x)):
        ax.plot(np.full(A.shape[1], x[i]), A[i], ".", color="C0", alpha=0.15, ms=4)
    ax.errorbar(x, med, yerr=[med - q1, q3 - med], fmt="o-", color="C0", capsize=3, label="simulación (mediana y cuartiles)")
    ax.axhline(kmk_final_size(3.0), color="k", ls="--", label="Kermack–McKendrick, R₀ = 3")
    ax.set_title("Base: k = 2, R₀ = 3, D_r·τ = 1")
    ax.set_ylabel("tamaño final A")
    ax.legend(loc="center left", fontsize=10)
    eje_v(ax)
    print("BASE  v*   mediana A   duración media")
    for i in range(len(x)):
        print(f"  {x[i]:8.2f}  {med[i]:.3f}  [{q1[i]:.3f},{q3[i]:.3f}]  dur={base['res'][i,:,3].mean():.0f}  durmax={base['res'][i,:,3].max():.0f}")
    print("v* mitad base:", v_mitad(base))

    ax = axs[1]
    for name, lab, c in [("A_k2_Dr0.npz", "D_r·τ = 0 (balístico)", "C1"), ("A_k2_Dr1.npz", "D_r·τ = 1", "C0"), ("A_k2_Dr10.npz", "D_r·τ = 10", "C2"),
                         ("A_k2_Dr1_N40000.npz", "D_r·τ = 1, N = 40000", "k")]:
        dd = load(name)
        if dd is None:
            continue
        x, med, q1, q3 = curva_A(dd)
        ax.plot(x, med, "o-" if c != "k" else "x:", color=c, label=lab, ms=5)
        print(name, "v* mitad:", round(v_mitad(dd), 2))
    ax.axhline(kmk_final_size(3.0), color="k", ls="--")
    ax.set_title("¿Depende del ruido angular y de N?  (k = 2, R₀ = 3)")
    ax.legend(fontsize=10)
    eje_v(ax)

    ax = axs[2]
    for name, lab, c in [("A_k2_Dr1.npz", "k = 2, R₀ = 3", "C0"), ("A_k6_Dr1.npz", "k = 6, R₀ = 3", "C4"), ("A_k12_Dr1.npz", "k = 12, R₀ = 3", "C5"),
                         ("A_k2_Dr1_R06.npz", "k = 2, R₀ = 6", "C3")]:
        dd = load(name)
        if dd is None:
            continue
        x, med, q1, q3 = curva_A(dd)
        ax.plot(x, med / kmk_final_size(float(dd["R0"])), "o-", color=c, label=lab, ms=5)
        print(name, "v* mitad:", round(v_mitad(dd), 2), " A(v=0)=", round(med[0], 3), " min A=", round(med.min(), 3), "en v*=", x[np.argmin(med)])
    ax.axhline(1, color="k", ls="--")
    ax.set_title("¿Depende de k y de R₀?  (A / A de campo medio)")
    ax.legend(fontsize=10)
    eje_v(ax)
    fig.tight_layout()
    fig.savefig(FIG / "fig2_tamano_final_vs_movilidad.png")
    plt.close(fig)

# ---------- Fig 4: R0 de primera generación ----------
r0emp = {}
for name, c in [("k2_Dr1", "C0"), ("k6_Dr1", "C4")]:
    dd = load(f"C_{name}.npz")
    if dd is None:
        continue
    r0emp[name] = (xs(dd["vs"]), dd["sec"].mean(1), dd["sec"].std(1) / np.sqrt(dd["sec"].shape[1]))
if r0emp:
    fig, ax = plt.subplots(figsize=(7, 4.6))
    for name, c, k in [("k2_Dr1", "C0", 2.0), ("k6_Dr1", "C4", 6.0)]:
        if name not in r0emp:
            continue
        x, m, e = r0emp[name]
        ax.errorbar(x, m, yerr=e, fmt="o-", color=c, capsize=3, label=f"simulación, k = {k:.0f}")
        b = 3.0 / k
        ax.axhline(k * b / (b + 1), color=c, ls=":", lw=1)
        print("R0 emp", name, np.round(m, 2))
    ax.axhline(3.0, color="k", ls="--", label="campo medio: kβ/γ = 3")
    ax.set_ylabel("contagios del primer infectado")
    ax.set_title("R₀ de primera generación  (punteado: kβ/(β+γ), límite quieto)")
    ax.legend(fontsize=10)
    eje_v(ax)
    fig.tight_layout()
    fig.savefig(FIG / "fig4_R0_empirico.png")
    plt.close(fig)


# ---------- Fig 3: umbral de vacunación ----------
def umbral(ps, med):
    if med[0] < UMBRAL_A:
        return 0.0
    for j in range(1, len(ps)):
        if med[j] < UMBRAL_A <= med[j - 1]:
            return ps[j - 1] + (med[j - 1] - UMBRAL_A) / (med[j - 1] - med[j]) * (ps[j] - ps[j - 1])
    return np.nan


for name, k in [("k2_Dr1", 2.0), ("k6_Dr1", 6.0)]:
    dd = load(f"B_{name}.npz")
    if dd is None:
        continue
    vs, ps = dd["vs"], dd["ps"]
    med = np.median(dd["res"][..., 0], 2)
    x = xs(vs)
    pc = np.array([umbral(ps, med[i]) for i in range(len(vs))])
    fig, axs = plt.subplots(1, 2, figsize=(14, 4.8))
    ax = axs[0]
    cm = plt.cm.viridis(np.linspace(0, 0.95, len(vs)))
    for i in range(len(vs)):
        ax.plot(ps, med[i], "o-", ms=3, color=cm[i], label="bien mezclado" if vs[i] < 0 else f"v* = {vs[i]:g}")
    pp = np.linspace(0, 0.84, 200)
    ax.plot(pp, [kmk_final_size(3.0, 1 - p) for p in pp], "k--", label="Kermack–McKendrick")
    ax.axhline(UMBRAL_A, color="gray", lw=0.8)
    ax.axvline(1 - 1 / 3, color="k", lw=0.8, ls=":")
    ax.set_xlabel("fracción vacunada p")
    ax.set_ylabel("tamaño final A (mediana)")
    ax.set_title(f"k = {k:.0f}, R₀ = 3")
    ax.legend(fontsize=8, ncol=2)
    ax = axs[1]
    ax.plot(x, pc, "o-", color="C3", label=f"umbral simulado (A < {UMBRAL_A})")
    ax.axhline(1 - 1 / 3, color="k", ls="--", label="1 − 1/R₀  (campo medio)")
    if name in r0emp:
        xe, me, _ = r0emp[name]
        ax.plot(xe, np.clip(1 - 1 / me, 0, 1), "s:", color="C0", ms=4, label="1 − 1/R₀ de primera generación")
    ax.set_ylabel("umbral de vacunación p_c")
    ax.set_ylim(-0.03, 0.8)
    ax.legend(fontsize=10)
    eje_v(ax)
    fig.tight_layout()
    fig.savefig(FIG / f"fig3_umbral_vacunacion_{name}.png")
    plt.close(fig)
    print("UMBRAL", name)
    for i in range(len(vs)):
        print(f"  v*={x[i]:7.1f}  p_c={pc[i]:.3f}   A(p=0)={med[i,0]:.3f}")

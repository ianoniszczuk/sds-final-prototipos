"""Análisis de los barridos: P_ext contra M, efecto del corte temporal, tamaño y tribu débil."""
import os, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

MC_PAPER = 4.5e-4


def load(name):
    return np.genfromtxt(f"data/{name}.csv", delimiter=",", names=True)


def wilson(k, n, z=1.0):
    """Intervalo de Wilson (≈ 1 sigma) para una proporción k/n."""
    p = k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return p, c - h, c + h


def pext_curve(d, frac=1.0):
    """P_ext(t = frac*N) para cada M. Devuelve M, p, lo, hi, n."""
    out = []
    for M in np.unique(d["M"]):
        s = d[d["M"] == M]
        N = s["L"][0] ** 2
        k = np.sum((s["t_ext"] >= 0) & (s["t_ext"] <= frac * N))
        out.append((M, *wilson(k, len(s)), len(s)))
    return np.array(out).T


def m50(M, p):
    """M donde P_ext cruza 0,5 (interpolación lineal en log M)."""
    i = np.argmax(p >= 0.5)
    if i == 0 or p[i] < 0.5:
        return np.nan
    x0, x1 = np.log(M[i - 1]), np.log(M[i])
    return np.exp(x0 + (0.5 - p[i - 1]) / (p[i] - p[i - 1]) * (x1 - x0))


d = load("tamano")
if os.path.exists("data/grande.csv"):
    g = load("grande")
    d = np.concatenate([d, g])
Ls = np.unique(d["L"]).astype(int)

# 1. P_ext(M) por tamaño
fig, a = plt.subplots(figsize=(7.5, 5))
print("L   n   M_50     P_ext por M")
for L in Ls:
    M, p, lo, hi, n = pext_curve(d[d["L"] == L])
    a.errorbar(M, p, np.clip([p - lo, hi - p], 0, None), fmt="o-", capsize=3, ms=4, label=f"L = {L} (n = {int(n.min())})")
    print(L, int(n.min()), f"{m50(M, p):.2e}", np.round(p, 2))
a.axvline(MC_PAPER, color="gray", ls="--", label="M_c del paper (4,5·10⁻⁴)")
a.set_xscale("log"); a.set_xlabel("movilidad M = 2ε/N"); a.set_ylabel("P_ext (t = N generaciones)")
a.legend(fontsize=9); fig.tight_layout(); fig.savefig("figs/extincion.png", dpi=130); plt.close(fig)

# 2. Dependencia con el tiempo de corte (L = 100)
fig, a = plt.subplots(figsize=(7.5, 5))
print("\nL=100: M_50 según corte")
for fr in [1 / 16, 1 / 4, 1 / 2, 1.0]:
    M, p, lo, hi, n = pext_curve(d[d["L"] == 100], fr)
    a.errorbar(M, p, np.clip([p - lo, hi - p], 0, None), fmt="o-", capsize=3, ms=4, label=f"corte t = {fr:g}·N")
    print(f"  corte {fr:g} N: M_50 = {m50(M, p):.2e}")
a.axvline(MC_PAPER, color="gray", ls="--")
a.set_xscale("log"); a.set_xlabel("movilidad M"); a.set_ylabel("P_ext(t ≤ corte)"); a.set_title("L = 100: efecto del tiempo de corte")
a.legend(); fig.tight_layout(); fig.savefig("figs/corte.png", dpi=130); plt.close(fig)

# 3. Mediana del tiempo de extinción / N
fig, a = plt.subplots(figsize=(7.5, 5))
for L in Ls:
    s = d[d["L"] == L]; N = L * L; xs, ys = [], []
    for M in np.unique(s["M"]):
        t = s["t_ext"][s["M"] == M]
        if np.mean(t >= 0) > 0.5:  # la mediana existe solo si se extinguió más de la mitad
            xs.append(M); ys.append(np.median(np.where(t < 0, np.inf, t)) / N)
    a.plot(xs, ys, "o-", ms=4, label=f"L = {L}")
a.axvline(MC_PAPER, color="gray", ls="--")
a.set_xscale("log"); a.set_yscale("log"); a.set_xlabel("movilidad M"); a.set_ylabel("mediana de T_ext / N")
a.set_title("Tiempo de extinción (solo donde se extingue más de la mitad)")
a.legend(); fig.tight_layout(); fig.savefig("figs/tiempo_extincion.png", dpi=130); plt.close(fig)

# 4. Tribu débil: quién sobrevive
if os.path.exists("data/debil.csv"):
    w = load("debil"); base = d[d["L"] == 100]
    Ms = np.unique(w["M"]); fig, ax = plt.subplots(1, len(Ms), figsize=(13, 4), sharey=True)
    print("\nTribu débil (L=100): fracción [coexisten, gana A, gana B, gana C]")
    for a, M in zip(ax, Ms):
        ss = list(np.unique(w["s_A"])) + [1.0]; fr = []
        for s in ss:
            x = w[(w["M"] == M) & (w["s_A"] == s)] if s < 1 else base[np.isclose(base["M"], M)]
            fr.append([np.mean(x["surv"] == k) for k in range(4)])
            print(f"  M={M:g} s={s:g} n={len(x)}:", np.round(fr[-1], 2))
        fr = np.array(fr); bot = np.zeros(len(ss))
        for k, (lab, c) in enumerate(zip(["coexisten", "gana A (débil)", "gana B", "gana C"], ["lightgray", "#e6194b", "#f5d033", "#3c78d8"])):
            a.bar(range(len(ss)), fr[:, k], bottom=bot, color=c, label=lab); bot += fr[:, k]
        a.set_xticks(range(len(ss))); a.set_xticklabels([f"{s:g}" for s in ss]); a.set_xlabel("σ_A (tasa de selección de A)")
        a.set_title(f"M = {M:g}")
    ax[0].set_ylabel("fracción de realizaciones (t = N)"); ax[0].legend(fontsize=8)
    fig.suptitle("L = 100: resultado según la debilidad de A (σ_B = σ_C = 1)"); fig.tight_layout()
    fig.savefig("figs/debil_sobreviviente.png", dpi=130); plt.close(fig)

if os.path.exists("data/debil_M.csv"):
    w = load("debil_M"); fig, a = plt.subplots(figsize=(7.5, 5))
    for dat, lab in [(d[d["L"] == 100], "σ_A = 1 (simétrico)"), (w, "σ_A = 0,5")]:
        M, p, lo, hi, n = pext_curve(dat)
        a.errorbar(M, p, np.clip([p - lo, hi - p], 0, None), fmt="o-", capsize=3, ms=4, label=f"{lab}, M_50 = {m50(M, p):.1e}")
    a.set_xscale("log"); a.set_xlabel("movilidad M"); a.set_ylabel("P_ext (t = N)"); a.set_title("L = 100: ¿se corre la transición con una tribu débil?")
    a.legend(); fig.tight_layout(); fig.savefig("figs/debil_transicion.png", dpi=130); plt.close(fig)
    print("\ns=0.5, quién gana cuando hay extinción:", [int(np.sum(w["surv"] == k)) for k in (1, 2, 3)])

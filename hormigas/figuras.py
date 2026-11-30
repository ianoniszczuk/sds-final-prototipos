"""Figuras del prototipo a partir de datos/*.json."""
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams.update({"font.size": 11, "axes.grid": True, "grid.alpha": 0.3,
                     "axes.spines.top": False, "axes.spines.right": False})
XL = {"eta": "ruido angular η (rad)", "p": "probabilidad de error p"}
N, V = 200, 1.0


def cargar(nombre):
    return json.load(open(f"datos/{nombre}.json"))


def curva(out, et, campo):
    sel = [o for o in out if o["etiqueta"] == et]
    xs = sorted({o["ruido"] for o in sel})
    m, e = [], []
    for x in xs:
        v = np.array([o[campo] for o in sel if o["ruido"] == x], float)
        v = v[~np.isnan(v)]
        m.append(v.mean() if v.size else np.nan)
        e.append(v.std(ddof=1) / np.sqrt(v.size) if v.size > 1 else 0.0)
    return np.array(xs), np.array(m), np.array(e)


def piso(out, et="piso_Q6"):
    v = [o["R"] for o in out if o["etiqueta"] == et]
    return float(np.mean(v)) if v else None


def fig_recoleccion(out, Q=6, nombre="fig1_recoleccion", pref="din"):
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
    for ax, modo in zip(axs, ("eta", "p")):
        for en, col, lab in (("todo", "C3", "ruido en todo el rastro"),
                             ("salida", "C0", "ruido solo al salir del hormiguero")):
            x, m, e = curva(out, f"{pref}_Q{Q}_{en}_{modo}", "R")
            ax.errorbar(x, m, e, marker="o", ms=4, capsize=2, color=col, label=f"dos fuentes, {lab}")
            x, m, e = curva(out, f"una_{en}_{modo}", "R")
            if len(x):
                ax.errorbar(x, m, e, marker="s", ms=3, capsize=2, color=col, ls="--", alpha=0.6,
                            label=f"control una fuente, {lab}")
        pz = piso(out)
        if pz is not None:
            ax.axhline(pz, color="gray", ls=":", label="piso sin feromona")
        ax.set_xlabel(XL[modo])
        ax.set_title(f"Definición {'1 (η)' if modo == 'eta' else '2 (p)'}")
    axs[0].set_ylabel("recolección R (comida / paso)")
    axs[1].legend(fontsize=7.5, loc="upper right")
    fig.suptitle(f"Recolección contra ruido — q₂/q₁ = {Q}, d₂/d₁ = 2, N = {N}"
                 + (" (la fuente rica aparece en t = 4000)" if pref == "din" else " (ambas fuentes desde t = 0)"))
    fig.tight_layout()
    fig.savefig(f"figuras/{nombre}.png", dpi=140)
    plt.close(fig)


def fig_phi_chi(out, Q=6, nombre="fig2_phi_chi", pref="din"):
    fig, axs = plt.subplots(3, 2, figsize=(11, 9), sharex="col")
    for j, modo in enumerate(("eta", "p")):
        for en, col in (("todo", "C3"), ("salida", "C0")):
            et = f"{pref}_Q{Q}_{en}_{modo}"
            x, m, e = curva(out, et, "phi")
            axs[0, j].errorbar(x, m, e, marker="o", ms=4, capsize=2, color=col, label=en)
            sel = [o for o in out if o["etiqueta"] == et]
            axs[0, j].scatter([o["ruido"] for o in sel], [o["phi"] for o in sel], s=8, color=col, alpha=0.35)
            x, m, e = curva(out, et, "chi")
            axs[1, j].errorbar(x, m, e, marker="o", ms=4, capsize=2, color=col, label=en)
            xs = sorted({o["ruido"] for o in sel})
            vb = [N * np.var([o["phi"] for o in sel if o["ruido"] == x]) for x in xs]
            axs[2, j].plot(xs, vb, marker="o", ms=4, color=col, label=en)
        axs[0, j].set_title(f"Definición {'1 (η)' if modo == 'eta' else '2 (p)'}")
        axs[2, j].set_xlabel(XL[modo])
        axs[1, j].set_yscale("log")
    axs[0, 0].set_ylabel("Φ (fracción de entregas desde la rica)")
    axs[1, 0].set_ylabel("χ = N·Var temporal de Φ")
    axs[2, 0].set_ylabel("N·Var de Φ entre realizaciones")
    axs[0, 0].legend(title="ruido en", fontsize=8)
    fig.suptitle(f"Parámetro de orden y susceptibilidad — q₂/q₁ = {Q} (puntos chicos: realizaciones)")
    fig.tight_layout()
    fig.savefig(f"figuras/{nombre}.png", dpi=140)
    plt.close(fig)


def fig_calidades(out, en="salida", nombre="fig3_calidades"):
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.2))
    for ax, modo in zip(axs, ("eta", "p")):
        for Q, col in ((4, "C2"), (6, "C0"), (12, "C4")):
            x, m, e = curva(out, f"din_Q{Q}_{en}_{modo}", "R")
            if len(x):
                ax.errorbar(x, m / m[0], e / m[0], marker="o", ms=4, capsize=2, color=col,
                            label=f"q₂/q₁ = {Q}")
        ax.axhline(1, color="k", lw=0.8)
        ax.set_xlabel(XL[modo])
        ax.set_title(f"Definición {'1 (η)' if modo == 'eta' else '2 (p)'}")
    axs[0].set_ylabel("R(ruido) / R(0)")
    axs[0].legend()
    fig.suptitle(f"¿El máximo sobrevive al cambiar q₂/q₁? (ruido en: {en})")
    fig.tight_layout()
    fig.savefig(f"figuras/{nombre}.png", dpi=140)
    plt.close(fig)


if __name__ == "__main__":
    out = cargar("exp2_principal")
    fig_recoleccion(out)
    fig_recoleccion(out, nombre="fig1b_recoleccion_estatico", pref="est")
    fig_phi_chi(out)
    fig_phi_chi(out, Q=12, nombre="fig2b_phi_chi_Q12")
    fig_recoleccion(out, Q=12, nombre="fig1c_recoleccion_Q12")
    fig_recoleccion(out, Q=4, nombre="fig1d_recoleccion_Q4")
    fig_calidades(out)
    fig_calidades(out, en="todo", nombre="fig3b_calidades_todo")
    print("ok")


def fig_variantes():
    a = cargar("exp2_principal")
    b = cargar("exp3_variantes")
    fig, axs = plt.subplots(1, 3, figsize=(14, 4.2))
    for Q, col in ((4, "C2"), (6, "C0")):
        x, m, e = curva(b, f"prop_Q{Q}_p", "R")
        axs[0].errorbar(x, m, e, marker="o", ms=4, capsize=2, color=col, label=f"proporcional, q₂/q₁ = {Q}")
        x, m, e = curva(a, f"din_Q{Q}_salida_p", "R")
        axs[0].errorbar(x, m, e, marker="s", ms=3, capsize=2, color=col, ls="--", alpha=0.6, label=f"máximo, q₂/q₁ = {Q}")
    axs[0].set_title("Regla de elección en el hormiguero (def. 2)")
    axs[0].set_xlabel(XL["p"]); axs[0].set_ylabel("recolección R"); axs[0].legend(fontsize=8)
    for ax, modo in zip(axs[1:], ("eta", "p")):
        x, m, e = curva(a, f"din_Q12_salida_{modo}", "R")
        ax.errorbar(x, m, e, marker="o", ms=4, capsize=2, color="C4", label="θ = 90°")
        x, m, e = curva(b, f"theta180_Q12_{modo}", "R")
        ax.errorbar(x, m, e, marker="s", ms=4, capsize=2, color="C1", label="θ = 180°")
        ax.set_title(f"Ángulo entre fuentes, def. {'1 (η)' if modo == 'eta' else '2 (p)'}, q₂/q₁ = 12")
        ax.set_xlabel(XL[modo]); ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig("figuras/fig5_variantes.png", dpi=140)
    plt.close(fig)


if __name__ == "__main__":
    fig_variantes()

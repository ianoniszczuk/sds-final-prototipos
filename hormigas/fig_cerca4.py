"""Análisis del barrido de confirmación (datos/cerca4.json)."""
import json
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

out = json.load(open("datos/cerca4.json"))
PS = sorted({o["p"] for o in out})
plt.rcParams.update({"font.size": 11, "axes.grid": True, "grid.alpha": 0.3, "axes.spines.top": False, "axes.spines.right": False})
XT = np.array(PS) + 0.002


def medidas(o, hasta):
    pm = np.array(o["por_min"], float)[:hasta]
    fin = pm[-10:]
    R = (fin[:, 0] + o["q2"] * fin[:, 1]).mean()
    phi = fin[:, 1].sum() / max(fin.sum(), 1)
    acum = (pm[:, 0] + o["q2"] * pm[:, 1]).sum() / hasta          # comida media por minuto en todo el horizonte
    tot = pm.sum(1); ph = np.where(tot > 0, pm[:, 1] / np.maximum(tot, 1), 0)
    sm = np.convolve(ph, np.ones(5) / 5, mode="same")
    arriba = np.nonzero(sm > 0.5)[0]
    t_mud = int(arriba[0]) if arriba.size and phi > 0.5 else None
    return R, phi, acum, t_mud


def sem(v):
    v = np.asarray(v, float)
    return v.std(ddof=1) / np.sqrt(len(v)) if len(v) > 1 else 0.0


fig, axs = plt.subplots(2, 3, figsize=(15, 8.2))
for fila, q2 in enumerate((4.0, 8.0)):
    print(f"== q2/q1 = {q2:g}   (n = semillas; R = comida/min en los últimos 10 min; acum = media en todo el horizonte)")
    for hasta, col, ls in ((60, "C1", "--"), (120, "C0", "-")):
        Rm, Re, Am, Ae, Fm, Fmud, Tm = [], [], [], [], [], [], []
        for p in PS:
            sel = [o for o in out if o["q2"] == q2 and o["p"] == p]
            M = [medidas(o, hasta) for o in sel]
            R = [m[0] for m in M]; A = [m[2] for m in M]; ph = [m[1] for m in M]
            tm = [m[3] for m in M if m[3] is not None]
            Rm.append(np.mean(R)); Re.append(sem(R)); Am.append(np.mean(A)); Ae.append(sem(A))
            Fm.append(np.mean(ph)); Fmud.append(np.mean([x > 0.5 for x in ph])); Tm.append(tm)
            print(f"  {hasta:3d} min  p={p:5.3f}  n={len(sel):2d}  R={np.mean(R):6.0f} ± {sem(R):4.0f}   acum={np.mean(A):6.0f} ± {sem(A):3.0f}"
                  f"   Phi={np.mean(ph):.2f}   mudadas={sum(x > 0.5 for x in ph):2d}/{len(sel)}"
                  f"   t_mud mediana={np.median(tm) if tm else float('nan'):5.0f} min [{min(tm) if tm else '-'}–{max(tm) if tm else '-'}]")
        Rm, Re, Am, Ae = map(np.array, (Rm, Re, Am, Ae))
        axs[fila, 0].errorbar(XT, Rm / Rm[0], Re / Rm[0], marker="o", ms=4, capsize=2, color=col, ls=ls, label=f"R final, horizonte {hasta} min")
        axs[fila, 1].plot(XT, Fmud, marker="o", ms=4, color=col, ls=ls, label=f"a los {hasta} min")
        if hasta == 120:
            axs[fila, 0].errorbar(XT, Am / Am[0], Ae / Am[0], marker="s", ms=4, capsize=2, color="C2", ls=":", label="comida acumulada en 120 min")
            for x, tm in zip(XT, Tm):
                if tm:
                    axs[fila, 2].scatter([x] * len(tm), np.array(tm) - 8, s=14, color="C0", alpha=0.6)
                    axs[fila, 2].plot([x * 0.85, x * 1.15], [np.median(tm) - 8] * 2, color="k", lw=2)
    axs[fila, 0].axhline(1, color="k", lw=0.8)
    axs[fila, 0].set_ylabel(f"q₂/q₁ = {q2:g}\nrelativo a p = 0")
    axs[fila, 1].set_ylabel("fracción de corridas mudadas (Φ > 0,5)"); axs[fila, 1].set_ylim(-0.05, 1.05)
    axs[fila, 2].set_ylabel("tiempo de mudanza desde que aparece F2 (min)")
    for ax in axs[fila]:
        ax.set_xscale("log"); ax.set_xticks(XT)
        ax.set_xticklabels([f"{p:g}".replace(".", ",") for p in PS], fontsize=8)
        ax.set_xlabel("probabilidad p de salir como exploradora")
    axs[fila, 0].legend(fontsize=8); axs[fila, 1].legend(fontsize=8)
n = len([o for o in out if o["q2"] == 8.0 and o["p"] == 0.02])
fig.suptitle(f"Confirmación (motor v2): d₁ = 1,5 m, d₂ = 3 m, N = 300, {n} semillas por punto, F2 aparece a los 8 min")
fig.tight_layout(); fig.savefig("figuras/fig9_v2_confirmacion.png", dpi=140)

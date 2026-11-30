"""Chequeos rápidos antes de los barridos."""
import time
import numpy as np
from sim import run, attack, kmk_final_size, params

P = params()
N, L, beta, gamma = P["N"], P["L"], P["beta"], P["gamma"]
dt, I0 = 0.05, 10
print(f"N={N} L={L:.1f} beta={beta} k=2 R0=3  KMcK A={kmk_final_size(3.0):.4f}")

t = time.time()
run(200, 20.0, 1.0, 1.0, beta, gamma, dt, 0.0, 5, 5.0, 0, False, False)
print("compilación", round(time.time() - t, 1), "s")

for nombre, v, tele in [("teleport", 0.0, True), ("v=30", 30.0, False), ("v=1", 1.0, False), ("v=0", 0.0, False)]:
    t = time.time()
    A = []
    for s in range(8):
        ever, nvac, sS, sI, _ = run(N, L, v, 1.0, beta, gamma, dt, 0.0, I0, 400.0, s, tele, False)
        A.append(attack(ever, nvac, N, I0))
    print(f"{nombre:9s} A = {np.mean(A):.4f} ± {np.std(A):.4f}   ({(time.time()-t)/8:.2f} s/corrida, dur {len(sS)*dt:.0f} tau)")

# sensibilidad a dt en el control
for dt2 in (0.1, 0.05, 0.02):
    A = [attack(*run(N, L, 0.0, 1.0, beta, gamma, dt2, 0.0, I0, 400.0, s, True, False)[:2], N, I0) for s in range(6)]
    print(f"teleport dt={dt2}: A = {np.mean(A):.4f}")

# R0 de primera generación en los dos límites: teoría 1.2 (v=0) y 3 (bien mezclado)
for nombre, v, tele in [("v=0", 0.0, False), ("teleport", 0.0, True)]:
    sec = [run(1000, np.sqrt(1000 * np.pi / 2), v, 1.0, beta, gamma, dt, 0.0, 1, 100.0, s, tele, True)[4] for s in range(3000)]
    print(f"R0 empírico {nombre}: {np.mean(sec):.3f} ± {np.std(sec)/np.sqrt(len(sec)):.3f}")

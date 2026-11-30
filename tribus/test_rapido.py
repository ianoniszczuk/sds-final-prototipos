"""Chequeos rápidos del motor: consistencia de contadores, velocidad, densidades."""
import time, numpy as np
from rps import run
run(20, 1e-4, 0, t_max=5)  # compila
t0 = time.time(); r = run(100, 1e-4, 1, t_max=1000); dt = time.time() - t0
N = 100 * 100; eps = 1e-4 * N / 2
print(f"L=100 M=1e-4 t=1000: {dt:.2f}s, {1000*N*(2+eps)/dt/1e6:.0f} M pasos/s, t_ext={r['t_ext']}")
g = r['grid']; s = r['samples']
print("contadores finales vs grilla:", s[-1, 1:], [(g == k).sum() for k in (1, 2, 3)])
print("densidad media A,B,C (t>200):", (s[s[:, 0] > 200, 1:].mean(axis=0) / N).round(3), " (campo medio: 0.25)")
for M in (3e-5, 4.5e-4, 3e-3):
    t0 = time.time(); r = run(100, M, 2); print(f"L=100 M={M:g}: t_ext={r['t_ext']:.0f} surv={r['surv']} ({time.time()-t0:.1f}s)")

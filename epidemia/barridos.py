"""Barridos del prototipo. Guarda todo en resultados/*.npz.

A) tamaño final vs movilidad, a igual R0 de campo medio (variantes de D_r y k)
B) umbral de vacunación vs movilidad
C) R0 de primera generación vs movilidad
D) curvas S, I, R
"""
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from sim import run, attack, params

OUT = Path(__file__).parent / "resultados"
OUT.mkdir(exist_ok=True)
DT, I0, TMAX = 0.05, 10, 3000.0
TELE = -1.0  # marca para el control bien mezclado


def one(a):
    k, R0, N, v, Dr, p, seed = a
    P = params(k, R0, N)
    ever, nvac, sS, sI, _ = run(N, P["L"], max(v, 0.0), Dr, P["beta"], P["gamma"], DT, p, I0, TMAX, seed, v == TELE, False)
    return attack(ever, nvac, N, I0), sI.max() / N, np.argmax(sI) * DT, (len(sI) - 1) * DT


def one_r0(a):
    k, R0, v, Dr, seed = a
    P = params(k, R0, 1500)
    return run(1500, P["L"], max(v, 0.0), Dr, P["beta"], P["gamma"], DT, 0.0, 1, 200.0, seed, v == TELE, True)[4]


def sweepA(pool, name, k, R0, Dr, N=10000, reps=40):
    vs = np.concatenate([[0.0], np.logspace(-1, 2.5, 22), [TELE]])
    jobs = [(k, R0, N, v, Dr, 0.0, 1000 * i + s) for i, v in enumerate(vs) for s in range(reps)]
    res = np.array(pool.map(one, jobs, chunksize=4)).reshape(len(vs), reps, 4)
    np.savez(OUT / f"A_{name}.npz", vs=vs, res=res, k=k, R0=R0, Dr=Dr, N=N)
    print("A", name, "listo; duración máx", res[..., 3].max(), flush=True)


def sweepB(pool, name, k, R0, Dr, N=10000, reps=24):
    vs = np.array([0.5, 1.0, 2.0, 3.0, 5.0, 8.0, 12.0, 20.0, 50.0, 150.0, TELE])
    ps = np.arange(0.0, 0.85, 0.025)
    jobs = [(k, R0, N, v, Dr, p, 7919 * i + 101 * j + s) for i, v in enumerate(vs) for j, p in enumerate(ps) for s in range(reps)]
    res = np.array(pool.map(one, jobs, chunksize=8)).reshape(len(vs), len(ps), reps, 4)
    np.savez(OUT / f"B_{name}.npz", vs=vs, ps=ps, res=res, k=k, R0=R0, Dr=Dr, N=N)
    print("B", name, "listo", flush=True)


def sweepC(pool, name, k, R0, Dr, reps=6000):
    vs = np.concatenate([[0.0], np.logspace(-1, 2.5, 15), [TELE]])
    jobs = [(k, R0, v, Dr, 31 * i + s) for i, v in enumerate(vs) for s in range(reps)]
    res = np.array(pool.map(one_r0, jobs, chunksize=200)).reshape(len(vs), reps)
    np.savez(OUT / f"C_{name}.npz", vs=vs, sec=res, k=k, R0=R0, Dr=Dr)
    print("C", name, "listo", flush=True)


def curvas(dt=0.01):
    # dt más chico que en los barridos: el paso 0,05 no cambia el tamaño final
    # pero atrasa ~10 % la tasa de crecimiento inicial (se ve contra la ODE).
    P = params(2.0, 3.0, 20000)
    d = {}
    for v in (TELE, 100.0, 20.0, 8.0, 4.0):
        _, _, sS, sI, _ = run(20000, P["L"], max(v, 0.0), 1.0, P["beta"], P["gamma"], dt, 0.0, 20, 400.0, 5, v == TELE, False)
        d[f"S_{v}"] = sS / 20000
        d[f"I_{v}"] = sI / 20000
    np.savez(OUT / "D_curvas.npz", dt=dt, **d)
    print("D listo", flush=True)


if __name__ == "__main__":
    que = sys.argv[1:] or ["base", "var"]
    with Pool(9) as pool:
        if "base" in que:
            curvas()
            sweepA(pool, "k2_Dr1", 2.0, 3.0, 1.0)
            sweepC(pool, "k2_Dr1", 2.0, 3.0, 1.0)
            sweepB(pool, "k2_Dr1", 2.0, 3.0, 1.0)
        if "var" in que:
            sweepA(pool, "k2_Dr0", 2.0, 3.0, 0.0)
            sweepA(pool, "k2_Dr10", 2.0, 3.0, 10.0)
            sweepA(pool, "k6_Dr1", 6.0, 3.0, 1.0)
            sweepA(pool, "k12_Dr1", 12.0, 3.0, 1.0)
            sweepA(pool, "k2_Dr1_R06", 2.0, 6.0, 1.0)
            sweepA(pool, "k2_Dr1_N40000", 2.0, 3.0, 1.0, N=40000, reps=12)
            sweepC(pool, "k6_Dr1", 6.0, 3.0, 1.0)
            sweepB(pool, "k6_Dr1", 6.0, 3.0, 1.0)

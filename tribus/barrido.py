"""Barridos del prototipo. Uso: python barrido.py {tamano|debil|debil_M} [procesos]
Cada fila del CSV es una realización: L, M, s_A, seed, t_ext (-1 = sin extinción hasta t=N), surv.
"""
import sys, csv, itertools
from multiprocessing import Pool
from rps import run

MS = [1e-5, 3e-5, 1e-4, 1.5e-4, 2e-4, 3e-4, 4.5e-4, 6e-4, 8e-4, 1.2e-3, 2e-3, 3e-3]
CONFIGS = {
    # (L, lista de M, lista de s_A, realizaciones)
    "tamano": [(30, MS, [1.0], 400), (50, MS, [1.0], 300), (100, MS, [1.0], 100), (150, MS, [1.0], 40)],
    "debil": [(100, [1e-4, 4.5e-4, 2e-3], [0.3, 0.5, 0.7, 0.85], 100)],
    "debil_M": [(100, MS, [0.5], 60)],
    "grande": [(200, [2e-4, 3e-4, 4.5e-4, 6e-4, 8e-4], [1.0], 24)],
}

def job(a):
    L, M, s, seed = a
    r = run(L, M, seed, s_A=s, n_samples=1)
    return L, M, s, seed, r["t_ext"], r["surv"]

if __name__ == "__main__":
    name = sys.argv[1]
    nproc = int(sys.argv[2]) if len(sys.argv) > 2 else 8
    jobs = []
    for L, Ms, ss, n in CONFIGS[name]:
        for (im, M), (is_, s) in itertools.product(enumerate(Ms), enumerate(ss)):
            jobs += [(L, M, s, 1000003 * L + 10007 * im + 101 * is_ + k * 7919 + 1) for k in range(n)]
    with Pool(nproc) as p, open(f"data/{name}.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["L", "M", "s_A", "seed", "t_ext", "surv"])
        for i, row in enumerate(p.imap_unordered(job, jobs, chunksize=4)):
            w.writerow(row)
            if i % 200 == 0: f.flush(); print(i, "/", len(jobs), flush=True)
    print("listo", name)

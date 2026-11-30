"""Control: mismo modelo con el generador de numpy (Mersenne Twister de numba) en vez de xorshift.
Si P_ext coincide con barrido.py, el corrimiento de la transición no es un artefacto del generador."""
import sys, numpy as np
from multiprocessing import Pool
from numba import njit

@njit(cache=True)
def sim_ref(L, eps, t_max, seed):
    np.random.seed(seed)
    N = L * L
    g = np.random.randint(0, 4, N)
    cnt = np.zeros(4, np.int64)
    for i in range(N): cnt[g[i]] += 1
    R = eps + 2.0
    for step in range(np.int64(t_max * N * R)):
        i = np.random.randint(0, N); d = np.random.randint(0, 4); u = np.random.random() * R
        r = i // L; c = i % L
        if d == 0: c = (c + 1) % L
        elif d == 1: c = (c - 1) % L
        elif d == 2: r = (r + 1) % L
        else: r = (r - 1) % L
        j = r * L + c; si = g[i]; sj = g[j]
        if u < eps:
            g[i] = sj; g[j] = si
        elif si != 0:
            if u < eps + 1.0:
                if sj == 0: g[j] = si; cnt[si] += 1
            elif sj == si % 3 + 1:
                g[j] = 0; cnt[sj] -= 1
                if cnt[sj] == 0: return (step + 1) / (N * R)
    return -1.0

def job(a):
    L, M, seed = a
    return M, sim_ref(L, M * L * L / 2, float(L * L), seed)

if __name__ == "__main__":
    L = 100; jobs = [(L, M, 5000 + 31 * k + int(M * 1e7)) for M in (4.5e-4, 8e-4, 2e-3) for k in range(48)]
    with Pool(8) as p: res = np.array(p.map(job, jobs, chunksize=2))
    for M in np.unique(res[:, 0]):
        t = res[res[:, 0] == M, 1]; print(f"L={L} M={M:g}: P_ext = {np.mean(t >= 0):.2f} (n={len(t)})")

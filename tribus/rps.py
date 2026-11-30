"""Prototipo descartable: piedra, papel o tijera espacial (Reichenbach-Mobilia-Frey 2007).

Celda: 0 vacía, 1 = A, 2 = B, 3 = C.  A mata a B, B mata a C, C mata a A.
Tiempo físico: cada paso elemental avanza 1/(N*R), R = eps + mu + max(sigma).
"""
import numpy as np
from numba import njit


@njit(cache=True)
def simulate(grid, L, eps, sig, mu, t_max, seed, n_samples):
    """Evoluciona `grid` (uint8, tamaño L*L, se modifica) hasta t_max o primera extinción.

    Devuelve (t_ext, muerta, muestras). t_ext = -1 si no hubo extinción.
    muestras[k] = (t, nA, nB, nC) en n_samples tiempos equiespaciados.
    """
    N = L * L
    cnt = np.zeros(4, np.int64)
    for i in range(N):
        cnt[grid[i]] += 1
    sigmax = max(sig[1], max(sig[2], sig[3]))
    R = eps + mu + sigmax
    steps_total = np.int64(t_max * N * R)
    every = max(steps_total // n_samples, 1)
    samples = np.zeros((n_samples + 1, 4))
    ns = 0
    x = np.uint64(seed * 2654435761 + 88172645463325252)
    M32 = np.uint64(0xFFFFFFFF)
    for _ in range(20):
        x ^= x << np.uint64(13); x ^= x >> np.uint64(7); x ^= x << np.uint64(17)
    inv = 1.0 / 9007199254740992.0
    for step in range(steps_total):
        if step % every == 0 and ns <= n_samples:
            samples[ns, 0] = step / (N * R)
            samples[ns, 1] = cnt[1]; samples[ns, 2] = cnt[2]; samples[ns, 3] = cnt[3]
            ns += 1
        x ^= x << np.uint64(13); x ^= x >> np.uint64(7); x ^= x << np.uint64(17)
        i = np.int64(((x >> np.uint64(32)) * np.uint64(N)) >> np.uint64(32))
        d = np.int64((x >> np.uint64(20)) & np.uint64(3))
        x ^= x << np.uint64(13); x ^= x >> np.uint64(7); x ^= x << np.uint64(17)
        u = np.float64(x >> np.uint64(11)) * inv * R
        r = i // L
        c = i - r * L
        if d == 0:
            c = c + 1 if c < L - 1 else 0
        elif d == 1:
            c = c - 1 if c > 0 else L - 1
        elif d == 2:
            r = r + 1 if r < L - 1 else 0
        else:
            r = r - 1 if r > 0 else L - 1
        j = r * L + c
        si = grid[i]
        sj = grid[j]
        if u < eps:
            grid[i] = sj
            grid[j] = si
        elif si != 0:
            if u < eps + mu:
                if sj == 0:
                    grid[j] = si
                    cnt[si] += 1
                    cnt[0] -= 1
            elif u < eps + mu + sig[si]:
                if sj == si % 3 + 1:
                    grid[j] = 0
                    cnt[sj] -= 1
                    cnt[0] += 1
                    if cnt[sj] == 0:
                        return (step + 1) / (N * R), np.int64(sj), samples[:ns]
    return -1.0, np.int64(0), samples[:ns]


def initial_grid(L, seed):
    rng = np.random.default_rng(seed)
    return rng.integers(0, 4, size=L * L, dtype=np.uint8)


def run(L, M, seed, s_A=1.0, t_max=None, n_samples=200):
    """Una realización. M = 2*eps/N. Devuelve dict con T_ext, sobreviviente, serie y grilla final."""
    N = L * L
    eps = M * N / 2.0
    sig = np.array([0.0, s_A, 1.0, 1.0])
    grid = initial_grid(L, seed)
    if t_max is None:
        t_max = float(N)
    t_ext, dead, samples = simulate(grid, L, eps, sig, 1.0, t_max, seed + 1, n_samples)
    surv = int(dead % 3 + 1) if dead > 0 else 0  # sobrevive la presa de la extinta
    return dict(L=L, M=M, seed=seed, s_A=s_A, t_ext=t_ext, surv=surv,
                samples=samples, grid=grid.reshape(L, L))

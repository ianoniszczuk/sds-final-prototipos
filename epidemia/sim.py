"""Prototipo descartable: SIR con partículas móviles off-lattice.

Unidades: r = 1 (radio de contacto), tau = 1/gamma = 1 (período infeccioso medio).
Movimiento: rapidez constante v, dirección con difusión rotacional D_r
(Vicsek sin alineamiento). Vecinos por cell index method, bordes periódicos.
"""
import numpy as np
from numba import njit
from scipy.optimize import brentq

S, I, R, SEC = 0, 1, 2, 3  # SEC: contagiado por el caso índice (solo en modo index_only)


@njit(cache=True)
def run(N, L, v, Dr, beta, gamma, dt, p_vac, I0, tmax, seed, teleport, index_only):
    """Devuelve (infectados_alguna_vez, n_vacunados, serie_S, serie_I, secundarios_del_indice).

    teleport=True  -> posiciones re-sorteadas en cada paso (control bien mezclado).
    index_only=True -> solo contagia la partícula 0 y se corta cuando se recupera:
                       mide el R0 de primera generación.
    """
    np.random.seed(seed)
    r = 1.0
    M = int(L / r)
    cs = L / M
    x = np.random.random(N) * L
    y = np.random.random(N) * L
    th = np.random.random(N) * 2 * np.pi
    st = np.zeros(N, np.int64)

    nvac = int(round(p_vac * N))
    # las primeras nvac partículas están vacunadas (las posiciones ya son al azar)
    for i in range(nvac):
        st[i] = R
    if index_only:
        st[N - 1] = I
        idx = N - 1
        ninit = 1
    else:
        ninit = min(I0, N - nvac)
        for i in range(nvac, nvac + ninit):
            st[i] = I
        idx = -1

    nsteps = int(tmax / dt)
    serS = np.zeros(nsteps + 1, np.int64)
    serI = np.zeros(nsteps + 1, np.int64)
    nS = N - nvac - ninit
    nI = ninit
    serS[0] = nS
    serI[0] = nI
    ever = ninit
    sec = 0
    p_rec = 1.0 - np.exp(-gamma * dt)
    sig = np.sqrt(2.0 * Dr * dt)
    head = np.empty(M * M, np.int64)
    nxt = np.empty(N, np.int64)
    ninf = np.zeros(N, np.int64)
    step = 0
    while step < nsteps and nI > 0:
        step += 1
        # --- movimiento ---
        if teleport:
            for i in range(N):
                x[i] = np.random.random() * L
                y[i] = np.random.random() * L
        elif v > 0.0:
            for i in range(N):
                th[i] += sig * np.random.normal()
                x[i] = (x[i] + v * dt * np.cos(th[i])) % L
                y[i] = (y[i] + v * dt * np.sin(th[i])) % L
        # --- cell index method: lista de susceptibles ---
        for c in range(M * M):
            head[c] = -1
        for i in range(N):
            if st[i] == S:
                cx = int(x[i] / cs) % M
                cy = int(y[i] / cs) % M
                c = cx * M + cy
                nxt[i] = head[c]
                head[c] = i
                ninf[i] = 0
        # --- cada infectado cuenta para sus vecinos susceptibles ---
        for i in range(N):
            if st[i] != I:
                continue
            if index_only and i != idx:
                continue
            cx = int(x[i] / cs) % M
            cy = int(y[i] / cs) % M
            for ax in range(-1, 2):
                for ay in range(-1, 2):
                    c = ((cx + ax) % M) * M + (cy + ay) % M
                    j = head[c]
                    while j != -1:
                        dx = x[i] - x[j]
                        dy = y[i] - y[j]
                        if dx > 0.5 * L:
                            dx -= L
                        elif dx < -0.5 * L:
                            dx += L
                        if dy > 0.5 * L:
                            dy -= L
                        elif dy < -0.5 * L:
                            dy += L
                        if dx * dx + dy * dy < r * r:
                            ninf[j] += 1
                        j = nxt[j]
        # --- recuperación (sobre el estado al inicio del paso) ---
        for i in range(N):
            if st[i] == I and np.random.random() < p_rec:
                st[i] = R
                nI -= 1
        # --- contagio ---
        for i in range(N):
            if st[i] == S and ninf[i] > 0:
                if np.random.random() < 1.0 - np.exp(-beta * ninf[i] * dt):
                    nS -= 1
                    ever += 1
                    if index_only:
                        st[i] = SEC
                        sec += 1
                    else:
                        st[i] = I
                        nI += 1
        serS[step] = nS
        serI[step] = nI
        if index_only and st[idx] != I:
            break
    return ever, nvac, serS[: step + 1], serI[: step + 1], sec


def attack(ever, nvac, N, I0):
    """Fracción de los susceptibles iniciales que se contagió."""
    return (ever - I0) / max(N - nvac - I0, 1)


def kmk_final_size(R0, s0=1.0):
    """Tamaño final de Kermack-McKendrick entre los susceptibles iniciales:
    A = 1 - exp(-R0 * s0 * A), con s0 la fracción susceptible inicial."""
    Re = R0 * s0
    if Re <= 1.0:
        return 0.0
    return brentq(lambda a: a - 1 + np.exp(-Re * a), 1e-9, 1.0)


def params(k=2.0, R0=3.0, N=4000):
    """k = rho*pi*r^2 vecinos simultáneos; R0 = k*beta/gamma (campo medio)."""
    gamma = 1.0
    beta = R0 * gamma / k
    L = np.sqrt(N * np.pi / k)
    return dict(N=N, L=L, beta=beta, gamma=gamma)

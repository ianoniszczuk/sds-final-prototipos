"""Prototipo descartable: colonia de hormigas con una feromona y dos fuentes.

Modelo (ver BITACORA.md, etapa 2 y etapa 7 para las variantes):
  - N hormigas puntuales off-lattice, rapidez v, paso dt = 1.
  - Campo de feromona en grilla (dx = 1), depósito aditivo, evaporación exp.
  - Buscando: K sensores en cono; apunta al de mayor concentración + ruido.
  - Volviendo: recta al hormiguero, deposita q_i por paso.
  - En el hormiguero: elige salida mirando un anillo de 360°.

Ruido:  modo "eta": suma U[-eta/2, eta/2] a la dirección elegida.
        modo "p":   con probabilidad p, dirección uniforme en [0, 2pi).
"""
from dataclasses import dataclass, field
import numpy as np


@dataclass
class Params:
    N: int = 200
    L: float = 100.0
    v: float = 1.0
    d1: float = 15.0
    d2: float = 30.0
    q1: float = 1.0
    q2: float = 3.0
    theta: float = np.pi / 2      # ángulo entre fuentes visto desde el hormiguero
    r_f: float = 3.0              # radio de las fuentes
    r_h: float = 3.0              # radio del hormiguero
    lam: float = 0.01             # evaporación por paso
    D: float = 0.0                # difusión (0 = sin difusión)
    c_min: float = 0.05           # umbral de detección
    r_s: float = 3.0              # alcance de los sensores
    K: int = 7                    # sensores en el cono
    cone: float = np.pi / 3       # semiángulo del cono
    K_ring: int = 72              # sensores del anillo de salida
    sigma0: float = 0.1           # ruido de la caminata persistente (ancho total)
    modo: str = "eta"             # "eta" | "p"
    ruido: float = 0.0            # eta (rad) o p
    ruido_en: str = "todo"        # "todo" | "salida" (solo al elegir salida del hormiguero)
    feromona: bool = True         # False = piso sin feromona
    fuentes: tuple = (1, 2)       # fuentes activas
    t_on2: int = 0                # paso en que aparece la fuente 2
    eleccion: str = "max"         # "max" | "prop" (Deneubourg en el anillo)
    k_den: float = 0.5            # k de Deneubourg (modo "prop")
    n_den: float = 2.0            # exponente de Deneubourg
    T: int = 20000
    bin: int = 200                # pasos por ventana de registro
    seed: int = 0


def simular(P: Params, snapshot_at=None):
    rng = np.random.default_rng(P.seed)
    G = int(P.L)
    c = np.zeros((G, G))
    nest = np.array([P.L / 2, P.L / 2])
    src = np.array([
        nest + P.d1 * np.array([1.0, 0.0]),
        nest + P.d2 * np.array([np.cos(P.theta), np.sin(P.theta)]),
    ])
    q = np.array([P.q1, P.q2])

    N = P.N
    ang = rng.uniform(0, 2 * np.pi, N)
    pos = nest + (P.r_h + 0.01) * np.stack([np.cos(ang), np.sin(ang)], 1)
    carga = np.zeros(N, dtype=int)          # 0 = buscando; 1, 2 = vuelve de esa fuente
    t_ult = np.zeros(N)                     # último paso por el hormiguero

    # sensores: primero el frontal, así los empates favorecen seguir derecho
    offs = [0.0]
    for j in range(1, P.K // 2 + 1):
        a = P.cone * j / (P.K // 2)
        offs += [-a, a]
    offs = np.array(offs)
    ring = np.linspace(0, 2 * np.pi, P.K_ring, endpoint=False)
    r_ring = P.r_h + P.r_s

    nb = P.T // P.bin
    ent = np.zeros((nb, 2))                 # entregas por ventana y por fuente
    viajes_sin = 0
    snaps = {}

    def muestra(x, y):
        ix = np.clip(x.astype(int), 0, G - 1)
        iy = np.clip(y.astype(int), 0, G - 1)
        return c[iy, ix]

    def con_ruido(dir_rastro, n):
        """Aplica la definición de ruido a una dirección elegida por feromona."""
        if P.modo == "eta":
            return dir_rastro + rng.uniform(-P.ruido / 2, P.ruido / 2, n)
        azar = rng.random(n) < P.ruido
        return np.where(azar, rng.uniform(0, 2 * np.pi, n), dir_rastro)

    for t in range(P.T):
        activa = [1 in P.fuentes, (2 in P.fuentes) and t >= P.t_on2]
        bus = carga == 0
        ib = np.nonzero(bus)[0]

        # --- buscando: sensores ---
        if P.feromona and ib.size:
            a = ang[ib, None] + offs[None, :]
            sx = pos[ib, 0, None] + P.r_s * np.cos(a)
            sy = pos[ib, 1, None] + P.r_s * np.sin(a)
            cs = muestra(sx, sy)
            k = np.argmax(cs, 1)
            ve = cs[np.arange(ib.size), k] > P.c_min
            libre = ang[ib] + rng.uniform(-P.sigma0 / 2, P.sigma0 / 2, ib.size)
            guiada = ang[ib] + offs[k]
            if P.ruido_en == "todo":
                guiada = con_ruido(guiada, ib.size)
            ang[ib] = np.where(ve, guiada, libre)
        else:
            ang[ib] += rng.uniform(-P.sigma0 / 2, P.sigma0 / 2, ib.size)

        # --- buscando: si ve comida (a menos de r_s del borde), va directo ---
        for i in (0, 1):
            if activa[i]:
                dvec = src[i] - pos
                cerca = bus & (np.hypot(dvec[:, 0], dvec[:, 1]) < P.r_f + P.r_s)
                ang[cerca] = np.arctan2(dvec[cerca, 1], dvec[cerca, 0])

        # --- volviendo: recta al hormiguero y depósito ---
        iv = np.nonzero(~bus)[0]
        if iv.size:
            dv = nest - pos[iv]
            ang[iv] = np.arctan2(dv[:, 1], dv[:, 0])
            if P.feromona:
                ix = np.clip(pos[iv, 0].astype(int), 0, G - 1)
                iy = np.clip(pos[iv, 1].astype(int), 0, G - 1)
                np.add.at(c, (iy, ix), q[carga[iv] - 1])

        # --- movimiento y paredes ---
        pos[:, 0] += P.v * np.cos(ang)
        pos[:, 1] += P.v * np.sin(ang)
        for d in (0, 1):
            bajo = pos[:, d] < 0
            alto = pos[:, d] > P.L
            pos[bajo, d] = -pos[bajo, d]
            pos[alto, d] = 2 * P.L - pos[alto, d]
            rebote = bajo | alto
            if d == 0:
                ang[rebote] = np.pi - ang[rebote]
            else:
                ang[rebote] = -ang[rebote]

        # --- fuentes ---
        for i in (0, 1):
            if activa[i]:
                toca = bus & (np.hypot(*(pos - src[i]).T) < P.r_f)
                carga[toca] = i + 1

        # --- hormiguero ---
        en_h = np.hypot(*(pos - nest).T) < P.r_h
        ih = np.nonzero(en_h)[0]
        if ih.size:
            b = t // P.bin
            for i in (1, 2):
                ent[b, i - 1] += np.sum(carga[ih] == i)
            viajes_sin += np.sum(carga[ih] == 0)
            carga[ih] = 0
            t_ult[ih] = t
            # elección de salida en el anillo
            if P.feromona:
                cr = muestra(nest[0] + r_ring * np.cos(ring), nest[1] + r_ring * np.sin(ring))
                hay = cr.max() > P.c_min
            else:
                hay = False
            if hay:
                if P.eleccion == "max":
                    # promedio local para no depender de una sola celda
                    crs = cr + np.roll(cr, 1) + np.roll(cr, -1)
                    base = np.full(ih.size, ring[np.argmax(crs)])
                else:
                    w = (P.k_den + cr) ** P.n_den
                    base = ring[rng.choice(P.K_ring, ih.size, p=w / w.sum())]
                sal = con_ruido(base, ih.size)
            else:
                sal = rng.uniform(0, 2 * np.pi, ih.size)
            ang[ih] = sal
            pos[ih] = nest + (P.r_h + 0.01) * np.stack([np.cos(sal), np.sin(sal)], 1)

        # --- campo ---
        if P.feromona:
            c *= 1.0 - P.lam
            if P.D > 0:
                lap = (np.roll(c, 1, 0) + np.roll(c, -1, 0) + np.roll(c, 1, 1)
                       + np.roll(c, -1, 1) - 4 * c)
                c += P.D * lap

        if snapshot_at and t in snapshot_at:
            snaps[t] = (c.copy(), pos.copy(), carga.copy())

    return dict(ent=ent, q=q, src=src, nest=nest, snaps=snaps,
                viajes_sin=viajes_sin, t_ult=t_ult, P=P)


def resumen(res, frac_trans=0.5):
    """Observables escalares sobre la ventana estacionaria (segunda mitad)."""
    P = res["P"]
    ent = res["ent"]
    n0 = int(len(ent) * frac_trans)
    e = ent[n0:]
    R = (e @ res["q"]).sum() / (len(e) * P.bin)          # comida por paso
    tot = e.sum(1)
    ok = tot > 0
    phi_t = np.where(ok, e[:, 1] / np.maximum(tot, 1), np.nan)
    phi = np.nansum(e[:, 1]) / max(e.sum(), 1)
    chi = P.N * np.nanvar(phi_t) if ok.sum() > 2 else np.nan
    # tiempo de mudanza: primera ventana desde la que Phi > 0.5 de forma sostenida
    tot_all = ent.sum(1)
    phi_all = np.where(tot_all > 0, ent[:, 1] / np.maximum(tot_all, 1), 0.0)
    arriba = phi_all > 0.5
    t_mud = np.nan
    for b in range(len(arriba)):
        if arriba[b:].mean() > 0.9:
            t_mud = b * P.bin
            break
    return dict(R=R, phi=phi, chi=chi, t_mud=t_mud)

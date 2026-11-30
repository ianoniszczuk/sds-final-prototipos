"""Motor v2: reglas de AntSimulator (johnBuffer, MIT) reescritas en numpy y en metros.

Qué se copia de AntSimulator (archivo -> regla):
  ant.hpp      rapidez constante; al tocar comida o el hormiguero gira 180°;
               reloj interno que se pone en 0 al salir del hormiguero o de la
               comida; intensidad del marcador = I0 * exp(-k * reloj);
               autonomía: a 0,75 * A_max sin pasar por casa ni comida pasa a
               "volver a recargar"; a A_max se la retira y reaparece en casa.
  worker.hpp   cada T_dir: 32 muestras al azar en un cono de +-45° y hasta
               r_s; si una muestra cae en comida (buscando) o en el hormiguero
               (volviendo) va directo; si no, apunta a la de mayor intensidad;
               piso de intensidad 0,1 (sin marcadores => apunta a una muestra
               al azar: la exploración es un zigzag); `liberty`: probabilidad
               por muestra de cortar el muestreo; después suma ruido uniforme
               +-ruido_dir; la que busca degrada x0,99 (prob. 0,2) la celda
               que sigue.
  direction.hpp giro suave: d(ang)/dt = w_giro * sin(objetivo - ang).
  world_grid.hpp dos campos (a casa / a comida); depósito por MÁXIMO;
               evaporación LINEAL (-1 por segundo); sin difusión.

Escala: 1 cm = 4,7 px de AntSimulator (media hormiga). De ahí salen
v = 40 px/s = 8,5 cm/s, r_s = 40 px = 8,5 cm, hormiguero 20 px = 4,3 cm.

Lo que NO es de AntSimulator (agregado para este trabajo):
  - p_expl: al llegar al hormiguero, con probabilidad p_expl la hormiga sale
    como exploradora (ignora el marcador a comida hasta tocar comida o volver);
  - calidad q de cada fuente: multiplica la intensidad del marcador a comida
    y la comida que entrega cada viaje;
  - la fuente 2 puede aparecer en t_on2;
  - fuentes inagotables; sin paredes internas, peleas, soldados ni repelente.
"""
from dataclasses import dataclass
import numpy as np

BUSCA, VUELVE, RECARGA = 0, 1, 2


@dataclass
class P2:
    N: int = 300
    L: float = 8.0                 # lado del recinto (m)
    celda: float = 0.01            # celda de la grilla de feromona (m)
    nido: tuple = (1.5, 1.5)
    r_nido: float = 0.043
    r_horm: float = 0.01           # radio de la hormiga (solo para dibujar)
    d1: float = 3.0
    d2: float = 6.0
    r_f: float = 0.10
    q1: float = 1.0
    q2: float = 1.0
    theta: float = np.pi / 2       # ángulo entre fuentes visto desde el nido
    fuentes: tuple = (1,)
    t_on2: float = 0.0
    v: float = 0.085               # m/s
    r_s: float = 0.085             # alcance del muestreo (m)
    cono: float = np.pi / 4        # semiángulo del cono
    n_muestras: int = 32
    T_dir: float = 0.25            # período de actualización de dirección (s)
    T_marca: float = 0.25          # período de depósito (s)
    ruido_dir: float = 0.02 * np.pi  # ruido angular: U[-ruido_dir, +ruido_dir]
    liberty: tuple = (0.001, 0.01) # rango de la prob. de cortar el muestreo
    w_giro: float = 10.0
    I0: float = 8000.0
    k_marca: float = 0.05          # 1/s
    evap: float = 1.0              # intensidad por segundo
    A_max: float = 300.0           # autonomía (s)
    piso: float = 0.1
    p_expl: float = 0.0            # (agregado) prob. de salir del nido como exploradora
    dt: float = 0.05
    seed: int = 0


class Colonia:
    def __init__(self, p: P2):
        self.p = p
        self.rng = np.random.default_rng(p.seed)
        self.G = int(round(p.L / p.celda))
        self.H = np.zeros((self.G, self.G), np.float32)   # marcador "a casa"
        self.F = np.zeros((self.G, self.G), np.float32)   # marcador "a comida"
        self.nido = np.array(p.nido)
        self.src = np.array([
            self.nido + p.d1 * np.array([1.0, 0.0]),
            self.nido + p.d2 * np.array([np.cos(p.theta), np.sin(p.theta)]),
        ])
        self.q = np.array([p.q1, p.q2])
        yy, xx = np.mgrid[0:self.G, 0:self.G]
        cx, cy = (xx + 0.5) * p.celda, (yy + 0.5) * p.celda
        self.m_nido = np.hypot(cx - self.nido[0], cy - self.nido[1]) < p.r_nido
        self.m_food = np.zeros((self.G, self.G), np.int8)
        for i in (0, 1):
            self.m_food[np.hypot(cx - self.src[i][0], cy - self.src[i][1]) < p.r_f] = i + 1
        N = p.N
        self.pos = np.tile(self.nido, (N, 1)).astype(float)
        self.ang = self.rng.uniform(0, 2 * np.pi, N)
        self.obj = self.ang.copy()
        self.fase = np.zeros(N, np.int8)
        self.carga = np.zeros(N, np.int8)
        self.reloj = np.zeros(N)
        self.auton = np.zeros(N)
        self.lib = self.rng.uniform(*p.liberty, N)
        self.expl = np.zeros(N, bool)   # exploradora: ignora el marcador "a comida"
        self.t_dir = self.rng.uniform(0, p.T_dir, N)
        self.t_marca = self.rng.uniform(0, p.T_marca, N)
        self.t = 0.0
        self.paso = 0
        self.entregas = []          # (t, fuente)
        self.perdidas = []          # (t, motivo) 0 = borde, 1 = autonomía
        self.recargas = 0
        self.primer_hallazgo = [None, None]

    # ------------------------------------------------------------------
    def activa(self, i):
        p = self.p
        return (i + 1) in p.fuentes and (i == 0 or self.t >= p.t_on2)

    def _celda(self, x, y):
        ix = np.clip((x / self.p.celda).astype(int), 0, self.G - 1)
        iy = np.clip((y / self.p.celda).astype(int), 0, self.G - 1)
        return iy, ix

    def _reaparecer(self, idx, motivo):
        n = idx.size
        if not n:
            return
        self.pos[idx] = self.nido
        a = self.rng.uniform(0, 2 * np.pi, n)
        self.ang[idx] = a
        self.obj[idx] = a
        self.fase[idx] = BUSCA
        self.carga[idx] = 0
        self.reloj[idx] = 0
        self.auton[idx] = 0
        self.perdidas += [(self.t, motivo)] * n

    def _muestrear(self, idx):
        """findMarker de worker.hpp, vectorizado."""
        p, rng = self.p, self.rng
        n, M = idx.size, p.n_muestras
        a = self.ang[idx, None] + rng.uniform(-p.cono, p.cono, (n, M))
        d = rng.uniform(0, p.r_s, (n, M))
        x = self.pos[idx, 0, None] + d * np.cos(a)
        y = self.pos[idx, 1, None] + d * np.sin(a)
        val = (x >= 0) & (x < p.L) & (y >= 0) & (y < p.L)
        iy, ix = self._celda(x, y)
        busca = (self.fase[idx] == BUSCA)[:, None]
        inten = np.where(busca, self.F[iy, ix], self.H[iy, ix])
        inten = np.where(busca & self.expl[idx, None], 0.0, inten)
        inten = np.where(val, np.maximum(inten, p.piso), -1.0)
        fc = self.m_food[iy, ix]
        food_ok = np.zeros_like(val)
        for i in (0, 1):
            if self.activa(i):
                food_ok |= fc == i + 1
        perm = val & np.where(busca, food_ok, self.m_nido[iy, ix])
        # corte por "liberty": se consideran las muestras hasta la primera que corta
        corta = rng.random((n, M)) < self.lib[idx, None]
        j = np.arange(M)[None, :]
        i_corte = np.where(corta.any(1), corta.argmax(1), M - 1)[:, None]
        i_perm = np.where(perm.any(1), perm.argmax(1), M)[:, None]
        hay_perm = (i_perm <= i_corte)[:, 0]
        usable = (j <= i_corte) & (j < i_perm)
        inten = np.where(usable, inten, -1.0)
        k = inten.argmax(1)
        r = np.arange(n)
        mejor = inten[r, k]
        k = np.where(hay_perm, np.minimum(i_perm[:, 0], M - 1), k)
        ok = hay_perm | (mejor > 0)
        self.obj[idx[ok]] = a[r, k][ok]
        # la que busca degrada un poco el rastro que sigue (prob. 0,2)
        deg = ok & ~hay_perm & busca[:, 0] & (rng.random(n) < 0.2) & (mejor > p.piso)
        self.F[iy[r, k][deg], ix[r, k][deg]] *= 0.99

    # ------------------------------------------------------------------
    def step(self):
        p, rng = self.p, self.rng
        dt = p.dt
        self.t += dt
        self.paso += 1
        self.reloj += dt
        self.auton += dt
        self.ang += p.w_giro * np.sin(self.obj - self.ang) * dt
        self.pos[:, 0] += p.v * dt * np.cos(self.ang)
        self.pos[:, 1] += p.v * dt * np.sin(self.ang)
        fuera = (self.pos[:, 0] < 0) | (self.pos[:, 0] >= p.L) | (self.pos[:, 1] < 0) | (self.pos[:, 1] >= p.L)
        self._reaparecer(np.nonzero(fuera)[0], 0)
        self._reaparecer(np.nonzero(self.auton >= p.A_max)[0], 1)
        rec = (self.auton > 0.75 * p.A_max) & (self.fase != RECARGA)
        self.recargas += int(rec.sum())
        self.fase[rec] = RECARGA

        # comida
        iy, ix = self._celda(self.pos[:, 0], self.pos[:, 1])
        fc = self.m_food[iy, ix]
        for i in (0, 1):
            if self.activa(i):
                toca = (self.fase == BUSCA) & (fc == i + 1)
                if toca.any():
                    if self.primer_hallazgo[i] is None:
                        self.primer_hallazgo[i] = self.t
                    self.fase[toca] = VUELVE
                    self.expl[toca] = False
                    self.carga[toca] = i + 1
                    self.ang[toca] += np.pi
                    self.obj[toca] = self.ang[toca]
                    self.auton[toca] = 0
                    self.reloj[toca] = 0

        # dirección
        self.t_dir -= dt
        idx = np.nonzero(self.t_dir <= 0)[0]
        if idx.size:
            self.t_dir[idx] += p.T_dir
            self._muestrear(idx)
            self.obj[idx] += rng.uniform(-p.ruido_dir, p.ruido_dir, idx.size)

        # marcadores (depósito por máximo)
        self.t_marca -= dt
        m = self.t_marca <= 0
        self.t_marca[m] += p.T_marca
        inten = p.I0 * np.exp(-p.k_marca * self.reloj)
        b = np.nonzero(m & (self.fase == BUSCA))[0]
        np.maximum.at(self.H, (iy[b], ix[b]), inten[b].astype(np.float32))
        v = np.nonzero(m & (self.fase == VUELVE))[0]
        np.maximum.at(self.F, (iy[v], ix[v]), (inten[v] * self.q[self.carga[v] - 1]).astype(np.float32))

        # hormiguero
        en = np.hypot(self.pos[:, 0] - self.nido[0], self.pos[:, 1] - self.nido[1]) < p.r_nido
        ent = np.nonzero(en & (self.fase == VUELVE))[0]
        for i in ent:
            self.entregas.append((self.t, int(self.carga[i])))
        self.ang[ent] += np.pi
        self.obj[ent] = self.ang[ent]
        if p.p_expl > 0:
            nuevas = en & ((self.fase != BUSCA) | (self.reloj > 2.0))    # recién llegadas
            self.expl[nuevas] = rng.random(int(nuevas.sum())) < p.p_expl
        self.fase[en] = BUSCA
        self.carga[en] = 0
        self.reloj[en] = 0
        self.auton[en] = 0

        # evaporación lineal (cada 5 pasos, por costo)
        if self.paso % 5 == 0:
            e = np.float32(p.evap * 5 * dt)
            np.subtract(self.H, e, out=self.H); np.maximum(self.H, 0, out=self.H)
            np.subtract(self.F, e, out=self.F); np.maximum(self.F, 0, out=self.F)

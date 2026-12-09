"""Funciones comunes del análisis: correr el motor, leer sus salidas y calcular observables.

Todo observable se calcula acá, a partir de los archivos del motor (estatico, eventos, estados).
"""
import os
import subprocess
from concurrent.futures import ThreadPoolExecutor

import numpy as np

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(RAIZ, "out")
SIM = os.path.join(RAIZ, "scripts", "run_sim.sh")

# Valores del estudio
DISPOSICIONES = ["A", "B"]
Q2S = [1, 4, 16, 64]
PES = [0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.3]
PES_BARRIDO = [0.0] + PES   # Pe = 0: referencia sin exploradoras
T_SIM = 2400.0
T_TRANSITORIO = 1200.0     # inicio del tramo en el que se ajusta C(t) (ver estacionario.py)


def nombre(disp, q2, pe, semilla):
    return f"{disp}_q{q2:g}_pe{pe:g}_s{semilla}"


def correr(carpeta, sobrescribir=False, **params):
    """Corre una simulación y devuelve su carpeta de salida. No repite corridas terminadas."""
    salida = os.path.join(OUT, carpeta)
    if not sobrescribir and os.path.exists(os.path.join(salida, "resumen.txt")):
        return salida
    args = [SIM, "--salida", salida]
    for k, v in params.items():
        args += ["--" + k.replace("_", "-"), str(v)]
    subprocess.run(args, check=True, capture_output=True)
    return salida


def correr_muchas(tareas, hilos=None, por_lote=25):
    """tareas: lista de (carpeta, dict de parámetros). Saltea las terminadas y corre el resto en
    lotes (varias corridas por JVM, sin pagar el arranque de Java en cada una), repartidas
    intercaladas para que los lotes tengan costos parecidos."""
    hilos = hilos or os.cpu_count()
    pendientes = [(c, p) for c, p in tareas if not os.path.exists(os.path.join(OUT, c, "resumen.txt"))]
    if not pendientes:
        return
    n_lotes = max(hilos, (len(pendientes) + por_lote - 1) // por_lote)
    dir_lotes = os.path.join(OUT, "lotes")
    os.makedirs(dir_lotes, exist_ok=True)
    archivos = []
    for k in range(n_lotes):
        lineas = []
        for carpeta, params in pendientes[k::n_lotes]:
            args = ["--salida", os.path.join(OUT, carpeta)]
            for clave, v in params.items():
                args += ["--" + clave.replace("_", "-"), str(v)]
            lineas.append(" ".join(args))
        if lineas:
            archivo = os.path.join(dir_lotes, f"lote_{os.getpid()}_{k}.txt")
            with open(archivo, "w") as f:
                f.write("\n".join(lineas) + "\n")
            archivos.append(archivo)
    with ThreadPoolExecutor(hilos) as ex:
        list(ex.map(lambda a: subprocess.run([SIM, "--lote", a], check=True, capture_output=True), archivos))
    for a in archivos:
        os.remove(a)


def leer_estatico(d):
    p = {}
    for linea in open(os.path.join(d, "estatico.txt")):
        partes = linea.split()
        if partes[0] == "fuente":
            p.setdefault("fuentes", []).append((float(partes[2]), float(partes[3]), float(partes[4])))
        else:
            try:
                p[partes[0]] = float(partes[1])
            except ValueError:
                p[partes[0]] = partes[1]
    return p


def leer_eventos(d):
    """Devuelve un arreglo estructurado con t, tipo (S, F, E, A, V), hormiga y dato."""
    ts, tipos, ids, datos = [], [], [], []
    for linea in open(os.path.join(d, "eventos.txt")):
        if linea[0] == "#":
            continue
        t, e, i, x = linea.split()
        ts.append(float(t))
        tipos.append(e)
        ids.append(int(i))
        datos.append({"e": 1, "E": 0}.get(x, None) if e == "S" else int(x))
    ev = np.zeros(len(ts), dtype=[("t", "f8"), ("tipo", "U1"), ("id", "i4"), ("dato", "i4")])
    ev["t"], ev["tipo"], ev["id"], ev["dato"] = ts, tipos, ids, datos
    return ev


def comida_acumulada(ev, q2, t_sim=T_SIM, paso=10.0):
    """C(t) en una grilla de tiempos: suma de q_i de cada entrega hasta t."""
    ent = ev[ev["tipo"] == "E"]
    q = np.where(ent["dato"] == 2, q2, 1.0)
    t = np.arange(0, t_sim + paso / 2, paso)
    orden = np.argsort(ent["t"])
    acum = np.concatenate([[0.0], np.cumsum(q[orden])])
    idx = np.searchsorted(ent["t"][orden], t, side="right")
    return t, acum[idx]


def caudal(t, c, t_ini=T_TRANSITORIO, t_fin=None):
    """Pendiente de C(t) por cuadrados mínimos en [t_ini, t_fin]. Devuelve (Q, ordenada)."""
    t_fin = t[-1] if t_fin is None else t_fin
    m = (t >= t_ini) & (t <= t_fin)
    a, b = np.polyfit(t[m], c[m], 1)
    return a, b


def entregas_por_fuente(ev, t_ini=T_TRANSITORIO, t_fin=np.inf):
    ent = ev[(ev["tipo"] == "E") & (ev["t"] >= t_ini) & (ev["t"] <= t_fin)]
    return (ent["dato"] == 1).sum(), (ent["dato"] == 2).sum()


def viajes(ev):
    """Tramos completos de cada hormiga.

    ida: desde que sale del hormiguero (S) hasta que llega a una fuente (F).
    vuelta: desde que carga en la fuente (F) hasta que entrega (E).
    Devuelve un arreglo con t_inicio, t_fin, duración, tramo (0 ida, 1 vuelta), fuente y
    si salió como exploradora. Las idas que terminan en abandono no son viajes completos.
    """
    filas = []
    estado = {}   # hormiga -> (t_salida, exploradora, t_fuente, fuente)
    for t, tipo, i, dato in zip(ev["t"], ev["tipo"], ev["id"], ev["dato"]):
        if tipo == "S":
            estado[i] = [t, dato, None, 0]
        elif tipo == "F":
            s = estado.get(i)
            if s is not None and s[2] is None:
                filas.append((s[0], t, t - s[0], 0, dato, s[1]))
                s[2], s[3] = t, dato
        elif tipo == "E":
            s = estado.get(i)
            if s is not None and s[2] is not None:
                filas.append((s[2], t, t - s[2], 1, dato, s[1]))
    v = np.zeros(len(filas), dtype=[("t0", "f8"), ("t1", "f8"), ("dur", "f8"), ("tramo", "i4"),
                                    ("fuente", "i4"), ("exploradora", "i4")])
    for k, f in enumerate(filas):
        v[k] = f
    return v


def leer_estados(d):
    """Lista de (t, arreglo N×6: x, y, θ, exploradora, modo, carga)."""
    cuadros = []
    with open(os.path.join(d, "estados.txt")) as f:
        lineas = f.read().split("\n")
    i = 0
    while i < len(lineas) and lineas[i]:
        t, n = lineas[i].split()
        n = int(n)
        bloque = lineas[i + 1:i + 1 + n]
        a = np.array([[float(x), float(y), float(th), 1.0 if e == "e" else 0.0, float(m), float(c)]
                      for x, y, th, e, m, c in (l.split() for l in bloque)])
        cuadros.append((float(t), a))
        i += 1 + n
    return cuadros


def leer_feromonas(d):
    """Generador de (t, arreglo M×5: tipo (0 R, 1 φ), x, y, q, t0)."""
    with open(os.path.join(d, "feromonas.txt")) as f:
        while True:
            cab = f.readline()
            if not cab:
                return
            t, mr, mf = cab.split()
            m = int(mr) + int(mf)
            filas = [f.readline().split() for _ in range(m)]
            a = np.array([[0.0 if r[0] == "R" else 1.0, float(r[1]), float(r[2]), float(r[3]), float(r[4])]
                          for r in filas]) if filas else np.zeros((0, 5))
            yield float(t), a

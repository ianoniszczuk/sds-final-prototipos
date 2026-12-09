"""Corre los casos de las animaciones y genera los videos y los fotogramas de la presentación.

Uso: python analisis/videos.py

Las semillas se eligieron corriendo 24 semillas de 1200 s y mirando qué fuente usa cada una
después de 600 s (out/buscar). Una corrida de 1200 s no repite la del barrido con la misma
semilla: el motor pesa las marcas con e^(λ(t0 − T_sim/2)) y al cambiar T_sim cambia el
redondeo, que en un sistema caótico alcanza para dar otra realización. La salida de
feromonas no altera la dinámica.

Cada caso es una corrida nueva de 1200 s (el transitorio, donde la colonia elige fuente) con
estados cada 2 s y feromonas cada 10 s. Los videos van a presentacion/videos/ (no se
versionan) y el fotograma de la versión de entrega a presentacion/figuras/.
"""
import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comun import OUT, RAIZ, correr

PY = sys.executable
PPT = os.path.join(RAIZ, "presentacion")
T_VIDEO = 1200
FOTOGRAMA = 900   # instante del fotograma fijo de la versión de entrega

# nombre: (parámetros de la corrida). Las semillas salen del barrido (ver BITACORA).
CASOS = {
    "una_fuente": dict(disposicion="U", q2=1, pe=0.02, semilla=1),
    "A_q16_pe0": dict(disposicion="A", q2=16, pe=0.0, semilla=1),
    "A_q16_pe0.02": dict(disposicion="A", q2=16, pe=0.02, semilla=1),        # usa F2
    "A_q16_pe0.02_atrapada": dict(disposicion="A", q2=16, pe=0.02, semilla=14),  # queda en F1
    "B_q16_pe0.02": dict(disposicion="B", q2=16, pe=0.02, semilla=1),
}


def uno(item):
    nombre, prm = item
    carpeta = f"videos/{nombre}"
    correr(carpeta, **prm, t_sim=T_VIDEO, dt2=2, dt_feromonas=10)
    d = os.path.join(OUT, carpeta)
    mp4 = os.path.join(PPT, "videos", nombre + ".mp4")
    os.makedirs(os.path.dirname(mp4), exist_ok=True)
    subprocess.run([PY, os.path.join(RAIZ, "analisis", "animar.py"), d, mp4, "--fps", "30"], check=True)
    fotos = os.path.join(d, "fotos")
    subprocess.run([PY, os.path.join(RAIZ, "analisis", "animar.py"), d, fotos, "--foto", str(FOTOGRAMA)],
                   check=True)
    shutil.copy2(os.path.join(fotos, f"t{FOTOGRAMA:05d}.png"), os.path.join(PPT, "figuras", f"foto_{nombre}.png"))
    return nombre


if __name__ == "__main__":
    elegidos = sys.argv[1:] or list(CASOS)
    os.makedirs(os.path.join(PPT, "figuras"), exist_ok=True)
    with ThreadPoolExecutor(len(elegidos)) as ex:
        for n in ex.map(uno, [(n, CASOS[n]) for n in elegidos]):
            print("listo", n)

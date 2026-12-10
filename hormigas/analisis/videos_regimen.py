"""Animaciones de los tres estados estacionarios: solo F1, las dos fuentes, solo F2.

Uso: python analisis/videos_regimen.py [caso ...]

Los casos salen del barrido del modelo de la consigna (out/analisis/barrido.csv), mirando la
fracción de entregas de F2 cada 300 s (ver BITACORA). Cada corrida se repite con el mismo T_sim
del barrido (2400 s), así que es la misma realización: lo comprueba comparando la cantidad de
entregas con la corrida del barrido.

Por cada caso salen dos videos en presentacion/videos/:
  regimen_<caso>.mp4        los 2400 s completos (un estado cada 4 s, 30 cuadros por segundo: 120x)
  regimen_<caso>_lento.mp4  100 s del estacionario (de 1800 a 1900 s, un estado por segundo,
                            10 cuadros por segundo: 10x), para ver moverse a las hormigas
"""
import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comun import OUT, RAIZ, T_SIM, correr, leer_eventos, nombre

PY = sys.executable
VIDEOS = os.path.join(RAIZ, "presentacion", "videos")
ANIMAR = os.path.join(RAIZ, "analisis", "animar.py")

CASOS = {
    "solo_F1": dict(disposicion="A", q2=1, pe=0.0, semilla=7),     # desde 300 s, 0–2 % de F2
    "las_dos": dict(disposicion="A", q2=1, pe=0.3, semilla=1),     # desde 900 s, 47–53 % de F2
    "solo_F2": dict(disposicion="A", q2=16, pe=0.05, semilla=3),   # desde 600 s, 97–100 % de F2
}


def entregas(d):
    ev = leer_eventos(d)
    return int((ev["tipo"] == "E").sum())


def uno(item):
    caso, prm = item
    d = os.path.join(OUT, "videos_regimen", caso)
    correr(f"videos_regimen/{caso}", **prm, t_sim=T_SIM, dt2=1, dt_feromonas=10)
    barrido = os.path.join(OUT, "barrido", nombre(prm["disposicion"], prm["q2"], prm["pe"], prm["semilla"]))
    igual = entregas(d) == entregas(barrido)
    os.makedirs(VIDEOS, exist_ok=True)
    subprocess.run([PY, ANIMAR, d, os.path.join(VIDEOS, f"regimen_{caso}.mp4"), "--fps", "30", "--cada", "4"],
                   check=True)
    subprocess.run([PY, ANIMAR, d, os.path.join(VIDEOS, f"regimen_{caso}_lento.mp4"), "--fps", "10",
                    "--desde", "1800", "--hasta", "1900"], check=True)
    subprocess.run([PY, ANIMAR, d, os.path.join(d, "fotos"), "--foto", "300,900,1500,2100,2400"], check=True)
    # fotograma de la versión de entrega de la presentación
    shutil.copy2(os.path.join(d, "fotos", "t02100.png"),
                 os.path.join(RAIZ, "presentacion", "figuras", f"foto_regimen_{caso}.png"))
    return caso, igual


if __name__ == "__main__":
    elegidos = sys.argv[1:] or list(CASOS)
    with ThreadPoolExecutor(len(elegidos)) as ex:
        for caso, igual in ex.map(uno, [(c, CASOS[c]) for c in elegidos]):
            print(caso, "listo;", "misma realización que el barrido" if igual else "OJO: distinta del barrido")

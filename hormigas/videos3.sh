#!/bin/bash
# Videos de la geometría cercana (d1 = 1,5 m, d2 = 3 m, recinto 5 m). Uso: ./videos3.sh a|b|c
cd "$(dirname "$0")"
G="--L 5 --nido 1.5 1.5 --d1 1.5 --d2 3"
DOS="--dos --q2 8 --t_on2 480 --p_expl 0.02 --seed 1 --seguir_f2"
PY=.venv/bin/python
[ "$1" = a ] && $PY video2.py animaciones/v3_una_fuente_lento.mp4 $G --seg 180 --pasos 2 --foto 30 100
[ "$1" = b ] && $PY video2.py animaciones/v3_mudanza_completa.mp4 $G $DOS --pasos 6 --seg 180 --foto 60 110 178
[ "$1" = c ] && $PY video2.py animaciones/v3_mudanza_lenta.mp4 $G $DOS --pasos 2 --seg 180 --desde 560 --foto 20 90 178
exit 0

#!/usr/bin/env bash
# Arma el zip del código del TP Final: motor de simulación y código de análisis
# (la consigna del final pide los dos). Sin salidas, sin videos, sin entornos.
# Uso: ./scripts/empaquetar.sh G07 S2
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
GRUPO="${1:?uso: empaquetar.sh GXX SS (p.ej. G07 S2)}"
COMISION="${2:?uso: empaquetar.sh GXX SS (p.ej. G07 S2)}"

NOMBRE="SdS_TPFinal_2026Q2${GRUPO}C${COMISION}_Codigo.zip"
DESTINO="$ROOT/out/$NOMBRE"
mkdir -p "$ROOT/out"
rm -f "$DESTINO"

cd "$ROOT"
# Lista explícita. -X: sin atributos extendidos de macOS.
zip -q -X "$DESTINO" build.sh java-env.sh scripts/run_sim.sh src/ss/hormigas/*.java analisis/*.py

echo "$DESTINO ($(du -k "$DESTINO" | cut -f1) KB)"

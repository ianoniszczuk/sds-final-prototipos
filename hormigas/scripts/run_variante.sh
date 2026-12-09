#!/usr/bin/env bash
# Igual que run_sim.sh pero con las clases de CLASES (por defecto out/classes_nuevo).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
source "$ROOT/java-env.sh"
exec "$JAVA_BIN" -XX:+UseSerialGC -Xmx1g -cp "${CLASES:-$ROOT/out/classes_nuevo}" ss.hormigas.Main "$@"

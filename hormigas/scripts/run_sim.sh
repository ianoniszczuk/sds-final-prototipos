#!/usr/bin/env bash
# Corre una simulación individual. Compilar antes con ./build.sh.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
source "$ROOT/java-env.sh"
exec "$JAVA_BIN" -XX:+UseSerialGC -Xmx1g -cp "$ROOT/out/classes" ss.hormigas.Main "$@"

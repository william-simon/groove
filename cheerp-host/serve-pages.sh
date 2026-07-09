#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
PORT=${PORT:-8080}
DIST_DIR=${1:-"$ROOT_DIR/cheerp-host/dist"}

if [[ ! -f "$DIST_DIR/index.html" ]]; then
  "$ROOT_DIR/cheerp-host/prepare-pages.sh" "$DIST_DIR"
fi

python3 "$ROOT_DIR/cheerp-host/range_server.py" --directory "$DIST_DIR" "$PORT"

#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VENV="$ROOT/.venv-mhd"
PYTHON_BIN="${PYTHON_BIN:-python3.12}"

if [ ! -d "$VENV" ]; then
  "$PYTHON_BIN" -m venv "$VENV"
fi

"$VENV/bin/python" -m pip install --upgrade pip
"$VENV/bin/python" -m pip install desc-opt simsopt vmecpp

echo "Professional MHD environment ready at $VENV"
echo "Override the interpreter at runtime with STELLARATOR_MHD_PYTHON=/path/to/python"

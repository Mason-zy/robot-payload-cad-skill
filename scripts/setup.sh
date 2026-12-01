#!/usr/bin/env bash
set -euo pipefail
WORKSPACE="."
while [[ $# -gt 0 ]]; do
  case "$1" in
    --workspace) WORKSPACE="$2"; shift 2 ;;
    *) echo "Unknown argument: $1" >&2; exit 2 ;;
  esac
done
ROOT="$(cd "$WORKSPACE" && pwd)"
ENV_DIR="$ROOT/.robot-payload-cad"
VENV="$ENV_DIR/.venv"
mkdir -p "$ENV_DIR"
if [[ ! -x "$VENV/bin/python" ]]; then
  python3.12 -m venv "$VENV"
fi
"$VENV/bin/python" -m pip install --upgrade pip
"$VENV/bin/python" -m pip install build123d mujoco trimesh pyyaml
"$VENV/bin/python" "$(dirname "$0")/preflight.py" --root "$ROOT"

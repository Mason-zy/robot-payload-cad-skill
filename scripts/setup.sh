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
ENV_ROOT="$ROOT/.robot-payload-cad"
VENV="$ENV_ROOT/.venv"
mkdir -p "$ENV_ROOT"
if [[ ! -x "$VENV/bin/python" ]]; then
  if command -v python3.12 >/dev/null 2>&1; then
    python3.12 -m venv "$VENV"
  elif command -v python3.11 >/dev/null 2>&1; then
    python3.11 -m venv "$VENV"
  else
    echo "Python 3.12 or 3.11 is required." >&2
    exit 1
  fi
fi
"$VENV/bin/python" -m pip install --upgrade pip
"$VENV/bin/python" -m pip install build123d mujoco numpy scipy trimesh pyyaml matplotlib uv
if ! "$VENV/bin/python" -m pip install coacd; then
  echo "WARNING: CoACD unavailable; use verified primitive/convex collision proxies." >&2
fi
if ! "$VENV/bin/python" -m pip install ocp-vscode; then
  echo "WARNING: OCP-VSCode preview unavailable; use STEP export and a STEP-capable viewer." >&2
fi
"$VENV/bin/python" "$(dirname "$0")/preflight.py" --root "$ROOT" --json

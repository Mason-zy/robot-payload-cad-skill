#!/usr/bin/env bash
set -euo pipefail
WORKSPACE="."
SKIP_DESKTOP_APPS=0
SKIP_OPTIONAL=0
while [[ $# -gt 0 ]]; do
  case "$1" in
    --workspace) WORKSPACE="$2"; shift 2 ;;
    --skip-desktop-apps) SKIP_DESKTOP_APPS=1; shift ;;
    --skip-optional) SKIP_OPTIONAL=1; shift ;;
    *) echo "Unknown argument: $1" >&2; exit 2 ;;
  esac
done
ROOT="$(cd "$WORKSPACE" && pwd)"
REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ENV_ROOT="$ROOT/.robot-payload-cad"
VENV="$ENV_ROOT/.venv"
mkdir -p "$ENV_ROOT"

PYTHON_BIN=""
for candidate in python3.12 python3.11; do
  if command -v "$candidate" >/dev/null 2>&1; then PYTHON_BIN="$(command -v "$candidate")"; break; fi
done
if [[ -z "$PYTHON_BIN" ]]; then
  if command -v brew >/dev/null 2>&1; then
    brew install python@3.12
    PYTHON_BIN="$(brew --prefix python@3.12)/bin/python3.12"
  elif command -v apt-get >/dev/null 2>&1 && command -v sudo >/dev/null 2>&1; then
    sudo apt-get update
    if sudo apt-get install -y python3.12 python3.12-venv; then
      PYTHON_BIN="$(command -v python3.12 || true)"
    else
      sudo apt-get install -y python3.11 python3.11-venv
      PYTHON_BIN="$(command -v python3.11 || true)"
    fi
  fi
fi
[[ -n "$PYTHON_BIN" && -x "$PYTHON_BIN" ]] || {
  echo "Python 3.12 or 3.11 is required. Automatic installation was unavailable; install it with the OS package manager and rerun." >&2
  exit 1
}

if [[ ! -x "$VENV/bin/python" ]]; then "$PYTHON_BIN" -m venv "$VENV"; fi
"$VENV/bin/python" -m pip install --upgrade pip
"$VENV/bin/python" -m pip install -r "$REPO_ROOT/requirements.txt"
"$VENV/bin/python" -c "import build123d, mujoco, numpy, scipy, trimesh, yaml, matplotlib, pypdf, uv; print('CAD, MuJoCo, mesh and reporting imports: OK')"
# Cache the external CAD MCP package and general MuJoCo MCP in isolated uv tool environments.
"$VENV/bin/uv" tool run --python 3.12 build123d-mcp@latest --version || echo "WARNING: build123d-mcp preflight failed; see https://github.com/pzfreo/build123d-mcp" >&2
# This MuJoCo MCP currently uses the MCP v1 FastMCP API; isolate it with mcp<2.
MUJOCO_MCP_NO_RENDER=1 "$VENV/bin/uv" tool run --python 3.12 --with 'mcp<2' --from git+https://github.com/Rongxuan-Zhou/mujoco-mcp-server mujoco-mcp --help || echo "WARNING: MuJoCo MCP preflight failed; see references/mcp-integrations.md" >&2
"$VENV/bin/python" "$REPO_ROOT/scripts/write_mcp_config.py" --uv "$VENV/bin/uv" --output "$ENV_ROOT/mcp-config.json" --python-version 3.12

if [[ "$SKIP_OPTIONAL" -eq 0 ]]; then
  "$VENV/bin/python" -m pip install ocp-vscode || echo "WARNING: OCP viewer unavailable; use FreeCAD/STEP." >&2
  "$VENV/bin/python" -m pip install coacd || echo "WARNING: CoACD unavailable; use conservative primitive/convex collision proxies." >&2
fi

if [[ "$SKIP_DESKTOP_APPS" -eq 0 ]]; then
  if command -v brew >/dev/null 2>&1; then
    brew list --cask freecad >/dev/null 2>&1 || brew install --cask freecad || echo "WARNING: FreeCAD desktop install failed." >&2
    brew list --cask orcaslicer >/dev/null 2>&1 || brew install --cask orcaslicer || echo "WARNING: OrcaSlicer desktop install failed." >&2
  elif command -v apt-get >/dev/null 2>&1 && command -v sudo >/dev/null 2>&1; then
    command -v freecad >/dev/null 2>&1 || sudo apt-get install -y freecad || echo "WARNING: FreeCAD install failed." >&2
    if command -v flatpak >/dev/null 2>&1; then
      flatpak install --user -y flathub com.orcaslicer.OrcaSlicer || echo "WARNING: OrcaSlicer Flatpak install failed." >&2
    else
      echo "WARNING: Install Flatpak or OrcaSlicer manually for print/layer preview." >&2
    fi
  fi
fi

"$VENV/bin/python" "$REPO_ROOT/scripts/preflight.py" --root "$ROOT" --json

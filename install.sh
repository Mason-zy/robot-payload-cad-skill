#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
SKILL_HOME="$HOME/.agents/skills"
SKIP_FREECAD=0
SKIP_MCP=0
while [[ $# -gt 0 ]]; do
  case "$1" in
    --skill-home) SKILL_HOME="$2"; shift 2 ;;
    --skip-freecad) SKIP_FREECAD=1; shift ;;
    --skip-mcp-registration) SKIP_MCP=1; shift ;;
    *) echo "Unknown argument: $1" >&2; exit 2 ;;
  esac
done
SKILL_TARGET="$SKILL_HOME/robot-payload-cad"
RUNTIME_ROOT="${XDG_DATA_HOME:-$HOME/.local/share}/robot-payload-cad"
VENV="$RUNTIME_ROOT/.venv"
PY="$VENV/bin/python"
mkdir -p "$SKILL_HOME" "$RUNTIME_ROOT" "$SKILL_TARGET"
rsync -a --delete --exclude .git --exclude .venv --exclude __pycache__ --exclude artifacts "$ROOT/" "$SKILL_TARGET/"
if ! command -v python3.12 >/dev/null 2>&1; then
  echo "Python 3.12 is required. Install it with your OS package manager and rerun this installer." >&2
  exit 2
fi
if [[ ! -x "$PY" ]]; then python3.12 -m venv "$VENV"; fi
"$PY" -m pip install --upgrade pip
"$PY" -m pip install -r "$SKILL_TARGET/requirements.txt"
"$PY" -c "import build123d, mujoco, trimesh, yaml, mcp; from mcp.server import MCPServer; print('CAD, MuJoCo and MCP imports: OK')"
"$PY" -c "import runpy; runpy.run_path(r'$SKILL_TARGET/mcp_server/server.py', run_name='mcp_server_import_check'); print('MCP server import: OK')"
if [[ "$SKIP_FREECAD" -eq 0 ]] && ! command -v freecad >/dev/null 2>&1; then
  if command -v brew >/dev/null 2>&1; then
    brew install --cask freecad || echo "FreeCAD install failed; install it later from https://www.freecad.org/downloads.php" >&2
  elif command -v apt-get >/dev/null 2>&1 && command -v sudo >/dev/null 2>&1; then
    sudo apt-get update && sudo apt-get install -y freecad || echo "FreeCAD install failed; STEP generation still works." >&2
  else
    echo "FreeCAD was not auto-installed on this platform. Install it from https://www.freecad.org/downloads.php to inspect STEP interactively." >&2
  fi
fi
if [[ "$SKIP_MCP" -eq 0 ]]; then
  "$PY" "$SKILL_TARGET/scripts/register_mcp.py" --python "$PY" --server "$SKILL_TARGET/mcp_server/server.py" --runtime-dir "$RUNTIME_ROOT"
fi
cat > "$RUNTIME_ROOT/install-manifest.json" <<EOF
{
  "skill_path": "$SKILL_TARGET",
  "runtime_path": "$RUNTIME_ROOT",
  "python": "$PY",
  "mcp_server": "$SKILL_TARGET/mcp_server/server.py",
  "mcp_config_fragment": "$RUNTIME_ROOT/mcp-config.json"
}
EOF
echo "Skill installed at: $SKILL_TARGET"
echo "Runtime installed at: $RUNTIME_ROOT"
echo "Restart/reload the agent. If no host was detected, merge mcpServers from $RUNTIME_ROOT/mcp-config.json into the agent MCP configuration."

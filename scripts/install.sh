#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
DESTINATION="${HOME}/.agents/skills/robot-payload-cad"
WORKSPACE="."
SKIP_RUNTIME=0
SKIP_DESKTOP_APPS=0
SKIP_OPTIONAL=0
SKIP_MCP=0
while [[ $# -gt 0 ]]; do
  case "$1" in
    --destination) DESTINATION="$2"; shift 2 ;;
    --workspace) WORKSPACE="$2"; shift 2 ;;
    --skip-runtime) SKIP_RUNTIME=1; shift ;;
    --skip-desktop-apps) SKIP_DESKTOP_APPS=1; shift ;;
    --skip-optional) SKIP_OPTIONAL=1; shift ;;
    --skip-mcp-registration) SKIP_MCP=1; shift ;;
    *) echo "Unknown argument: $1" >&2; exit 2 ;;
  esac
done
mkdir -p "$DESTINATION"
for item in "$REPO_ROOT"/* "$REPO_ROOT"/.[!.]*; do
  [[ -e "$item" ]] || continue
  name="$(basename "$item")"
  case "$name" in .git|.venv|.robot-payload-cad|artifacts|__pycache__) continue;; esac
  cp -a "$item" "$DESTINATION/"
done
echo "Agent Skill installed to: $DESTINATION"

WORKSPACE_ROOT="$(cd "$WORKSPACE" && pwd)"
if [[ "$SKIP_RUNTIME" -eq 0 ]]; then
  SETUP_ARGS=(--workspace "$WORKSPACE_ROOT")
  [[ "$SKIP_DESKTOP_APPS" -eq 1 ]] && SETUP_ARGS+=(--skip-desktop-apps)
  [[ "$SKIP_OPTIONAL" -eq 1 ]] && SETUP_ARGS+=(--skip-optional)
  bash "$REPO_ROOT/scripts/setup.sh" "${SETUP_ARGS[@]}"
fi

if [[ "$SKIP_RUNTIME" -eq 0 && "$SKIP_MCP" -eq 0 ]]; then
  ENV_ROOT="$WORKSPACE_ROOT/.robot-payload-cad"
  PY="$ENV_ROOT/.venv/bin/python"
  UV="$ENV_ROOT/.venv/bin/uv"
  [[ -x "$PY" ]] || { echo "Provisioned Python runtime not found: $PY" >&2; exit 2; }
  [[ -x "$UV" ]] || { echo "uv executable not found: $UV" >&2; exit 2; }
  "$PY" "$DESTINATION/scripts/register_mcp.py" --python "$PY" --server "$DESTINATION/mcp_server/server.py" --uv "$UV" --runtime-dir "$ENV_ROOT"
fi

echo "Refresh the current agent's Skill discovery. Skill name: robot-payload-cad"
echo "Runtime: $WORKSPACE_ROOT/.robot-payload-cad"
echo "If no MCP host was auto-detected, register both entries from $WORKSPACE_ROOT/.robot-payload-cad/mcp-config.json."

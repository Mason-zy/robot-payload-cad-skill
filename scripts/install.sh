#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
DESTINATION="${HOME}/.agents/skills/robot-payload-cad"
WORKSPACE="."
SKIP_RUNTIME=0
SKIP_DESKTOP_APPS=0
SKIP_OPTIONAL=0
while [[ $# -gt 0 ]]; do
  case "$1" in
    --destination) DESTINATION="$2"; shift 2 ;;
    --workspace) WORKSPACE="$2"; shift 2 ;;
    --skip-runtime) SKIP_RUNTIME=1; shift ;;
    --skip-desktop-apps) SKIP_DESKTOP_APPS=1; shift ;;
    --skip-optional) SKIP_OPTIONAL=1; shift ;;
    *) echo "Unknown argument: $1" >&2; exit 2 ;;
  esac
done
mkdir -p "$DESTINATION"
DESTINATION="$(cd "$DESTINATION" && pwd)"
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
  echo "MCP config fragment: $WORKSPACE_ROOT/.robot-payload-cad/mcp-config.json"
  echo "Register both MCP entries using the current agent host's documented configuration method, then reload and verify the tools."
fi

echo "Skill name: robot-payload-cad"
echo "Runtime: $WORKSPACE_ROOT/.robot-payload-cad"
echo "Refresh the current agent's Skill discovery."

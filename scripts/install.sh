#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
DESTINATION="${HOME}/.agents/skills/robot-payload-cad-skill"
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

echo "Refresh the current agent's Skill discovery."
echo "Skill name: robot-payload-cad-skill"
echo "Runtime: $WORKSPACE_ROOT/.robot-payload-cad-skill"
echo "External MCP addresses are listed in references/mcp-integrations.md; no MCP server source is bundled here."

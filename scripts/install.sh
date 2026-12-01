#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
DESTINATION="${HOME}/.agents/skills/robot-payload-cad"
WORKSPACE="."
SKIP_RUNTIME=0
while [[ $# -gt 0 ]]; do
  case "$1" in
    --destination) DESTINATION="$2"; shift 2 ;;
    --workspace) WORKSPACE="$2"; shift 2 ;;
    --skip-runtime) SKIP_RUNTIME=1; shift ;;
    *) echo "Unknown argument: $1" >&2; exit 2 ;;
  esac
done
mkdir -p "$DESTINATION"
for item in "$SCRIPT_DIR"/* "$SCRIPT_DIR"/.[!.]*; do
  [[ -e "$item" ]] || continue
  name="$(basename "$item")"
  case "$name" in .git|.venv|.robot-payload-cad|artifacts|__pycache__) continue;; esac
  cp -a "$item" "$DESTINATION/"
done
echo "Skill installed to: $DESTINATION"
if [[ "$SKIP_RUNTIME" -eq 0 ]]; then
  bash "$SCRIPT_DIR/setup.sh" --workspace "$WORKSPACE"
fi
echo "Refresh the current agent's Skill discovery, then use: robot-payload-cad"

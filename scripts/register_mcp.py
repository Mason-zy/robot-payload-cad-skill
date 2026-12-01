#!/usr/bin/env python3
"""Register the local stdio MCP server with detected MCP hosts or emit a generic config."""
from __future__ import annotations
import argparse, json, os, shutil, subprocess, sys
from pathlib import Path

SERVER_NAME = "robot-payload-cad"

def atomic_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        backup = path.with_suffix(path.suffix + ".bak")
        shutil.copy2(path, backup)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    temp.replace(path)

def merge_json_config(path: Path, entry: dict, key: str = "mcpServers") -> str:
    if path.exists():
        try:
            data = json.loads(path.read_text(encoding="utf-8-sig"))
        except Exception as exc:
            return f"SKIPPED {path}: cannot safely parse JSON ({exc}); no changes made"
    else:
        data = {}
    if not isinstance(data, dict):
        return f"SKIPPED {path}: root JSON value is not an object"
    servers = data.setdefault(key, {})
    if not isinstance(servers, dict):
        return f"SKIPPED {path}: {key} is not an object"
    servers[SERVER_NAME] = entry
    atomic_json(path, data)
    return f"REGISTERED {path}"

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--python", required=True)
    ap.add_argument("--server", required=True)
    ap.add_argument("--runtime-dir", required=True)
    ap.add_argument("--target", help="Explicit JSON MCP config path; merges into mcpServers")
    ap.add_argument("--no-auto", action="store_true", help="Only write the generic config snippet")
    args = ap.parse_args()
    py = str(Path(args.python).expanduser().resolve())
    server = str(Path(args.server).expanduser().resolve())
    runtime = Path(args.runtime_dir).expanduser().resolve()
    if not Path(py).exists() or not Path(server).exists():
        ap.error("Python executable and MCP server file must exist")
    entry = {"command": py, "args": [server], "env": {"PYTHONUNBUFFERED": "1"}}
    snippet = {"mcpServers": {SERVER_NAME: entry}}
    runtime.mkdir(parents=True, exist_ok=True)
    snippet_path = runtime / "mcp-config.json"
    atomic_json(snippet_path, snippet)
    print(f"Generic MCP config written: {snippet_path}")
    results = []
    if args.target:
        results.append(merge_json_config(Path(args.target).expanduser().resolve(), entry))
    elif not args.no_auto:
        # CLI-native registration where supported.
        claude = shutil.which("claude")
        if claude:
            cmd = [claude, "mcp", "add", "--scope", "user", "--transport", "stdio", SERVER_NAME, "--", py, server]
            proc = subprocess.run(cmd, capture_output=True, text=True)
            results.append(("REGISTERED Claude Code" if proc.returncode == 0 else
                            f"FAILED Claude Code registration: {(proc.stderr or proc.stdout).strip()}"))
        gemini = shutil.which("gemini")
        if gemini:
            cmd = [gemini, "mcp", "add", "--scope", "user", "--transport", "stdio", SERVER_NAME, py, server]
            proc = subprocess.run(cmd, capture_output=True, text=True)
            results.append(("REGISTERED Gemini CLI" if proc.returncode == 0 else
                            f"FAILED Gemini CLI registration: {(proc.stderr or proc.stdout).strip()}"))
        home = Path.home()
        candidates = []
        appdata = os.environ.get("APPDATA")
        if appdata:
            claude_dir = Path(appdata) / "Claude"
            if claude_dir.exists():
                candidates.append(claude_dir / "claude_desktop_config.json")
        mac_claude = home / "Library/Application Support/Claude"
        linux_claude = home / ".config/Claude"
        if mac_claude.exists():
            candidates.append(mac_claude / "claude_desktop_config.json")
        if linux_claude.exists():
            candidates.append(linux_claude / "claude_desktop_config.json")
        cursor_dir = home / ".cursor"
        if cursor_dir.exists() or shutil.which("cursor"):
            candidates.append(cursor_dir / "mcp.json")
        gemini_dir = home / ".gemini"
        if gemini_dir.exists() and not gemini:
            candidates.append(gemini_dir / "settings.json")
        for candidate in candidates:
            results.append(merge_json_config(candidate, entry))
    for result in results:
        print(result)
    if not results:
        print("No supported MCP host was detected for automatic registration.")
        print("Copy the mcpServers.robot-payload-cad entry from the generated config into the agent's MCP settings.")
    print("MCP server registration writes configuration only; restart/reload the agent and verify the connection.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

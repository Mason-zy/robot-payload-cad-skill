#!/usr/bin/env python3
"""Install/check MCP dependencies and register the local CAD + payload simulation servers."""
from __future__ import annotations
import argparse
import json
import os
import shutil
import subprocess
from pathlib import Path

LOCAL_NAME = "robot-payload-cad"
CAD_NAME = "build123d-mcp"


def atomic_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        shutil.copy2(path, path.with_suffix(path.suffix + ".bak"))
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    temp.replace(path)


def merge_json_config(path: Path, entries: dict, key: str = "mcpServers") -> str:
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
    servers.update(entries)
    atomic_json(path, data)
    return f"REGISTERED {path} ({', '.join(entries)})"


def run_cli(cmd: list[str], label: str) -> str:
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
    except Exception as exc:
        return f"FAILED {label}: {exc}"
    if proc.returncode == 0:
        return f"REGISTERED {label}"
    detail = (proc.stderr or proc.stdout).strip()
    if "already exists" in detail.lower() or "already configured" in detail.lower():
        return f"UNCHANGED {label}: an entry already exists; inspect it before replacing"
    return f"FAILED {label}: {detail}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--python", required=True, help="Python executable in the provisioned runtime")
    ap.add_argument("--server", required=True, help="Path to the bundled robot-payload-cad MCP server")
    ap.add_argument("--uv", required=True, help="uv executable in the provisioned runtime")
    ap.add_argument("--runtime-dir", required=True)
    ap.add_argument("--target", help="Explicit JSON MCP config path; merges into mcpServers")
    ap.add_argument("--no-auto", action="store_true", help="Only write the generic config fragment")
    args = ap.parse_args()

    py = str(Path(args.python).expanduser().resolve())
    server = str(Path(args.server).expanduser().resolve())
    uv = str(Path(args.uv).expanduser().resolve())
    runtime = Path(args.runtime_dir).expanduser().resolve()
    if not Path(py).exists() or not Path(server).exists():
        ap.error("Python executable and local MCP server file must exist")
    if not Path(uv).exists():
        fallback = shutil.which("uv")
        if fallback:
            uv = fallback
        else:
            ap.error("uv executable not found; install the requirements before MCP registration")

    entries = {
        LOCAL_NAME: {
            "command": py,
            "args": [server],
            "env": {"PYTHONUNBUFFERED": "1"},
        },
        CAD_NAME: {
            "command": uv,
            "args": ["tool", "run", "--python", "3.12", "build123d-mcp@latest"],
        },
    }
    runtime.mkdir(parents=True, exist_ok=True)
    snippet_path = runtime / "mcp-config.json"
    atomic_json(snippet_path, {"mcpServers": entries})
    print(f"Generic MCP config written: {snippet_path}")

    # This command downloads/caches build123d-mcp in uv's isolated tool environment.
    try:
        probe = subprocess.run(
            [uv, "tool", "run", "--python", "3.12", "build123d-mcp@latest", "--version"],
            capture_output=True, text=True, timeout=600,
        )
        if probe.returncode == 0:
            print(f"CAD MCP package ready: {(probe.stdout or probe.stderr).strip()}")
        else:
            print(f"WARNING: build123d-mcp preflight did not complete: {(probe.stderr or probe.stdout).strip()}")
            print("The generated MCP entry remains available; the host may download the package on first start.")
    except Exception as exc:
        print(f"WARNING: build123d-mcp preflight failed: {exc}")

    results = []
    if args.target:
        results.append(merge_json_config(Path(args.target).expanduser().resolve(), entries))
    elif not args.no_auto:
        claude = shutil.which("claude")
        if claude:
            for name, command in [
                (LOCAL_NAME, [py, server]),
                (CAD_NAME, [uv, "tool", "run", "--python", "3.12", "build123d-mcp@latest"]),
            ]:
                results.append(run_cli(
                    [claude, "mcp", "add", "--scope", "user", "--transport", "stdio", name, "--", *command],
                    f"Claude Code / {name}",
                ))

        gemini = shutil.which("gemini")
        if gemini:
            for name, command in [
                (LOCAL_NAME, [py, server]),
                (CAD_NAME, [uv, "tool", "run", "--python", "3.12", "build123d-mcp@latest"]),
            ]:
                results.append(run_cli(
                    [gemini, "mcp", "add", "--scope", "user", "--transport", "stdio", name, *command],
                    f"Gemini CLI / {name}",
                ))

        home = Path.home()
        candidates = []
        appdata = os.environ.get("APPDATA")
        if appdata:
            folder = Path(appdata) / "Claude"
            if folder.exists():
                candidates.append(folder / "claude_desktop_config.json")
        for folder in [
            home / "Library/Application Support/Claude",
            home / ".config/Claude",
        ]:
            if folder.exists():
                candidates.append(folder / "claude_desktop_config.json")
        cursor_dir = home / ".cursor"
        if cursor_dir.exists() or shutil.which("cursor"):
            candidates.append(cursor_dir / "mcp.json")
        gemini_dir = home / ".gemini"
        if gemini_dir.exists() and not gemini:
            candidates.append(gemini_dir / "settings.json")
        for candidate in candidates:
            results.append(merge_json_config(candidate, entries))

    for result in results:
        print(result)
    if not results:
        print("No supported MCP host was detected for automatic registration.")
        print("Copy both entries from the generated mcp-config.json into the agent host's MCP configuration.")
    print("Registration writes configuration only. Restart/reload the agent and verify both servers are connected and their tools are visible.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

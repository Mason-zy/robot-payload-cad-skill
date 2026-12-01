#!/usr/bin/env python3
"""Inspect robot-payload CAD assets, local runtime modules and helper executables."""
from __future__ import annotations
import argparse
import importlib.util
import json
import os
import shutil
from pathlib import Path

EXTS = {
    ".step", ".stp", ".brep", ".stl", ".obj", ".glb", ".gltf",
    ".urdf", ".xacro", ".xml", ".mjcf", ".sldprt", ".sldasm",
    ".pdf", ".yaml", ".yml", ".csv",
}
IGNORED = {".git", "node_modules", ".venv", "__pycache__", ".robot-payload-cad", "artifacts"}
MODULES = ["build123d", "OCP", "mujoco", "numpy", "scipy", "trimesh", "yaml", "matplotlib", "uv", "ocp_vscode", "coacd", "mcp", "pypdf"]
COMMANDS = ["git", "uv", "FreeCAD", "freecad", "OrcaSlicer", "orcaslicer"]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    root = Path(args.root).resolve()
    found = []
    for path in root.rglob("*"):
        if any(part in IGNORED for part in path.parts):
            continue
        if path.is_file() and path.suffix.lower() in EXTS:
            found.append({
                "path": str(path.relative_to(root)),
                "extension": path.suffix.lower(),
                "bytes": path.stat().st_size,
            })
    modules = {name: importlib.util.find_spec(name) is not None for name in MODULES}
    commands = {name: shutil.which(name) for name in COMMANDS}
    result = {
        "workspace": str(root),
        "python": os.sys.version,
        "modules": modules,
        "commands": commands,
        "files": found,
        "robot_candidates": [item for item in found if item["extension"] in {
            ".step", ".stp", ".urdf", ".xacro", ".xml", ".mjcf", ".sldprt", ".sldasm"
        }],
        "device_candidates": [item for item in found if item["extension"] in {
            ".step", ".stp", ".stl", ".obj", ".pdf"
        }],
    }
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(f"Workspace: {root}")
        print(f"Python: {os.sys.version}")
        print("Modules:", modules)
        print("Commands:", commands)
        print(f"Discovered files: {len(found)}")
        for item in found:
            print(item["path"])

if __name__ == "__main__":
    main()

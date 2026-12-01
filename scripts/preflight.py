#!/usr/bin/env python3
"""Inspect local robot-payload CAD workspace and Python capabilities."""
from __future__ import annotations
import argparse, importlib.util, json, os
from pathlib import Path

EXTS = {".step", ".stp", ".brep", ".stl", ".obj", ".glb", ".gltf", ".urdf", ".xacro", ".xml", ".mjcf", ".sldprt", ".sldasm", ".pdf", ".yaml", ".yml"}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    root = Path(args.root).resolve()
    ignored = {".git", "node_modules", ".venv", "__pycache__", ".robot-payload-cad"}
    found = []
    for p in root.rglob("*"):
        if any(part in ignored for part in p.parts):
            continue
        if p.is_file() and p.suffix.lower() in EXTS:
            found.append({"path": str(p.relative_to(root)), "extension": p.suffix.lower(), "bytes": p.stat().st_size})
    modules = ["build123d", "OCP", "mujoco", "trimesh", "yaml"]
    status = {m: importlib.util.find_spec(m) is not None for m in modules}
    result = {"workspace": str(root), "python": os.sys.version, "modules": status, "files": found,
              "robot_candidates": [x for x in found if x["extension"] in {".step",".stp",".urdf",".xacro",".xml",".mjcf",".sldprt",".sldasm"}],
              "device_candidates": [x for x in found if x["extension"] in {".step",".stp",".stl",".obj",".pdf"}]}
    print(json.dumps(result, indent=2, ensure_ascii=False) if args.json else
          f"Workspace: {root}\nModules: {status}\nDiscovered files: {len(found)}\n" +
          "\n".join(x["path"] for x in found))
if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Create a generic four-hole plate to smoke-test build123d exporters.

This is deliberately NOT a Unitree-specific mounting interface.
"""
from __future__ import annotations
import argparse
from pathlib import Path
from build123d import Align, Box, Cylinder, Pos, export_step, export_stl

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", default="artifacts/demo-mount")
    ap.add_argument("--length", type=float, default=100.0)
    ap.add_argument("--width", type=float, default=70.0)
    ap.add_argument("--thickness", type=float, default=6.0)
    ap.add_argument("--hole-diameter", type=float, default=6.5)
    ap.add_argument("--hole-offset-x", type=float, default=35.0)
    ap.add_argument("--hole-offset-y", type=float, default=20.0)
    a = ap.parse_args()
    out = Path(a.output).resolve()
    out.mkdir(parents=True, exist_ok=True)
    plate = Box(a.length, a.width, a.thickness, align=(Align.CENTER, Align.CENTER, Align.CENTER))
    for x in (-a.hole_offset_x, a.hole_offset_x):
        for y in (-a.hole_offset_y, a.hole_offset_y):
            cutter = Pos(x, y, 0) * Cylinder(a.hole_diameter / 2, a.thickness + 2)
            plate = plate - cutter
    step_path = out / "demo_mount.step"
    stl_path = out / "demo_mount.stl"
    export_step(plate, str(step_path))
    export_stl(plate, str(stl_path), tolerance=0.1, angular_tolerance=0.1)
    print(f"Created demo only (mm):\n{step_path}\n{stl_path}")
    print("WARNING: placeholder geometry; not a verified robot fit or manufacturing design.")
if __name__ == "__main__":
    main()

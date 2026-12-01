#!/usr/bin/env python3
"""Reimport a STEP export and compare its solids and bounds with the source CAD."""

from __future__ import annotations

import argparse
import json
from math import isfinite
from pathlib import Path

from build123d import import_step


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", type=Path, help="STEP assembly to reimport")
    parser.add_argument("--expected-solids", type=int, required=True, help="Solid count measured before export")
    parser.add_argument(
        "--expected-bounds-mm", type=float, nargs=6, required=True,
        metavar=("MIN_X", "MIN_Y", "MIN_Z", "MAX_X", "MAX_Y", "MAX_Z"),
        help="Source CAD bounding-box corners in millimetres and the exported frame",
    )
    parser.add_argument(
        "--bounds-tolerance-mm", type=float, default=0.001,
        help="Allowed STEP transfer error per coordinate in mm (default: 0.001)",
    )
    parser.add_argument("--report", type=Path, help="Optional JSON report path")
    args = parser.parse_args()

    path = args.step.expanduser().resolve()
    expected = args.expected_bounds_mm
    tolerance = args.bounds_tolerance_mm
    if not path.is_file():
        parser.error(f"STEP file does not exist: {path}")
    if args.expected_solids < 1:
        parser.error("expected solid count must be positive")
    if not all(isfinite(value) for value in expected) or any(a > b for a, b in zip(expected[:3], expected[3:])):
        parser.error("expected bounds must be finite with each minimum at or below its maximum")
    if not isfinite(tolerance) or tolerance < 0:
        parser.error("bounds tolerance must be finite and non-negative")

    assembly = import_step(path)
    solids = assembly.solids()
    box = assembly.bounding_box()
    actual = [*box.min, *box.max]
    bounds_error = max(abs(a - b) for a, b in zip(actual, expected))
    checks = {
        "valid_solids": bool(solids and assembly.is_valid and all(solid.is_valid for solid in solids)),
        "solid_count_matches": len(solids) == args.expected_solids,
        "bounds_match": bounds_error <= tolerance,
    }
    passed = all(checks.values())
    report = {
        "status": "PASS" if passed else "FAIL",
        "step": str(path),
        "expected_solid_count": args.expected_solids,
        "actual_solid_count": len(solids),
        "expected_bounds_mm": expected,
        "actual_bounds_mm": actual,
        "max_bounds_error_mm": bounds_error,
        "bounds_tolerance_mm": tolerance,
        "checks": checks,
    }
    text = json.dumps(report, indent=2)
    print(text)
    if args.report:
        destination = args.report.expanduser()
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(text + "\n", encoding="utf-8")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())

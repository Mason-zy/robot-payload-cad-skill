#!/usr/bin/env python3
"""Compare two positioned STEP B-Rep shapes for validity, overlap and clearance."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from build123d import import_step


def shape_summary(shape):
    bb = shape.bounding_box()
    return {
        "valid": bool(shape.is_valid),
        "solid_count": len(shape.solids()),
        "face_count": len(shape.faces()),
        "volume_model_units3": float(shape.volume),
        "bbox_min_model_units": [float(bb.min.X), float(bb.min.Y), float(bb.min.Z)],
        "bbox_max_model_units": [float(bb.max.X), float(bb.max.Y), float(bb.max.Z)],
        "bbox_size_model_units": [float(bb.size.X), float(bb.size.Y), float(bb.size.Z)],
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--part-a", required=True, help="First STEP file")
    p.add_argument("--part-b", required=True, help="Second STEP file")
    p.add_argument("--minimum-clearance", type=float, default=0.0,
                   help="Required separation in the same units as the imported STEP geometry")
    p.add_argument("--volume-tolerance", type=float, default=1e-6,
                   help="Ignore intersection volumes below this model-units-cubed threshold")
    p.add_argument("--unit-label", default="model_units",
                   help="Label for reported distances, e.g. mm after confirming both STEP files use mm")
    p.add_argument("--report", help="Optional JSON report output path")
    a = p.parse_args()
    path_a, path_b = Path(a.part_a).expanduser().resolve(), Path(a.part_b).expanduser().resolve()
    if not path_a.is_file() or not path_b.is_file():
        raise SystemExit("Both STEP input files must exist.")
    if a.minimum_clearance < 0 or a.volume_tolerance < 0:
        raise SystemExit("Clearance and volume tolerance must be non-negative.")

    shape_a, shape_b = import_step(str(path_a)), import_step(str(path_b))
    intersections = shape_a.intersect(shape_b)
    if intersections is None:
        items = []
    elif hasattr(intersections, "__iter__"):
        items = list(intersections)
    else:
        items = [intersections]
    overlap_volume = sum(max(0.0, float(getattr(item, "volume", 0.0))) for item in items)
    distance = float(shape_a.distance(shape_b))
    valid = bool(shape_a.is_valid and shape_b.is_valid)
    interference = overlap_volume > a.volume_tolerance
    clearance_ok = (not interference) and distance + 1e-9 >= a.minimum_clearance
    status = "FAIL" if (not valid or interference or not clearance_ok) else "PASS"

    result = {
        "status": status,
        "part_a": str(path_a),
        "part_b": str(path_b),
        "unit_label": a.unit_label,
        "valid_brep": valid,
        "positive_volume_interference": interference,
        "intersection_volume_model_units3": overlap_volume,
        "minimum_distance": distance,
        "required_clearance": a.minimum_clearance,
        "clearance_pass": clearance_ok,
        "volume_tolerance_model_units3": a.volume_tolerance,
        "part_a_geometry": shape_summary(shape_a),
        "part_b_geometry": shape_summary(shape_b),
        "warning": "Both STEP files must already be placed in the same assembly coordinate frame. Confirm units before interpreting dimensions. Intentional mating contact should be reviewed separately.",
    }
    output = json.dumps(result, indent=2, ensure_ascii=False)
    print(output)
    if a.report:
        report = Path(a.report).expanduser().resolve()
        report.parent.mkdir(parents=True, exist_ok=True)
        report.write_text(output + "\n", encoding="utf-8")
    if status != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()

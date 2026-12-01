#!/usr/bin/env python3
"""Validate two STEP shapes using OpenCascade through build123d.

The reference STEP should be a robot keep-out envelope or a robot model whose
intentional mating/contact surfaces have been excluded from the checked region.
All dimensions and transforms in this script are millimetres/degrees.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from build123d import Compound, Pos, Rot, import_step

def vec(text: str, label: str) -> list[float]:
    values=[float(item) for item in text.replace(",", " ").split()]
    if len(values)!=3:
        raise ValueError(f"{label} requires exactly 3 values")
    return values

def shape_summary(shape):
    box=shape.bounding_box()
    size=box.size
    return {
        "valid":bool(shape.is_valid),
        "solid_count":len(shape.solids()),
        "volume_mm3":float(shape.volume),
        "bbox_min_mm":[float(box.min.X),float(box.min.Y),float(box.min.Z)],
        "bbox_max_mm":[float(box.max.X),float(box.max.Y),float(box.max.Z)],
        "bbox_size_mm":[float(size.X),float(size.Y),float(size.Z)]
    }

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference-step",required=True,help="Robot keep-out/reference STEP")
    parser.add_argument("--payload-step",required=True,help="Payload module STEP")
    parser.add_argument("--translation-mm",default="0 0 0",help="Payload translation in reference frame")
    parser.add_argument("--rotation-deg",default="0 0 0",help="Payload XYZ Euler rotation in degrees")
    parser.add_argument("--minimum-clearance-mm",type=float,help="Optional required minimum clearance to reference")
    parser.add_argument("--output",default="static_fit_report.json")
    args=parser.parse_args()

    reference_path=Path(args.reference_step).resolve()
    payload_path=Path(args.payload_step).resolve()
    if not reference_path.is_file(): raise SystemExit(f"Reference STEP not found: {reference_path}")
    if not payload_path.is_file(): raise SystemExit(f"Payload STEP not found: {payload_path}")

    reference=import_step(str(reference_path))
    payload=import_step(str(payload_path))
    translation=vec(args.translation_mm,"--translation-mm")
    rotation=vec(args.rotation_deg,"--rotation-deg")
    placed=Pos(*translation)*Rot(*rotation)*payload

    assembly=Compound(label="static_fit_check",children=[reference,placed])
    clash,parts,overlap_volume=assembly.do_children_intersect()
    clearance=float(reference.distance(placed))
    reference_info=shape_summary(reference)
    payload_info=shape_summary(placed)

    valid=reference_info["valid"] and payload_info["valid"]
    clearance_ok=(args.minimum_clearance_mm is None or clearance+1e-9>=args.minimum_clearance_mm)
    passed=valid and not clash and clearance_ok
    result={
        "status":"PASS" if passed else "FAIL",
        "method":"OpenCascade exact B-Rep STEP intersection and minimum-distance check",
        "reference_step":str(reference_path),
        "payload_step":str(payload_path),
        "payload_transform":{"translation_mm":translation,"rotation_xyz_deg":rotation},
        "reference":reference_info,
        "payload":payload_info,
        "interference":{"detected":bool(clash),"overlap_volume_mm3":float(overlap_volume)},
        "minimum_distance_mm":clearance,
        "required_minimum_clearance_mm":args.minimum_clearance_mm,
        "clearance_ok":clearance_ok,
        "limitations":[
            "Reference geometry must exclude intentional mounting-contact regions or those contacts may be reported as interference.",
            "This validates only the supplied static geometry and transform; it does not prove fastener engagement, strength, vibration resistance, printability, or dynamic clearance."
        ]
    }
    output=Path(args.output).resolve()
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(json.dumps(result,indent=2))
    print(f"Report written: {output}")
    if not passed: raise SystemExit(1)

if __name__=="__main__": main()

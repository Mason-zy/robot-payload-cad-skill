#!/usr/bin/env python3
"""Create a derived MJCF copy and attach a fixed payload mesh to an inspected body.

The source model directory is copied; the source MJCF is never edited.
Mesh scale defaults to 0.001 because CAD exports are commonly millimetres.
Confirm units before using that default.
"""
from __future__ import annotations
import argparse
import json
import shutil
import xml.etree.ElementTree as ET
from pathlib import Path

def vec(text: str, count: int, label: str) -> list[float]:
    values=[float(x) for x in text.replace(",", " ").split()]
    if len(values)!=count:
        raise ValueError(f"{label} requires {count} numbers, got {len(values)}")
    return values

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--model-root",required=True,help="Directory containing the complete source MJCF asset tree")
    p.add_argument("--mjcf",required=True,help="MJCF path relative to model-root (or absolute path inside it)")
    p.add_argument("--output-dir",required=True,help="New derived model directory; must be outside model-root")
    p.add_argument("--parent-body",required=True,help="Exact body name discovered from the source MJCF")
    p.add_argument("--payload-name",default="payload_module")
    p.add_argument("--collision-mesh",required=True)
    p.add_argument("--visual-mesh")
    p.add_argument("--mesh-scale",default="0.001 0.001 0.001",help="Scale in MuJoCo metres per source mesh unit")
    p.add_argument("--pos-m",default="0 0 0",help="Payload origin in parent-body frame, metres")
    p.add_argument("--quat",default="1 0 0 0",help="MuJoCo quaternion, scalar first")
    p.add_argument("--mass-kg",type=float)
    p.add_argument("--diaginertia-kgm2",help="Three diagonal inertia values; only use if sourced/calculated")
    p.add_argument("--cog-m",default="0 0 0")
    a=p.parse_args()

    root=Path(a.model_root).resolve()
    source=Path(a.mjcf)
    if not source.is_absolute(): source=(root/source).resolve()
    try: rel_xml=source.relative_to(root)
    except ValueError: raise SystemExit("MJCF must be located inside --model-root")
    if not source.is_file(): raise SystemExit(f"MJCF not found: {source}")

    out=Path(a.output_dir).resolve()
    if out==root or root in out.parents:
        raise SystemExit("Choose an output directory outside the source model directory.")
    if out.exists() and any(out.iterdir()):
        print(f"WARNING: output directory exists; matching files may be overwritten: {out}")
    shutil.copytree(root,out,dirs_exist_ok=True,ignore=shutil.ignore_patterns(".git",".venv","__pycache__"))
    derived=out/rel_xml
    derived.parent.mkdir(parents=True,exist_ok=True)

    collision=Path(a.collision_mesh).resolve()
    if not collision.is_file(): raise SystemExit(f"Collision mesh not found: {collision}")
    scale=vec(a.mesh_scale,3,"--mesh-scale")
    pos=vec(a.pos_m,3,"--pos-m")
    quat=vec(a.quat,4,"--quat")
    if any(v <= 0 for v in scale):
        raise SystemExit("--mesh-scale values must all be positive.")
    if abs(sum(v*v for v in quat)-1.0) > 1e-3:
        raise SystemExit("--quat must be a normalized MuJoCo quaternion.")

    tree=ET.parse(derived)
    xmlroot=tree.getroot()
    asset=xmlroot.find("asset")
    if asset is None:
        asset=ET.Element("asset")
        worldbody=xmlroot.find("worldbody")
        if worldbody is None: raise SystemExit("MJCF has no <worldbody> element")
        xmlroot.insert(list(xmlroot).index(worldbody),asset)

    # MuJoCo resolves mesh file paths relative to compiler.meshdir when set.
    compiler=xmlroot.find("compiler")
    meshdir=(compiler.get("meshdir","") if compiler is not None else "")
    asset_root=(derived.parent/meshdir).resolve() if meshdir else derived.parent.resolve()
    try:
        asset_root.relative_to(out)
    except ValueError:
        raise SystemExit("The MJCF meshdir resolves outside the derived model directory. Copy the mesh assets into the model tree or adjust meshdir before attaching a payload.")
    payload_dir=asset_root/"payload_assets"
    payload_dir.mkdir(parents=True,exist_ok=True)
    collision_dst=payload_dir/collision.name
    shutil.copy2(collision,collision_dst)

    collision_asset=f"{a.payload_name}_collision_mesh"
    collision_rel=Path(__import__("os").path.relpath(collision_dst,asset_root)).as_posix()
    ET.SubElement(asset,"mesh",{"name":collision_asset,"file":collision_rel,"scale":" ".join(map(str,scale))})

    visual_asset=collision_asset
    if a.visual_mesh:
        visual=Path(a.visual_mesh).resolve()
        if not visual.is_file(): raise SystemExit(f"Visual mesh not found: {visual}")
        visual_dst=payload_dir/visual.name
        shutil.copy2(visual,visual_dst)
        visual_asset=f"{a.payload_name}_visual_mesh"
        visual_rel=Path(__import__("os").path.relpath(visual_dst,asset_root)).as_posix()
        ET.SubElement(asset,"mesh",{"name":visual_asset,"file":visual_rel,"scale":" ".join(map(str,scale))})

    parent=None
    for body in xmlroot.iter("body"):
        if body.get("name")==a.parent_body:
            parent=body
            break
    if parent is None: raise SystemExit(f"Parent body not found: {a.parent_body}. Inspect the model first.")

    body_attrs={"name":a.payload_name,"pos":" ".join(map(str,pos)),"quat":" ".join(map(str,quat))}
    payload=ET.SubElement(parent,"body",body_attrs)
    if a.mass_kg is not None or a.diaginertia_kgm2:
        if a.mass_kg is None or not a.diaginertia_kgm2:
            raise SystemExit("Provide both --mass-kg and --diaginertia-kgm2, or neither.")
        if a.mass_kg <= 0:
            raise SystemExit("--mass-kg must be positive.")
        inertia=vec(a.diaginertia_kgm2,3,"--diaginertia-kgm2")
        if any(v <= 0 for v in inertia):
            raise SystemExit("Principal inertia values must be positive.")
        if inertia[0]+inertia[1] < inertia[2] or inertia[0]+inertia[2] < inertia[1] or inertia[1]+inertia[2] < inertia[0]:
            raise SystemExit("Principal inertia values violate rigid-body triangle inequalities.")
        cog=vec(a.cog_m,3,"--cog-m")
        ET.SubElement(payload,"inertial",{
            "pos":" ".join(map(str,cog)),
            "mass":str(a.mass_kg),
            "diaginertia":" ".join(map(str,inertia))
        })
    ET.SubElement(payload,"geom",{
        "name":f"{a.payload_name}_collision",
        "type":"mesh","mesh":collision_asset,
        "contype":"1","conaffinity":"1","mass":"0"
    })
    if a.visual_mesh:
        ET.SubElement(payload,"geom",{
            "name":f"{a.payload_name}_visual",
            "type":"mesh","mesh":visual_asset,
            "contype":"0","conaffinity":"0","mass":"0"
        })
    ET.indent(tree,space="  ")
    tree.write(derived,encoding="utf-8",xml_declaration=True)

    # Compile the derived model before reporting success. This catches broken
    # XML, missing mesh references, invalid geoms and incompatible body edits.
    import mujoco
    compiled=mujoco.MjModel.from_xml_path(str(derived))

    result={
        "source_mjcf":str(source),"derived_mjcf":str(derived),
        "compiled":True,"nq":compiled.nq,"nv":compiled.nv,"nu":compiled.nu,"ngeom":compiled.ngeom,
        "parent_body":a.parent_body,"payload_body":a.payload_name,
        "collision_mesh":str(collision_dst),"visual_mesh":str(payload_dir/Path(a.visual_mesh).name) if a.visual_mesh else None,
        "mesh_scale":scale,"pos_m":pos,"quat_wxyz":quat,
        "mass_inertia_supplied":a.mass_kg is not None,
        "dynamics_note":"Mass/inertia not supplied: geometry-only fixed payload; do not use for quantitative dynamic response." if a.mass_kg is None else "Mass/inertia supplied; verify source and frame."
    }
    print(json.dumps(result,indent=2))
if __name__=="__main__": main()

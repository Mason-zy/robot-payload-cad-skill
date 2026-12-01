"""Agent-neutral MCP tools for headless robot payload CAD and MuJoCo validation.

MCP transport: stdio. All filesystem paths are local to the machine running this server.
"""
from __future__ import annotations

import json
import logging
import math
import os
import shutil
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

from mcp.server import MCPServer

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("robot-payload-cad")

mcp = MCPServer(
    "robot-payload-cad",
    instructions=(
        "Headless CAD and robot payload simulation tools. Use exact sourced dimensions; "
        "never infer interfaces from photos. Distinguish static CAD checks, sampled poses, "
        "and controller-driven dynamics. Paths refer to the local machine."
    ),
)


def _path(value: str, *, must_exist: bool = True) -> Path:
    p = Path(value).expanduser().resolve()
    if must_exist and not p.exists():
        raise FileNotFoundError(f"File or directory not found: {p}")
    return p


def _vec3(value: Any, label: str) -> list[float]:
    if not isinstance(value, (list, tuple)) or len(value) != 3:
        raise ValueError(f"{label} must contain exactly 3 numbers")
    result = [float(v) for v in value]
    if not all(math.isfinite(v) for v in result):
        raise ValueError(f"{label} must contain finite numbers")
    return result


def _shape_summary(shape: Any) -> dict[str, Any]:
    bb = shape.bounding_box()
    solids = shape.solids()
    return {
        "valid": bool(shape.is_valid),
        "shape_type": str(shape.shape_type),
        "solid_count": len(solids),
        "face_count": len(shape.faces()),
        "volume_mm3": float(shape.volume),
        "area_mm2": float(shape.area),
        "bbox_min_mm": [float(bb.min.X), float(bb.min.Y), float(bb.min.Z)],
        "bbox_max_mm": [float(bb.max.X), float(bb.max.Y), float(bb.max.Z)],
        "bbox_size_mm": [float(bb.size.X), float(bb.size.Y), float(bb.size.Z)],
    }


def _mujoco_name(model: Any, object_type: Any, object_id: int) -> str:
    import mujoco
    return mujoco.mj_id2name(model, object_type, object_id) or f"unnamed_{object_id}"


def _payload_contacts(model: Any, data: Any, payload_geom_names: set[str], threshold: float) -> list[dict[str, Any]]:
    import mujoco
    found: list[dict[str, Any]] = []
    for index in range(data.ncon):
        contact = data.contact[index]
        g1 = _mujoco_name(model, mujoco.mjtObj.mjOBJ_GEOM, int(contact.geom1))
        g2 = _mujoco_name(model, mujoco.mjtObj.mjOBJ_GEOM, int(contact.geom2))
        if payload_geom_names and g1 not in payload_geom_names and g2 not in payload_geom_names:
            continue
        distance = float(contact.dist)
        if distance <= threshold:
            found.append({
                "geom1": g1,
                "geom2": g2,
                "distance_m": distance,
                "penetrating": distance < -1e-8,
            })
    return found


@mcp.tool()
def workspace_preflight(root: str = ".") -> dict[str, Any]:
    """Scan a workspace for robot/device CAD files and report installed runtime modules."""
    import importlib.util
    base = _path(root)
    extensions = {
        ".step", ".stp", ".brep", ".stl", ".obj", ".glb", ".gltf",
        ".urdf", ".xacro", ".xml", ".mjcf", ".sldprt", ".sldasm",
        ".pdf", ".yaml", ".yml",
    }
    ignored = {".git", "node_modules", ".venv", "__pycache__", ".robot-payload-cad"}
    files = []
    for item in base.rglob("*"):
        if any(part in ignored for part in item.parts):
            continue
        if item.is_file() and item.suffix.lower() in extensions:
            files.append({
                "path": str(item.relative_to(base)),
                "extension": item.suffix.lower(),
                "bytes": item.stat().st_size,
            })
    modules = ["build123d", "OCP", "mujoco", "trimesh", "yaml", "mcp", "pypdf"]
    return {
        "workspace": str(base),
        "modules": {name: importlib.util.find_spec(name) is not None for name in modules},
        "candidate_files": files,
        "robot_model_candidates": [
            f for f in files if f["extension"] in {".step", ".stp", ".urdf", ".xacro", ".xml", ".mjcf", ".sldprt", ".sldasm"}
        ],
        "device_model_or_datasheet_candidates": [
            f for f in files if f["extension"] in {".step", ".stp", ".stl", ".obj", ".pdf"}
        ],
    }


@mcp.tool()
def cad_inspect_step(step_path: str) -> dict[str, Any]:
    """Import a STEP file with OpenCascade and report B-Rep validity, solids, volume and bounding box (mm)."""
    from build123d import import_step
    source = _path(step_path)
    shape = import_step(str(source))
    return {"file": str(source), **_shape_summary(shape)}


@mcp.tool()
def cad_check_interference(
    step_a: str,
    step_b: str,
    minimum_clearance_mm: float = 0.0,
    volume_tolerance_mm3: float = 1e-6,
) -> dict[str, Any]:
    """Check two STEP solids for positive-volume overlap and minimum separation."""
    from build123d import import_step
    a_path, b_path = _path(step_a), _path(step_b)
    if minimum_clearance_mm < 0 or volume_tolerance_mm3 < 0:
        raise ValueError("Clearance and volume tolerance must be non-negative")
    a, b = import_step(str(a_path)), import_step(str(b_path))
    intersections = a.intersect(b)
    overlap_volume = sum(max(0.0, float(item.volume)) for item in intersections)
    distance = float(a.distance(b))
    interferes = overlap_volume > volume_tolerance_mm3
    return {
        "step_a": str(a_path),
        "step_b": str(b_path),
        "positive_volume_interference": interferes,
        "intersection_volume_mm3": overlap_volume,
        "minimum_distance_mm": distance,
        "minimum_clearance_mm": float(minimum_clearance_mm),
        "clearance_pass": (not interferes) and distance + 1e-8 >= minimum_clearance_mm,
        "note": "Intentional mating contact must be excluded or separately approved; this tool only compares the supplied shapes.",
    }


@mcp.tool()
def cad_create_plate(
    output_dir: str,
    length_mm: float,
    width_mm: float,
    thickness_mm: float,
    hole_diameter_mm: float,
    hole_offset_x_mm: float,
    hole_offset_y_mm: float,
    name: str = "mount_plate",
) -> dict[str, Any]:
    """Create a generic parametric four-hole plate and export STEP/STL. This is not a robot-specific interface."""
    from build123d import Align, Box, Cylinder, Pos, export_step, export_stl
    values = [length_mm, width_mm, thickness_mm, hole_diameter_mm, hole_offset_x_mm, hole_offset_y_mm]
    if not all(math.isfinite(float(v)) for v in values):
        raise ValueError("All dimensions must be finite")
    if min(length_mm, width_mm, thickness_mm, hole_diameter_mm) <= 0:
        raise ValueError("Plate dimensions and hole diameter must be positive")
    if hole_offset_x_mm <= 0 or hole_offset_y_mm <= 0:
        raise ValueError("Hole offsets must be positive")
    if hole_offset_x_mm + hole_diameter_mm / 2 >= length_mm / 2:
        raise ValueError("X hole offset places a hole outside the plate")
    if hole_offset_y_mm + hole_diameter_mm / 2 >= width_mm / 2:
        raise ValueError("Y hole offset places a hole outside the plate")
    out = _path(output_dir, must_exist=False)
    out.mkdir(parents=True, exist_ok=True)
    part = Box(length_mm, width_mm, thickness_mm, align=(Align.CENTER, Align.CENTER, Align.CENTER))
    for x in (-hole_offset_x_mm, hole_offset_x_mm):
        for y in (-hole_offset_y_mm, hole_offset_y_mm):
            cutter = Pos(x, y, 0) * Cylinder(hole_diameter_mm / 2, thickness_mm + 2)
            part = part - cutter
    step_file, stl_file = out / f"{name}.step", out / f"{name}.stl"
    export_step(part, str(step_file))
    export_stl(part, str(stl_file), tolerance=0.05, angular_tolerance=0.1)
    return {
        "status": "CONCEPT_ONLY",
        "warning": "Generic plate only. Not a verified Unitree mounting interface or print-ready design.",
        "step": str(step_file),
        "stl": str(stl_file),
        **_shape_summary(part),
    }


@mcp.tool()
def mujoco_inspect_mjcf(model_path: str) -> dict[str, Any]:
    """Load an MJCF model and report actual body, geom, joint and actuator names plus state dimensions."""
    import mujoco
    source = _path(model_path)
    model = mujoco.MjModel.from_xml_path(str(source))
    bodies = [
        {
            "id": i,
            "name": _mujoco_name(model, mujoco.mjtObj.mjOBJ_BODY, i),
            "parent_id": int(model.body_parentid[i]),
            "mass_kg": float(model.body_mass[i]),
            "local_pos_m": model.body_pos[i].tolist(),
        }
        for i in range(model.nbody)
    ]
    geoms = [
        {
            "id": i,
            "name": _mujoco_name(model, mujoco.mjtObj.mjOBJ_GEOM, i),
            "body": _mujoco_name(model, mujoco.mjtObj.mjOBJ_BODY, int(model.geom_bodyid[i])),
            "type": int(model.geom_type[i]),
        }
        for i in range(model.ngeom)
    ]
    joints = [
        {
            "id": i,
            "name": _mujoco_name(model, mujoco.mjtObj.mjOBJ_JOINT, i),
            "qpos_address": int(model.jnt_qposadr[i]),
            "dof_address": int(model.jnt_dofadr[i]),
            "type": int(model.jnt_type[i]),
        }
        for i in range(model.njnt)
    ]
    actuators = [
        _mujoco_name(model, mujoco.mjtObj.mjOBJ_ACTUATOR, i)
        for i in range(model.nu)
    ]
    return {
        "model": str(source),
        "nq": model.nq, "nv": model.nv, "nu": model.nu,
        "nbody": model.nbody, "ngeom": model.ngeom, "njnt": model.njnt,
        "bodies": bodies, "geoms": geoms, "joints": joints, "actuators": actuators,
    }


@mcp.tool()
def mujoco_attach_payload_mesh(
    model_path: str,
    mesh_path: str,
    output_dir: str,
    parent_body_name: str,
    payload_body_name: str,
    payload_geom_name: str,
    mount_pos_m: list[float],
    mesh_scale: list[float],
    mount_quat_wxyz: list[float] | None = None,
    payload_mass_kg: float | None = None,
    inertial_pos_m: list[float] | None = None,
    diaginertia_kgm2: list[float] | None = None,
) -> dict[str, Any]:
    """Create a derived MJCF copy and attach a payload mesh to an inspected body; validates the resulting model.

    mesh_scale must be explicit (for build123d STEP/STL in mm use [0.001, 0.001, 0.001]).
    For dynamics, provide mass and principal diagonal inertia in kg/m^2 together. If omitted,
    the payload geom is collision-only and contributes no payload mass/inertia.
    """
    import mujoco
    src = _path(model_path)
    mesh_src = _path(mesh_path)
    pos = _vec3(mount_pos_m, "mount_pos_m")
    scale = _vec3(mesh_scale, "mesh_scale")
    if any(v <= 0 for v in scale):
        raise ValueError("mesh_scale values must be positive")
    quat = [1.0, 0.0, 0.0, 0.0] if mount_quat_wxyz is None else [float(v) for v in mount_quat_wxyz]
    if len(quat) != 4 or not all(math.isfinite(v) for v in quat):
        raise ValueError("mount_quat_wxyz must contain four finite values")
    if abs(sum(v * v for v in quat) - 1.0) > 1e-3:
        raise ValueError("mount_quat_wxyz must be normalized")
    if (payload_mass_kg is None) != (diaginertia_kgm2 is None):
        raise ValueError("Provide both payload_mass_kg and diaginertia_kgm2, or neither")
    inertia = None
    if payload_mass_kg is not None:
        if payload_mass_kg <= 0:
            raise ValueError("payload_mass_kg must be positive")
        inertia = _vec3(diaginertia_kgm2, "diaginertia_kgm2")
        if any(v <= 0 for v in inertia):
            raise ValueError("All principal inertia values must be positive")
        if inertia[0] + inertia[1] < inertia[2] or inertia[0] + inertia[2] < inertia[1] or inertia[1] + inertia[2] < inertia[0]:
            raise ValueError("Principal inertia values violate the rigid-body triangle inequalities")
    out = _path(output_dir, must_exist=False)
    if out.exists() and any(out.iterdir()):
        raise FileExistsError(f"Refusing to overwrite non-empty output directory: {out}")
    out.mkdir(parents=True, exist_ok=True)
    model_dir = out / "model"
    try:
        output_relative_to_source = out.relative_to(src.parent)
    except ValueError:
        output_relative_to_source = None

    def ignore_derived_output(directory: str, names: list[str]) -> set[str]:
        # If the output directory is nested under the source model folder, omit
        # its top-level path during copy to avoid recursively copying the output.
        if output_relative_to_source and Path(directory).resolve() == src.parent:
            first_output_component = output_relative_to_source.parts[0]
            if first_output_component in names:
                return {first_output_component}
        return set()

    shutil.copytree(
        src.parent,
        model_dir,
        dirs_exist_ok=True,
        ignore=ignore_derived_output,
    )
    derived_xml = model_dir / src.name
    if not derived_xml.exists():
        raise FileNotFoundError(f"Copied model XML not found: {derived_xml}")
    tree = ET.parse(derived_xml)
    root = tree.getroot()
    compiler = root.find("compiler")
    meshdir_value = compiler.get("meshdir", "") if compiler is not None else ""
    mesh_base = (model_dir / meshdir_value).resolve() if meshdir_value else model_dir
    if Path(meshdir_value).is_absolute():
        raise ValueError("Absolute compiler meshdir is not portable; normalize it before attaching a payload")
    mesh_base.mkdir(parents=True, exist_ok=True)
    payload_assets = mesh_base / "payload_assets"
    payload_assets.mkdir(parents=True, exist_ok=True)
    mesh_dest = payload_assets / mesh_src.name
    shutil.copy2(mesh_src, mesh_dest)
    mesh_file = Path(os.path.relpath(mesh_dest, mesh_base)).as_posix()
    asset = root.find("asset")
    if asset is None:
        asset = ET.Element("asset")
        worldbody = root.find("worldbody")
        insert_at = list(root).index(worldbody) if worldbody is not None else len(root)
        root.insert(insert_at, asset)
    mesh_name = f"{payload_geom_name}_mesh"
    if any(node.get("name") == mesh_name for node in asset.findall("mesh")):
        raise ValueError(f"Mesh asset name already exists: {mesh_name}")
    ET.SubElement(asset, "mesh", {
        "name": mesh_name,
        "file": mesh_file,
        "scale": " ".join(f"{v:.9g}" for v in scale),
    })
    parent = next((node for node in root.iter("body") if node.get("name") == parent_body_name), None)
    if parent is None:
        raise ValueError(f"Body {parent_body_name!r} not found in the copied MJCF. Inspect the model first; included files may need to be flattened.")
    if any(node.get("name") == payload_body_name for node in root.iter("body")):
        raise ValueError(f"Payload body name already exists: {payload_body_name}")
    body = ET.SubElement(parent, "body", {
        "name": payload_body_name,
        "pos": " ".join(f"{v:.9g}" for v in pos),
        "quat": " ".join(f"{v:.9g}" for v in quat),
    })
    if payload_mass_kg is not None:
        inertial_pos = [0.0, 0.0, 0.0] if inertial_pos_m is None else _vec3(inertial_pos_m, "inertial_pos_m")
        ET.SubElement(body, "inertial", {
            "pos": " ".join(f"{v:.9g}" for v in inertial_pos),
            "mass": f"{float(payload_mass_kg):.9g}",
            "diaginertia": " ".join(f"{v:.9g}" for v in inertia),
        })
    ET.SubElement(body, "geom", {
        "name": payload_geom_name,
        "type": "mesh",
        "mesh": mesh_name,
        "contype": "1",
        "conaffinity": "1",
        "density": "0",
        "rgba": "0.2 0.65 0.9 1",
    })
    tree.write(derived_xml, encoding="utf-8", xml_declaration=True)
    compiled = mujoco.MjModel.from_xml_path(str(derived_xml))
    return {
        "status": "PASS",
        "derived_mjcf": str(derived_xml),
        "payload_body": payload_body_name,
        "payload_geom": payload_geom_name,
        "parent_body": parent_body_name,
        "mesh_file": str(mesh_dest),
        "mesh_scale": scale,
        "mass_accounted": payload_mass_kg is not None,
        "payload_mass_kg": payload_mass_kg,
        "compiled_nq": compiled.nq,
        "compiled_ngeom": compiled.ngeom,
        "warning": "MuJoCo mesh collision uses convex collision geometry. Concave payloads need conservative primitives or convex decomposition; verify the collision proxy visually.",
    }


@mcp.tool()
def mujoco_scan_poses(
    model_path: str,
    qpos_samples: list[list[float]],
    payload_geom_names: list[str],
    contact_distance_threshold_m: float = 0.0,
) -> dict[str, Any]:
    """Kinematically scan supplied MuJoCo qpos samples and report contacts involving named payload geoms.

    This is sampled-pose checking, not a dynamic gait/controller simulation.
    """
    import mujoco
    source = _path(model_path)
    model = mujoco.MjModel.from_xml_path(str(source))
    if not qpos_samples:
        raise ValueError("qpos_samples must contain at least one pose")
    data = mujoco.MjData(model)
    payload_names = set(payload_geom_names)
    unknown = payload_names - {
        _mujoco_name(model, mujoco.mjtObj.mjOBJ_GEOM, i) for i in range(model.ngeom)
    }
    if unknown:
        raise ValueError(f"Unknown payload geom names: {sorted(unknown)}")
    samples = []
    for index, qpos in enumerate(qpos_samples):
        if len(qpos) != model.nq:
            raise ValueError(f"Pose {index} has {len(qpos)} qpos values; model requires nq={model.nq}")
        data.qpos[:] = qpos
        data.qvel[:] = 0
        data.ctrl[:] = 0
        mujoco.mj_forward(model, data)
        contacts = _payload_contacts(model, data, payload_names, float(contact_distance_threshold_m))
        samples.append({
            "sample_index": index,
            "qpos": [float(v) for v in qpos],
            "payload_contact_count": len(contacts),
            "contacts": contacts,
        })
    total = sum(s["payload_contact_count"] for s in samples)
    penetrating = any(c["penetrating"] for s in samples for c in s["contacts"])
    return {
        "status": "FAIL" if penetrating else ("CONTACTS" if total else "PASS"),
        "model": str(source),
        "sample_count": len(samples),
        "payload_geom_names": sorted(payload_names),
        "contact_distance_threshold_m": contact_distance_threshold_m,
        "total_payload_contacts": total,
        "penetration_detected": penetrating,
        "samples": samples,
        "limitation": "Only the supplied qpos samples were checked. This does not simulate interpolation, velocity, acceleration, actuator dynamics, or unsampled poses.",
    }


@mcp.tool()
def mujoco_run_controls(
    model_path: str,
    control_sequence: list[list[float]],
    payload_geom_names: list[str],
    steps_per_control: int = 100,
    initial_qpos: list[float] | None = None,
    contact_distance_threshold_m: float = 0.0,
) -> dict[str, Any]:
    """Run MuJoCo physics steps for a supplied control sequence and record payload contacts.

    This is a real MuJoCo integration run for the supplied controls, not proof that the controls
    represent the physical robot's validated gait controller.
    """
    import mujoco
    source = _path(model_path)
    model = mujoco.MjModel.from_xml_path(str(source))
    if model.nu <= 0:
        raise ValueError("This model has no actuators (nu=0); use mujoco_scan_poses with a real joint trajectory instead")
    if not control_sequence:
        raise ValueError("control_sequence must contain at least one control vector")
    if steps_per_control <= 0:
        raise ValueError("steps_per_control must be positive")
    data = mujoco.MjData(model)
    if initial_qpos is not None:
        if len(initial_qpos) != model.nq:
            raise ValueError(f"initial_qpos must contain nq={model.nq} values")
        data.qpos[:] = initial_qpos
    payload_names = set(payload_geom_names)
    all_contacts = []
    for frame, control in enumerate(control_sequence):
        if len(control) != model.nu:
            raise ValueError(f"Control frame {frame} has {len(control)} values; model requires nu={model.nu}")
        data.ctrl[:] = control
        for _ in range(steps_per_control):
            mujoco.mj_step(model, data)
            contacts = _payload_contacts(model, data, payload_names, float(contact_distance_threshold_m))
            if contacts:
                all_contacts.append({
                    "frame": frame,
                    "simulation_time_s": float(data.time),
                    "contacts": contacts,
                })
    penetrating = any(c["penetrating"] for frame in all_contacts for c in frame["contacts"])
    return {
        "status": "FAIL" if penetrating else ("CONTACTS" if all_contacts else "PASS"),
        "model": str(source),
        "control_frames": len(control_sequence),
        "steps_per_control": steps_per_control,
        "simulation_time_s": float(data.time),
        "payload_geom_names": sorted(payload_names),
        "contact_frame_count": len(all_contacts),
        "penetration_detected": penetrating,
        "contact_events": all_contacts,
        "limitation": "Results apply only to this supplied control sequence, initial state, model and timestep. This is not a validation of the real robot controller unless the supplied controls came from that controller.",
    }


if __name__ == "__main__":
    mcp.run()

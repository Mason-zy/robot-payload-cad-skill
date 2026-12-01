#!/usr/bin/env python3
"""Inspect a MuJoCo MJCF model: bodies, joints, actuators, and dimensions."""
from __future__ import annotations
import argparse, json
from pathlib import Path
import mujoco

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("model", help="Path to MJCF XML")
    args = ap.parse_args()
    path = Path(args.model).resolve()
    model = mujoco.MjModel.from_xml_path(str(path))
    bodies = []
    for i in range(model.nbody):
        name = mujoco.mj_id2name(model, mujoco.mjtObj.mjOBJ_BODY, i) or f"body_{i}"
        bodies.append({"id": i, "name": name, "parent_id": int(model.body_parentid[i]),
                       "pos": model.body_pos[i].tolist(), "mass": float(model.body_mass[i])})
    joints = []
    for i in range(model.njnt):
        name = mujoco.mj_id2name(model, mujoco.mjtObj.mjOBJ_JOINT, i) or f"joint_{i}"
        joints.append({"id": i, "name": name, "type": int(model.jnt_type[i]),
                       "qpos_address": int(model.jnt_qposadr[i]), "dof_address": int(model.jnt_dofadr[i])})
    result = {"model": str(path), "nq": model.nq, "nv": model.nv, "nu": model.nu,
              "nbody": model.nbody, "njnt": model.njnt, "ngeom": model.ngeom,
              "bodies": bodies, "joints": joints}
    print(json.dumps(result, indent=2))
if __name__ == "__main__":
    main()

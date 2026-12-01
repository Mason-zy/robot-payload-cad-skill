#!/usr/bin/env python3
"""Scan supplied MuJoCo qpos samples for contacts involving payload geoms.

This is a kinematic pose scan (mj_forward at sampled qpos), not a dynamic gait simulation.
CSV columns must be qpos_0 ... qpos_(nq-1); an optional time column is copied to the report.
"""
from __future__ import annotations
import argparse
import csv
import json
from pathlib import Path
import mujoco

def name(model, obj, idx):
    value=mujoco.mj_id2name(model,obj,int(idx))
    return value if value else f"unnamed_{idx}"

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--model",required=True,help="Derived MJCF containing the payload")
    p.add_argument("--poses",required=True,help="CSV with qpos_0 ... qpos_N columns")
    p.add_argument("--payload-geom-prefix",default="payload_",help="Only report contacts where one geom name starts with this prefix")
    p.add_argument("--penetration-tolerance",type=float,default=1e-5,help="Penetration threshold in metres")
    p.add_argument("--output",default="mujoco_pose_contacts.json")
    a=p.parse_args()

    model_path=Path(a.model).resolve()
    model=mujoco.MjModel.from_xml_path(str(model_path))
    data=mujoco.MjData(model)
    pose_path=Path(a.poses).resolve()
    records=[]
    qcols=[f"qpos_{i}" for i in range(model.nq)]
    with pose_path.open("r",newline="",encoding="utf-8-sig") as f:
        reader=csv.DictReader(f)
        if not reader.fieldnames: raise SystemExit("Pose CSV has no header.")
        missing=[col for col in qcols if col not in reader.fieldnames]
        if missing: raise SystemExit(f"Pose CSV missing columns: {missing}")
        for row_index,row in enumerate(reader):
            data.qpos[:]=[float(row[col]) for col in qcols]
            data.qvel[:]=0
            if model.nu: data.ctrl[:]=0
            mujoco.mj_forward(model,data)
            contacts=[]
            for i in range(data.ncon):
                contact=data.contact[i]
                g1=int(contact.geom1); g2=int(contact.geom2)
                n1=name(model,mujoco.mjtObj.mjOBJ_GEOM,g1)
                n2=name(model,mujoco.mjtObj.mjOBJ_GEOM,g2)
                if not (n1.startswith(a.payload_geom_prefix) or n2.startswith(a.payload_geom_prefix)):
                    continue
                b1=int(model.geom_bodyid[g1]); b2=int(model.geom_bodyid[g2])
                contacts.append({
                    "geom1":n1,"body1":name(model,mujoco.mjtObj.mjOBJ_BODY,b1),
                    "geom2":n2,"body2":name(model,mujoco.mjtObj.mjOBJ_BODY,b2),
                    "distance_m":float(contact.dist),
                    "penetrating":float(contact.dist)<-a.penetration_tolerance
                })
            records.append({
                "sample_index":row_index,
                "time":float(row["time"]) if row.get("time") else None,
                "payload_contact_count":len(contacts),
                "penetration_count":sum(1 for c in contacts if c["penetrating"]),
                "contacts":contacts
            })
    output={
        "model":str(model_path),"pose_csv":str(pose_path),
        "method":"kinematic pose scan using mj_forward; no time integration/controller was run",
        "payload_geom_prefix":a.payload_geom_prefix,
        "samples":len(records),
        "samples_with_payload_contacts":sum(1 for r in records if r["payload_contact_count"]),
        "samples_with_penetration":sum(1 for r in records if r["penetration_count"]),
        "records":records
    }
    target=Path(a.output).resolve()
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(json.dumps(output,indent=2),encoding="utf-8")
    print(json.dumps({k:v for k,v in output.items() if k!="records"},indent=2))
    print(f"Full report: {target}")
if __name__=="__main__": main()

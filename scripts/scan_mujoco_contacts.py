#!/usr/bin/env python3
"""Scan MuJoCo qpos samples for contacts involving payload geoms.

With no --poses CSV, checks the model's initial qpos once.
With --poses, expects qpos_0 ... qpos_(nq-1) columns and optional time.
This is a kinematic pose scan (mj_forward), not a dynamic gait simulation.
"""
from __future__ import annotations
import argparse
import csv
import json
from pathlib import Path
import mujoco

def object_name(model, obj, idx):
    value=mujoco.mj_id2name(model,obj,int(idx))
    return value if value else f"unnamed_{idx}"

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model",required=True,help="Derived MJCF containing the payload")
    parser.add_argument("--poses",help="Optional CSV with qpos_0 ... qpos_N columns")
    parser.add_argument("--payload-geom-prefix",default="payload_",help="Report contacts involving geom names with this prefix")
    parser.add_argument("--penetration-tolerance",type=float,default=1e-5,help="Penetration threshold in metres")
    parser.add_argument("--output",default="mujoco_pose_contacts.json")
    args=parser.parse_args()

    model_path=Path(args.model).resolve()
    model=mujoco.MjModel.from_xml_path(str(model_path))
    data=mujoco.MjData(model)
    qpos_columns=[f"qpos_{i}" for i in range(model.nq)]
    samples=[]
    pose_path=None

    if args.poses:
        pose_path=Path(args.poses).resolve()
        with pose_path.open("r",newline="",encoding="utf-8-sig") as stream:
            reader=csv.DictReader(stream)
            if not reader.fieldnames:
                raise SystemExit("Pose CSV has no header.")
            missing=[col for col in qpos_columns if col not in reader.fieldnames]
            if missing:
                raise SystemExit(f"Pose CSV missing columns: {missing}")
            for row_index,row in enumerate(reader):
                qpos=[float(row[col]) for col in qpos_columns]
                timestamp=float(row["time"]) if row.get("time") else None
                samples.append({"sample_index":row_index,"time":timestamp,"qpos":qpos})
    else:
        samples=[{"sample_index":0,"time":0.0,"qpos":model.qpos0.tolist()}]

    records=[]
    for sample in samples:
        data.qpos[:]=sample["qpos"]
        data.qvel[:]=0
        if model.nu:
            data.ctrl[:]=0
        mujoco.mj_forward(model,data)
        contacts=[]
        for index in range(data.ncon):
            contact=data.contact[index]
            geom1=int(contact.geom1); geom2=int(contact.geom2)
            name1=object_name(model,mujoco.mjtObj.mjOBJ_GEOM,geom1)
            name2=object_name(model,mujoco.mjtObj.mjOBJ_GEOM,geom2)
            if not (name1.startswith(args.payload_geom_prefix) or name2.startswith(args.payload_geom_prefix)):
                continue
            body1=int(model.geom_bodyid[geom1]); body2=int(model.geom_bodyid[geom2])
            distance=float(contact.dist)
            contacts.append({
                "geom1":name1,"body1":object_name(model,mujoco.mjtObj.mjOBJ_BODY,body1),
                "geom2":name2,"body2":object_name(model,mujoco.mjtObj.mjOBJ_BODY,body2),
                "distance_m":distance,
                "penetrating":distance < -args.penetration_tolerance
            })
        records.append({
            "sample_index":sample["sample_index"],"time":sample["time"],
            "payload_contact_count":len(contacts),
            "penetration_count":sum(1 for item in contacts if item["penetrating"]),
            "contacts":contacts
        })

    result={
        "model":str(model_path),
        "pose_csv":str(pose_path) if pose_path else None,
        "method":"kinematic pose scan using mj_forward; no time integration/controller was run",
        "payload_geom_prefix":args.payload_geom_prefix,
        "samples":len(records),
        "samples_with_payload_contacts":sum(1 for item in records if item["payload_contact_count"]),
        "samples_with_penetration":sum(1 for item in records if item["penetration_count"]),
        "records":records
    }
    output=Path(args.output).resolve()
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(json.dumps({key:value for key,value in result.items() if key!="records"},indent=2))
    print(f"Full report: {output}")
if __name__=="__main__":
    main()

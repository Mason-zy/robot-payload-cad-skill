# MCP server

This repository includes a local stdio MCP server built on the official Python MCP SDK v2.

Tools:
- `workspace_preflight`: discover robot/device files and installed modules.
- `cad_inspect_step`: inspect precise STEP B-Rep geometry.
- `cad_check_interference`: compare two STEP shapes for overlap and minimum distance.
- `cad_create_plate`: create a generic four-hole concept plate and export STEP/STL.
- `mujoco_inspect_mjcf`: inspect actual bodies, geoms, joints, actuators and state dimensions.
- `mujoco_attach_payload_mesh`: copy an MJCF model directory, attach a payload mesh to an inspected body, then compile-check the derived model.
- `mujoco_scan_poses`: check supplied qpos samples for payload contacts.
- `mujoco_run_controls`: integrate a supplied control sequence and record payload contacts.

Run locally:

```powershell
$Py = "$env:LOCALAPPDATA\robot-payload-cad\.venv\Scripts\python.exe"
& $Py .\mcp_server\server.py
```

The server uses stdio; it waits silently for an MCP host. Do not add print statements to stdout. Use logging to stderr.

The MCP server is local-only. It reads/writes paths on the machine where it runs. Review model paths and output directories before invoking tools.

# robot-payload-cad MCP server

This repository bundles a local stdio MCP server built with the official Python MCP SDK v2. It complements the external build123d-mcp CAD authoring server.

## Tools

| Tool | Purpose |
|---|---|
| workspace_preflight | Discover robot/device files and installed runtime modules |
| cad_inspect_step | Inspect STEP B-Rep validity, solids, volume and bounding box |
| cad_check_interference | Compare two positioned STEP shapes for positive-volume overlap and minimum distance |
| cad_create_plate | Create a generic four-hole concept plate and export STEP/STL (smoke test only) |
| mujoco_inspect_mjcf | Inspect actual bodies, geoms, joints, actuators and state dimensions |
| mujoco_attach_payload_mesh | Copy an MJCF model tree, attach a payload mesh to an inspected body, then compile-check the derived model |
| mujoco_scan_poses | Check supplied qpos samples for contacts involving payload geoms |
| mujoco_run_controls | Integrate a supplied MuJoCo control sequence and record payload contacts |

## Run locally

After running the repository installer, the MCP host starts the server using the provisioned Python:

Windows:
§§§powershell
$Py = ".\.robot-payload-cad\.venv\Scripts\python.exe"
& $Py "<skill-install-path>\mcp_server\server.py"
§§§

Linux/macOS:
§§§bash
./.robot-payload-cad/.venv/bin/python /path/to/robot-payload-cad/mcp_server/server.py
§§§

The server uses stdio and waits silently for an MCP host. Do not add print statements to stdout; use logging (stderr).

## Engineering limitations

- STEP checks use the saved coordinates. Apply the correct robot/module transforms before comparison.
- The attachment tool writes a derived model copy; it never edits the original MJCF.
- The payload mesh scale must be explicit. For a confirmed millimetre STL, use 0.001 on all axes.
- A single MuJoCo mesh collision geom is convex. Concave payloads need convex decomposition or conservative primitive proxies.
- If mass/inertia is omitted, the attached geom is collision-only and does not model payload mass effects.
- qpos scans are sampled kinematic checks. Supplied-control integration is only as realistic as the model/controller/control sequence.
- Review output paths before writing. The server accesses local files on the machine where the agent host runs.

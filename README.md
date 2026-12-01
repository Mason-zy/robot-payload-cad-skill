# robot-payload-cad-skill

Agent-neutral Skill for designing and validating modular payload mounts for Unitree quadrupeds and similar mobile robots.

**Default stack:** build123d / OpenCascade + MuJoCo + mesh processing + two MCP servers. SolidWorks is optional. The Skill follows the open Agent Skills directory format and is not tied to one AI agent vendor.

## What it provides

- Guided engineering intake: inspect files and official sources before asking the user for missing dimensions.
- Headless parametric CAD with build123d/OpenCascade.
- Incremental CAD authoring, rendering, measurement and STEP/STL export through `build123d-mcp`.
- Deterministic STEP validity, interference and clearance checks.
- Payload attachment to a derived MJCF without modifying the original robot model.
- MuJoCo pose scans and supplied-control simulation with contact reporting.
- CoACD convex decomposition when the platform has a compatible package.
- STEP review, interactive CAD preview and slicer/layer preview.
- Provenance and explicit PASS / FAIL / BLOCKED / NOT RUN / APPROXIMATE statuses.

## Install the Skill and the complete local toolchain

The installer provisions the Skill, Python runtime, CAD/physics/mesh/report dependencies, the bundled robot-payload-cad MCP server, the external build123d CAD MCP server, and desktop viewers/slicer where the platform supports installation.

### Windows

```powershell
git clone https://github.com/Mason-zy/robot-payload-cad-skill.git
cd robot-payload-cad-skill
.\\scripts\\install.ps1
```

Use another Skill discovery directory if the current agent host requires it:

```powershell
.\\scripts\\install.ps1 -Destination "$HOME/.my-agent/skills/robot-payload-cad"
```

### Linux/macOS

```bash
git clone https://github.com/Mason-zy/robot-payload-cad-skill.git
cd robot-payload-cad-skill
bash ./scripts/install.sh
```

### What the installer does

1. Copies the Skill into the selected Agent Skills directory. The default is ~/.agents/skills/robot-payload-cad; the host may use another path.
2. Creates a project-local environment at .robot-payload-cad/.venv.
3. Installs Python CAD, geometry, mesh, physics, plotting, PDF and MCP dependencies from requirements.txt.
4. Attempts to install OCP-VSCode preview and CoACD convex decomposition.
5. Attempts to install FreeCAD (STEP review) and OrcaSlicer (print/layer preview).
6. Checks the bundled MCP server.
7. Uses uv tool run to install/cache build123d-mcp.
8. Registers both MCP servers with detected agent hosts. If the host is not detected, it writes a generic mcp-config.json fragment in .robot-payload-cad.

The Python environment is isolated in the project workspace. Desktop apps are installed only when the OS package manager supports them. Use -SkipDesktopApps / --skip-desktop-apps or -SkipOptional / --skip-optional to skip optional GUI or preview components.

## MCP architecture

Two servers are installed because they have different responsibilities:

| MCP server | Purpose |
|---|---|
| robot-payload-cad | Workspace/model discovery, STEP inspection, interference checks, MJCF payload attachment, qpos contact scans, control-sequence simulation |
| build123d-mcp | Incremental parametric CAD authoring, preview, measurement, feature inspection, STEP/STL export |

The bundled local server exposes:
- workspace_preflight
- cad_inspect_step
- cad_check_interference
- cad_create_plate (generic smoke-test geometry only)
- mujoco_inspect_mjcf
- mujoco_attach_payload_mesh
- mujoco_scan_poses
- mujoco_run_controls

MCP registration is host-specific. The installer attempts common CLI/JSON integrations and writes a generic config fragment. For an unsupported host, add both entries from .robot-payload-cad/mcp-config.json to its documented MCP configuration, then restart/reload the agent and verify that both servers connect.

The Skill and MCP server are separate: the Skill gives the agent the engineering process; MCP supplies deterministic CAD and simulation tools.

## First run

In the folder containing the official robot CAD/MJCF and device information, ask your agent:

```text
Use the robot-payload-cad Skill. Inspect my existing Unitree robot and payload files first. Find official model/datasheet assets if needed, tell me what critical dimensions are still missing, then guide me through a concept mount, static fit checks, MuJoCo collision validation, and export.
```

The Skill should inspect first and ask only for decision-critical facts it cannot discover. It should not invent hole patterns, thread sizes, mass, tolerances or motion trajectories.

## Demo smoke test

The generic four-hole plate only tests the CAD environment. Its dimensions are placeholders and are **not** a Unitree mounting interface.

```powershell
.robot-payload-cad\\.venv\\Scripts\\python.exe <skill-dir>\\scripts\\create_demo_mount.py --output .\\artifacts\\demo-mount
```

Open STEP in FreeCAD; open STL in OrcaSlicer or another mesh viewer.

## Output formats and viewers

- STEP: exact B-Rep geometry; inspect with FreeCAD or another STEP-capable CAD application.
- STL: mesh for slicing and collision proxies.
- 3MF: preferred manufacturing handoff after the correct printer/material profile is selected in OrcaSlicer.
- GLB/GLTF: browser-based 3D preview.
- MJCF/XML: MuJoCo robot scene and derived payload model.
- JSON/Markdown: reproducible validation reports.

## Validation boundaries

- STEP is the preferred precise geometry exchange format. STL/GLB are meshes and are not authoritative for precision hole fits.
- Static CAD interference checks are not gait simulation.
- A MuJoCo initial-pose check is not a dynamic motion test.
- A sampled qpos pose scan is kinematic collision sampling, not controller-in-the-loop dynamics.
- MuJoCo mesh collision uses convex geometry; concave payloads need CoACD decomposition or conservative primitive proxies.
- A valid CAD model does not prove strength, fatigue, vibration resistance, printability or physical fit.
- Physical trial-fit and engineering review remain required before manufacturing/use.

See SKILL.md, references/agent-installation.md, and references/mcp-integrations.md.

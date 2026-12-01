# robot-payload-cad-skill

Agent-neutral Skill following the [Agent Skills specification](https://agentskills.io/specification) for designing and validating modular payload mounts for Unitree quadrupeds and similar mobile robots.

**Default stack:** build123d / OpenCascade + MuJoCo + mesh processing + two external MCP servers. SolidWorks is optional. The Skill follows the open Agent Skills directory format and is not tied to one AI agent vendor.

## What it provides

- Guided engineering intake: inspect files and official sources before asking the user for missing dimensions.
- Headless parametric CAD with build123d/OpenCascade.
- Incremental CAD authoring, rendering, measurement and STEP/STL export through build123d-mcp.
- Robot payload attachment to a derived MJCF model.
- Static geometry, fit, interference and clearance validation.
- MuJoCo pose scans, physics simulation, trajectory and contact analysis.
- CoACD convex decomposition when the platform has a compatible package.
- STEP review, interactive CAD preview and slicer/layer preview.
- Provenance and explicit PASS / FAIL / BLOCKED / NOT RUN / APPROXIMATE statuses.

## Install the Skill and the complete local toolchain

The installer provisions the Skill, Python runtime, CAD/physics/mesh/report dependencies, attempts to cache both MCP servers in isolated uv environments, and attempts to install desktop viewers/slicer where the platform supports installation.

### Windows

```powershell
git clone https://github.com/Mason-zy/robot-payload-cad-skill.git
cd robot-payload-cad-skill
.\scripts\install.ps1 -Workspace "D:\robot-payload-project"
```

Use another Skill discovery directory if the current agent host requires it:

```powershell
.\scripts\install.ps1 -Destination "$HOME/.my-agent/skills/robot-payload-cad"
```

### Linux/macOS

```bash
git clone https://github.com/Mason-zy/robot-payload-cad-skill.git
cd robot-payload-cad-skill
bash ./scripts/install.sh --workspace /path/to/robot-payload-project
```

### What the installer does

1. Copies the Skill into the selected Agent Skills directory. The default is ~/.agents/skills/robot-payload-cad; the host may use another path.
2. Creates a project-local environment at .robot-payload-cad/.venv under the selected workspace. Pass -Workspace / --workspace to point at your robot CAD project; omit it only when running the installer from that project root.
3. Installs Python CAD, geometry, mesh, physics, plotting and PDF dependencies from requirements.txt.
4. Attempts to install OCP-VSCode preview and CoACD convex decomposition.
5. Attempts to install FreeCAD (STEP review) and OrcaSlicer (print/layer preview).
6. Uses uv to cache build123d-mcp when the upstream package can be resolved.
7. Uses uv to cache mujoco-mcp-server with mcp<2 in its own isolated tool environment when the upstream repository and dependencies are available.
8. Writes a generic MCP configuration fragment to .robot-payload-cad/mcp-config.json.

The Python environment is isolated in the project workspace. Desktop apps are installed only when the OS package manager supports them. Use -SkipDesktopApps / --skip-desktop-apps or -SkipOptional / --skip-optional to skip optional GUI or preview components.

## MCP architecture

Two external MCP servers are installed because they have different responsibilities:

| MCP server | Purpose |
|---|---|
| build123d-mcp | Incremental parametric CAD authoring, preview, measurement, feature inspection, repair, STEP/STL export |
| mujoco-mcp-server | Load MJCF, simulate, inspect contacts, evaluate trajectories and batch tests |

The servers use separate uv tool environments:
- build123d-mcp requires MCP SDK v2.
- The current mujoco-mcp-server uses the older FastMCP API, so its isolated environment is constrained to mcp<2.
- Do not combine these dependencies into the same Python environment.

The installer writes a generic config fragment. On first use, the Skill should inspect the current agent host's MCP documentation, back up any existing config, register both entries using the host's supported mechanism, reload the agent and verify both servers. It should not ask the user to edit config manually unless the host cannot be identified or safely configured.

## Payload attachment and validation scripts

The repository includes local Python scripts for deterministic robot-specific preparation:

- scripts/preflight.py — find local CAD/MJCF/datasheet files and check dependencies.
- scripts/validate_step_assembly.py — exact STEP-vs-STEP static interference and clearance fallback.
- scripts/inspect_mjcf.py — inspect actual body, joint and actuator names.
- scripts/check_step_interference.py — compare two positioned STEP files for B-Rep validity, positive-volume overlap and minimum clearance.
- scripts/attach_payload.py — copy a robot model tree and attach a payload collision mesh to a derived MJCF.
- scripts/scan_mujoco_contacts.py — sample supplied qpos states and report payload-related contacts.
- scripts/create_demo_mount.py — generate a generic four-hole plate for environment smoke testing.

These scripts do not replace the MCP servers:
- build123d-mcp authors and measures the CAD.
- The scripts prepare the robot-specific derived model and reproducible pose scans.
- mujoco-mcp-server runs physics/trajectory tests and contact analysis.


Example static fit check (confirm that both STEP files use millimetres and are already placed in the same assembly coordinate frame):

```powershell
.\.robot-payload-cad\.venv\Scripts\python.exe .\scripts\check_step_interference.py `
  --part-a .\assets\robot\robot_back.step `
  --part-b .\artifacts\lidar_mount.step `
  --minimum-clearance 0.5 --unit-label mm `
  --report .\artifacts\reports\static-fit.json
```

The 0.5 mm value is only an example. Select the required clearance from the actual interface, printer/process and engineering requirements.

## First run

In the folder containing the official robot CAD/MJCF and device information, ask your agent:

```text
Use the robot-payload-cad Skill. Inspect my existing Unitree robot and payload files first. Find official model/datasheet assets if needed, tell me what critical dimensions are still missing, then guide me through a concept mount, static fit checks, MuJoCo collision validation, and export.
```

The Skill should inspect first and ask only for decision-critical facts it cannot discover. It should not invent hole patterns, thread sizes, mass, tolerances or motion trajectories.

## Demo smoke test

The generic four-hole plate only tests the CAD environment. Its dimensions are placeholders and are **not** a Unitree mounting interface.

```powershell
$SkillPath = "$HOME\\.agents\\skills\\robot-payload-cad"
& ".\\.robot-payload-cad\\.venv\\Scripts\\python.exe" "$SkillPath\\scripts\\create_demo_mount.py" --output ".\\artifacts\\demo-mount"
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

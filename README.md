# robot-payload-cad-skill

Agent-neutral Skill for headless parametric CAD and simulation of payload modules for Unitree quadrupeds and similar mobile robots.

**Core engineering stack:** build123d / OpenCascade + MuJoCo + mesh processing + convex decomposition. SolidWorks is optional. The Skill follows the open Agent Skills directory format and is not tied to one AI agent vendor.

## Capabilities

- Inspect local robot/device CAD, MJCF/URDF, datasheets and drawings before asking the user.
- Guide missing engineering inputs without inventing dimensions, hole patterns, threads, mass, tolerances or material properties.
- Install the local CAD, geometry, mesh, physics and reporting dependencies into a project-local Python environment.
- Create parametric CAD and export STEP/STL; run exact STEP static interference/clearance checks; prepare collision proxies for MuJoCo.
- Attach a payload to a derived MJCF, scan supplied joint poses for contacts, and distinguish kinematic scans from dynamic simulation. 
- Explain how to view STEP, STL/GLB, and MuJoCo outputs.
- Keep a provenance ledger and clearly label PASS / FAIL / BLOCKED / NOT RUN / APPROXIMATE.

## Install the Skill and runtime

The Skill is agent-neutral. Install the folder into the skills directory configured by the AI agent you use. The common default below is only an example; some hosts use a different path.

Windows:

```powershell
git clone https://github.com/Mason-zy/robot-payload-cad-skill.git
cd robot-payload-cad-skill
.\scripts\install.ps1
```

Choose another skills directory when required:

```powershell
.\scripts\install.ps1 -Destination "$HOME/.my-agent/skills/robot-payload-cad-skill"
```

Linux/macOS:

```bash
git clone https://github.com/Mason-zy/robot-payload-cad-skill.git
cd robot-payload-cad-skill
bash ./scripts/install.sh
```

The installer copies the Skill to the selected directory and installs the local engineering runtime in the current project workspace. If your agent host has a different skills-directory convention, pass that directory explicitly. Refresh/restart the agent's Skill discovery after installation.

If you already copied the Skill manually, install the runtime separately:

Windows: `powershell -ExecutionPolicy Bypass -File <skill-dir>\\scripts\\setup.ps1 -Workspace .`

Linux/macOS: `bash <skill-dir>/scripts/setup.sh --workspace .`

The runtime is isolated at `.robot-payload-cad/.venv` and installs:

- build123d + OpenCascade: parametric solid CAD and STEP exchange.
- MuJoCo: robot physics, forward kinematics and contact computation.
- NumPy + SciPy: numerical calculations and trajectory processing.
- trimesh: mesh inspection and conversion.
- PyYAML: design parameter files.
- Matplotlib: validation plots and report figures.
- uv: launching external Python MCP tools where needed.
- ocp-vscode: optional interactive CAD preview integration.
- CoACD: optional convex decomposition for concave collision meshes (installation is attempted; platform wheel availability may vary).

FreeCAD is an optional desktop review application and is not required for headless modelling or simulation. SolidWorks is not installed or required.

## MCP integrations (external projects; not bundled)

MCP server source code is deliberately not copied into this repository. Use the addresses in [references/mcp-integrations.md](references/mcp-integrations.md) and install only the server(s) needed by the current agent host:

- CAD authoring / measurement: https://github.com/pzfreo/build123d-mcp
- Unitree-specific MuJoCo integration: https://github.com/ros-claw/unitree-mujoco-mcp
- General MuJoCo simulation alternative: https://github.com/Rongxuan-Zhou/mujoco-mcp-server
- Official Unitree MuJoCo models (not an MCP server): https://github.com/unitreerobotics/unitree_mujoco

The Skill checks for existing MCP tools first. If one is missing, it should install/configure the external server using its own current instructions when host configuration is safely discoverable. Otherwise it gives the exact address and minimal setup steps. Local Python scripts remain the fallback.

## First run

In the robot project folder, ask your agent:

```text
Use the robot-payload-cad Skill. Inspect my existing Unitree robot and payload files first. Find official model/datasheet assets if needed, tell me what critical dimensions are still missing, then guide me through a concept mount, static fit checks, MuJoCo collision validation, and export.
```

The Skill inspects first and asks only for decision-critical facts that cannot be found in local files or official sources.

## Demo smoke test

The generic four-hole plate only tests the CAD environment. Its dimensions are placeholders and are **not** a Unitree mounting interface.

```powershell
.robot-payload-cad\.venv\Scripts\python.exe <skill-dir>\scripts\create_demo_mount.py --output .\artifacts\demo-mount
```

Open STEP in FreeCAD or another STEP-capable CAD viewer; open STL in a slicer or mesh viewer.

## Validation boundaries

- STEP is the preferred precise geometry exchange format. STL/GLB are meshes and are not authoritative for precision hole fits.
- Static CAD interference checks are not gait simulation.
- A MuJoCo initial-pose check is not a dynamic motion test.
- A sampled qpos pose scan is kinematic collision sampling, not controller-in-the-loop dynamics.
- MuJoCo mesh collision uses convex geometry; concave payloads need convex decomposition or conservative primitive proxies.
- A valid CAD model does not prove strength, fatigue, vibration resistance, printability or physical fit.
- Physical trial-fit and engineering review remain required before manufacturing/use.

See [SKILL.md](SKILL.md) for the full workflow and [references/](references/) for detailed guidance.

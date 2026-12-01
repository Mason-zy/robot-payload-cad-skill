# robot-payload-cad-skill

Agent-neutral Skill for designing and validating modular payload mounts for Unitree quadrupeds and similar mobile robots.

**Core stack:** build123d / OpenCascade + MuJoCo + mesh processing + local validation scripts. SolidWorks is optional. The Skill follows the open Agent Skills directory format and is not tied to one AI agent vendor.

## What it provides

- Guided engineering intake: inspect local files and official sources before asking for missing dimensions.
- Headless parametric CAD with build123d/OpenCascade.
- Incremental CAD authoring, rendering, measurement and STEP/STL export through the external `build123d-mcp`.
- Deterministic STEP validity, interference and clearance checks.
- Payload attachment to a derived MJCF without modifying the original robot model.
- MuJoCo initial-pose and sampled-joint-pose contact scans.
- CoACD convex decomposition when the platform has a compatible package.
- STEP review, interactive CAD preview and slicer/layer preview.
- Provenance and explicit PASS / FAIL / BLOCKED / NOT RUN / APPROXIMATE statuses.

## Install the Skill and complete local runtime

The Skill is agent-neutral. Install it into the skills directory configured by your agent. The default path is a convention, not universal; use `-Destination` if the host expects another directory.

### Windows

```powershell
git clone https://github.com/Mason-zy/robot-payload-cad-skill.git
cd robot-payload-cad-skill
.\scripts\install.ps1
```

Custom Skill directory:

```powershell
.\scripts\install.ps1 -Destination "$HOME/.my-agent/skills/robot-payload-cad-skill"
```

### Linux/macOS

```bash
git clone https://github.com/Mason-zy/robot-payload-cad-skill.git
cd robot-payload-cad-skill
bash ./scripts/install.sh
```

Custom Skill directory:

```bash
bash ./scripts/install.sh --destination /path/to/agent/skills/robot-payload-cad-skill
```

The installer copies the Skill into the selected directory and provisions the engineering runtime in the current project workspace at `.robot-payload-cad/.venv`. Refresh/restart the agent's Skill discovery after installation.

To skip desktop applications or optional preview packages:

- Windows: `.\scripts\install.ps1 -SkipDesktopApps -SkipOptional`
- Linux/macOS: `bash ./scripts/install.sh --skip-desktop-apps --skip-optional`

## What gets installed

Core local runtime:

- Python 3.12 (3.11 fallback)
- build123d + OpenCascade
- MuJoCo Python runtime
- NumPy + SciPy
- trimesh
- PyYAML
- Matplotlib
- pypdf for datasheet/drawing text extraction
- uv for launching external Python MCP packages

Optional/desktop components attempted where supported:

- OCP-VSCode preview integration
- CoACD convex decomposition
- FreeCAD for STEP inspection
- OrcaSlicer for print orientation, supports and layer preview

The setup also runs a package preflight for the external `build123d-mcp` using uv. Desktop apps and optional wheels may be unavailable on some operating systems; the headless CAD and MuJoCo runtime remains usable.

## MCP integrations: external addresses only

MCP server source code is deliberately not bundled in this repository. The Skill uses external project addresses and installs/registers a server only when the current agent host supports MCP and the task needs it.

- **CAD authoring / measurement:** https://github.com/pzfreo/build123d-mcp
- **Unitree-specific MuJoCo simulation:** https://github.com/ros-claw/unitree-mujoco-mcp
- **General MuJoCo alternative:** https://github.com/Rongxuan-Zhou/mujoco-mcp-server
- **Official Unitree MuJoCo models (not an MCP server):** https://github.com/unitreerobotics/unitree_mujoco

See [references/mcp-integrations.md](references/mcp-integrations.md) for selection and installation policy. No third-party MCP server source is copied into this Skill repository.

## Local validation scripts

- `scripts/preflight.py`: discover robot/device files and runtime dependencies.
- `scripts/validate_step_assembly.py`: exact STEP-vs-STEP static interference and clearance check.
- `scripts/inspect_mjcf.py`: inspect the actual MuJoCo model bodies, joints and state dimensions.
- `scripts/attach_payload.py`: copy a robot model asset tree and attach a fixed payload mesh to a derived MJCF.
- `scripts/scan_mujoco_contacts.py`: initial-pose or sampled-qpos contact scan.

The local scripts are deterministic fallbacks when an MCP host is unavailable. Controller-in-the-loop simulation requires a compatible external controller/MCP or a validated control-sequence runner.

## First run

In the folder containing the official robot CAD/MJCF and device information, ask your agent:

```text
Use the robot-payload-cad-skill. Inspect my existing Unitree robot and payload files first. Find official model/datasheet assets if needed, tell me what critical dimensions are still missing, then guide me through a concept mount, static fit checks, MuJoCo collision validation, and export.
```

The Skill inspects first and asks only for decision-critical facts it cannot discover. It must not invent hole patterns, thread sizes, mass, tolerances or motion trajectories.

## Demo smoke test

The generic four-hole plate only tests the CAD environment. Its dimensions are placeholders and are **not** a Unitree mounting interface.

```powershell
.robot-payload-cad\.venv\Scripts\python.exe <skill-dir>\scripts\create_demo_mount.py --output .\artifacts\demo-mount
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

See [SKILL.md](SKILL.md), [references/agent-installation.md](references/agent-installation.md), and [references/mcp-integrations.md](references/mcp-integrations.md).

# robot-payload-cad-skill

A guided Codex Skill for headless, parametric design and validation of payload mounts for Unitree quadrupeds and similar robots.

**Default stack:** build123d / OpenCascade for CAD, MuJoCo for robot simulation, optional FreeCAD or browser viewers for inspection. SolidWorks is not required.

## What it does

- Inspects a project for robot CAD, MJCF/URDF, device CAD, datasheets and drawings before asking questions.
- Installs missing open-source Python dependencies into a project-local virtual environment (with user approval where the environment requires it).
- Guides the user through missing engineering inputs without inventing dimensions or tolerances.
- Creates parametric CAD source and STEP/STL deliverables.
- Defines static geometry checks and a disciplined MuJoCo attachment/pose-scan workflow.
- Explains how to open each output and distinguishes verified results from assumptions.

## Install

Clone the repository, then copy the skill folder into Codex's skill directory:

```powershell
git clone https://github.com/Mason-zy/robot-payload-cad-skill.git
New-Item -ItemType Directory -Force "$HOME/.agents/skills"
Copy-Item -Recurse .\robot-payload-cad-skill "$HOME/.agents/skills/robot-payload-cad"
```

Alternatively, from the cloned repository:

```powershell
New-Item -ItemType Directory -Force "$HOME/.agents/skills/robot-payload-cad"
Copy-Item -Recurse .\* "$HOME/.agents/skills/robot-payload-cad"
```

Restart or refresh Codex's skill list. The skill is invoked as `$robot-payload-cad`.

## First run

In a project folder containing the official robot model (or after asking the skill to find it), tell Codex:

```text
$robot-payload-cad
Help me design a removable lidar mount for my Unitree robot. Inspect the files I already have, identify missing specifications, and guide me through a concept model and validation.
```

The skill inspects first. It should ask only for critical facts it cannot discover (robot variant, device mounting interface, payload mass, datum/transform, manufacturing constraints, or a real motion trajectory/controller).

## Environment setup

Windows:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\setup.ps1 -Workspace .
.\.robot-payload-cad\.venv\Scripts\python.exe .\scripts\preflight.py --root . --json
```

Linux/macOS:

```bash
bash ./scripts/setup.sh --workspace .
. ./.robot-payload-cad/.venv/bin/activate
python ./scripts/preflight.py --root . --json
```

Setup installs open-source Python packages in the project workspace only. It does not install SolidWorks, alter system Python, or download robot assets automatically.

## Demo smoke test

The generic four-hole plate is only an environment test. Its dimensions are placeholders and are **not** a Unitree-compatible mounting design.

```powershell
.robot-payload-cad\.venv\Scripts\python.exe .\scripts\create_demo_mount.py --output .\artifacts\demo-mount
```

Outputs include STEP and STL (subject to installed build123d exporter support). Open STEP in FreeCAD; open STL in a mesh viewer or browser-based viewer.

## Engineering limitations

- STEP is the preferred precise CAD exchange format; STL/GLB are meshes and are not authoritative for precision hole fits.
- A CAD static interference check is not a gait simulation.
- A MuJoCo initial-pose check is not a dynamic motion test.
- A sampled joint-pose scan is kinematic collision sampling, not controller-in-the-loop dynamics.
- MuJoCo collision geometry may need convex decomposition for concave payloads.
- A valid CAD model is not proof of structural strength, vibration endurance, printability, or physical fit.
- Physical trial-fit and engineering review remain required before manufacturing/use.

See [SKILL.md](SKILL.md) for the complete agent workflow and references/.

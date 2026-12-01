# Agent-neutral installation

This repository follows the open Agent Skills directory format. The Skill is not tied to a model vendor, agent product, CLI or editor. The host chooses its own Skill discovery directory and MCP configuration format.

## Install

Windows:

```powershell
git clone https://github.com/Mason-zy/robot-payload-cad-skill.git
cd robot-payload-cad-skill
.\scripts\install.ps1
```

Linux/macOS:

```bash
git clone https://github.com/Mason-zy/robot-payload-cad-skill.git
cd robot-payload-cad-skill
bash ./scripts/install.sh
```

If the host uses a non-default Skill directory, pass it explicitly:

```powershell
.\scripts\install.ps1 -Destination "C:\path\to\agent\skills\robot-payload-cad"
```

```bash
bash ./scripts/install.sh --destination /path/to/agent/skills/robot-payload-cad
```

The default is `~/.agents/skills/robot-payload-cad`, a convention rather than a universal requirement. Use the directory documented by the selected agent host.

## Runtime installed

The installer provisions a project-local environment at `.robot-payload-cad/.venv` with:

- build123d + OpenCascade for parametric B-Rep CAD
- MuJoCo for robot kinematics, physics and contacts
- NumPy + SciPy for numerical work
- trimesh for mesh inspection/conversion
- PyYAML for parameter files
- Matplotlib for plots/reports
- pypdf for datasheet/drawing text extraction
- uv for isolated external MCP environments

It also attempts to install OCP-VSCode preview, CoACD convex decomposition, FreeCAD for STEP inspection, and OrcaSlicer for print/layer preview.

The installer caches two external MCP servers in separate uv environments:
- build123d-mcp for CAD authoring and measurement
- mujoco-mcp-server for simulation, trajectory and contact analysis (isolated with mcp<2)

It writes a generic MCP fragment to `.robot-payload-cad/mcp-config.json`. This is not a host-specific config file. When the Skill runs, the agent should inspect the current host's documented MCP mechanism, back up the existing config, merge the two entries without overwriting unrelated servers, reload and verify both tools. Ask the user only if the host cannot be identified or safely configured.

## MCP setup

MCP server source code is not bundled in this repository. See `references/mcp-integrations.md` for external repository addresses and installation details. The optional Unitree-specific MCP should be installed only when its robot-specific controller features are required.

If the host does not support MCP, use the local Python scripts for STEP validation, MJCF inspection, payload attachment and sampled-pose contact checks. Controller-driven simulation requires a compatible external controller/MCP or a validated control sequence.

## Security and engineering boundary

- The local runtime uses local files; do not upload private robot/device CAD to public services.
- Never modify the original robot MJCF; always write a derived copy.
- A connected MCP server does not mean a model is dimensionally correct or a simulation has passed.
- Static geometry checks, sampled pose scans, and controller-driven dynamics are separate evidence levels.

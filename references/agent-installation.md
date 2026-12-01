# Agent-neutral installation

This repository follows the open Agent Skills directory format. The Skill is not tied to a model vendor, agent product, CLI or editor. The host chooses its own Skill discovery directory and MCP configuration format.

## Install

Windows:

    git clone https://github.com/Mason-zy/robot-payload-cad-skill.git
    cd robot-payload-cad-skill
    .\scripts\install.ps1

Linux/macOS:

    git clone https://github.com/Mason-zy/robot-payload-cad-skill.git
    cd robot-payload-cad-skill
    bash ./scripts/install.sh

If the host uses a non-default Skill directory, pass it explicitly:

Windows: .\scripts\install.ps1 -Destination "C:\path\to\agent\skills\robot-payload-cad"

Linux/macOS: bash ./scripts/install.sh --destination /path/to/agent/skills/robot-payload-cad

The default is ~/.agents/skills/robot-payload-cad, a convention rather than a universal requirement. Use the directory documented by the selected agent host.

## Runtime installed

The installer provisions a project-local environment at .robot-payload-cad/.venv with:

- build123d + OpenCascade for parametric B-Rep CAD
- MuJoCo for robot kinematics, physics and contacts
- NumPy + SciPy for numerical work
- trimesh for mesh inspection/conversion
- PyYAML for parameter files
- Matplotlib for plots/reports
- pypdf for datasheet/drawing text extraction
- uv for isolated external MCP tool environments

It also attempts to install:
- build123d-mcp for incremental CAD authoring and preview
- mujoco-mcp-server for robot simulation, trajectory and contact analysis (isolated with mcp<2 because it currently uses the older FastMCP API)
- OCP-VSCode preview integration
- CoACD convex decomposition (wheel availability varies)
- FreeCAD for STEP inspection
- OrcaSlicer for print/layer preview

If a desktop app or optional wheel cannot be installed on the current OS, the installer reports the gap. The headless CAD and MuJoCo runtime remains available.

## MCP setup

The setup script writes .robot-payload-cad/mcp-config.json with two stdio server entries:
- build123d-mcp: CAD authoring, preview, measurement and export.
- mujoco-mcp: MJCF simulation, contacts and trajectory analysis.

The installer does not assume one universal host configuration path. The agent should inspect the current host's documented MCP registration method, merge both entries without overwriting unrelated servers, reload the host, and verify the tools are connected.

The MuJoCo MCP uses a separate uv environment constrained to mcp<2. Do not install its FastMCP dependency into the same environment as the CAD MCP's MCP SDK v2.

If the host does not support MCP, use build123d Python and the local scripts for MJCF inspection, payload attachment and sampled-pose contact checks. Controller-driven simulation requires a compatible simulator/MCP or an explicit control sequence.

## Security and engineering boundary

- The local runtime uses local files; do not upload private robot/device CAD to public services.
- Never modify the original robot MJCF; always write a derived copy.
- A connected MCP server does not mean a model is dimensionally correct or a simulation has passed.
- Static geometry checks, sampled pose scans, and controller-driven dynamics are separate evidence levels.

# Agent-neutral installation

This repository follows the open Agent Skills directory format. The Skill is not tied to a model vendor, agent product, CLI or editor. The host chooses its own Skill discovery directory and MCP configuration format.

## Install

Windows:

\`\`\`powershell
git clone https://github.com/Mason-zy/robot-payload-cad-skill.git
cd robot-payload-cad-skill
.\scripts\install.ps1
\`\`\`

Linux/macOS:

\`\`\`bash
git clone https://github.com/Mason-zy/robot-payload-cad-skill.git
cd robot-payload-cad-skill
bash ./scripts/install.sh
\`\`\`

If the host uses a non-default Skill directory, pass it explicitly:

- Windows: \`.\scripts\install.ps1 -Destination "C:\\path\\to\\agent\\skills\\robot-payload-cad-skill"\`
- Linux/macOS: \`bash ./scripts/install.sh --destination /path/to/agent/skills/robot-payload-cad-skill\`

The default is \`~/.agents/skills/robot-payload-cad-skill\`, a convention rather than a universal requirement. Use the directory documented by the selected agent host.

## Runtime installed

The installer provisions a project-local environment at \`.robot-payload-cad/.venv\` with:

- build123d + OpenCascade for parametric B-Rep CAD
- MuJoCo for robot kinematics, physics and contacts
- NumPy + SciPy for numerical work
- trimesh for mesh inspection/conversion
- PyYAML for parameter files
- Matplotlib for plots/reports
- pypdf for datasheet/drawing text extraction
- uv for launching external Python MCP packages

It also attempts to install:
- build123d-mcp through its upstream uv package runner
- OCP-VSCode preview integration
- CoACD convex decomposition (wheel availability varies)
- FreeCAD for STEP inspection
- OrcaSlicer for print/layer preview

If a desktop app or optional wheel cannot be installed on the current OS, the installer reports the gap. The headless CAD and MuJoCo runtime remains available.

## MCP setup

MCP server source code is not bundled in this repository. The Skill lists external project addresses in \`references/mcp-integrations.md\`.

- The CAD authoring MCP can be cached by the runtime installer using \`uv tool run\`.
- The Unitree-specific MuJoCo MCP should be installed only when its current model/controller support is required.
- The agent should inspect the current host's MCP documentation and register external servers using that host's supported mechanism.
- Do not assume a vendor-specific JSON key, CLI command or config path. Never silently overwrite existing MCP configuration.
- Verify that the server appears in the agent's tool list and run a harmless inspection call before relying on it.

If the host does not support MCP, use the local Python scripts for STEP validation, MJCF inspection, payload attachment and sampled-pose contact checks. Controller-driven simulation requires a compatible external controller/MCP or an explicit control sequence.

## Security and engineering boundary

- The local runtime uses local files; do not upload private robot/device CAD to public services.
- Never modify the original robot MJCF; always write a derived copy.
- A connected MCP server does not mean a model is dimensionally correct or a simulation has passed.
- Static geometry checks, sampled pose scans, and controller-driven dynamics are separate evidence levels.

# Agent-neutral installation

This repository follows the open Agent Skills directory format. The Skill content is not tied to a specific model vendor, agent product, CLI or editor. The agent host chooses its own Skill discovery directory and MCP configuration format.

## Install

Windows:

§§§powershell
git clone https://github.com/Mason-zy/robot-payload-cad-skill.git
cd robot-payload-cad-skill
.\scripts\install.ps1
§§§

Linux/macOS:

§§§bash
git clone https://github.com/Mason-zy/robot-payload-cad-skill.git
cd robot-payload-cad-skill
bash ./scripts/install.sh
§§§

If the host uses a non-default Skill directory:

Windows: §.\scripts\install.ps1 -Destination "C:\path\to\agent\skills\robot-payload-cad"§

Linux/macOS: §bash ./scripts/install.sh --destination /path/to/agent/skills/robot-payload-cad§

The default directory is §~/.agents/skills/robot-payload-cad§, but this is a convention, not a universal requirement. Use the directory documented by the selected agent host.

## What is installed

The installer copies the Skill and provisions a project-local environment at §.robot-payload-cad/.venv§.

Core Python dependencies:
- build123d and OpenCascade
- MuJoCo
- NumPy and SciPy
- trimesh
- PyYAML
- Matplotlib
- pypdf
- uv
- official MCP Python SDK

Additional components attempted:
- build123d-mcp through §uv tool run§
- bundled robot-payload-cad MCP server
- OCP-VSCode preview integration
- CoACD convex decomposition (platform wheel availability varies)
- FreeCAD for STEP inspection
- OrcaSlicer for print/layer preview

If a desktop app or optional wheel cannot be installed on the current OS, the installer reports the gap and keeps the headless CAD/physics runtime available.

## MCP registration

The installer attempts to register two local stdio servers:
- §build123d-mcp§ for incremental CAD authoring, preview, measurement and export.
- §robot-payload-cad§ for STEP checks, MJCF payload attachment and MuJoCo contact validation.

It detects selected common host CLIs/configs. Other hosts may use a different config path or wrapper. The generic JSON fragment is written to §.robot-payload-cad/mcp-config.json§:

§§§json
{
  "mcpServers": {
    "robot-payload-cad": {
      "command": "/absolute/path/to/python",
      "args": ["/absolute/path/to/mcp_server/server.py"],
      "env": {"PYTHONUNBUFFERED": "1"}
    },
    "build123d-mcp": {
      "command": "/absolute/path/to/uv",
      "args": ["tool", "run", "--python", "3.12", "build123d-mcp@latest"]
    }
  }
}
§§§

Add both entries to the current host's documented MCP config if auto-registration is not supported. For hosts with a CLI-based MCP manager, use its documented stdio registration command. Do not assume all hosts use the same JSON key or config location.

After registration:
1. Restart/reload the agent.
2. Confirm both MCP servers show as connected.
3. Call a harmless inspection tool from each.
4. If a server is disconnected, inspect its launch command and runtime paths before changing configuration.

## Security and engineering boundary

- MCP servers run locally over stdio and access local file paths.
- Review the target/output paths before running model conversion or attachment tools.
- Never modify the original robot MJCF; always write a derived copy.
- Do not upload private CAD/datasheet assets to public services.
- A connected MCP server does not mean a model is dimensionally correct or a simulation has passed.
- Static geometry checks, sampled pose scans, and controller-driven dynamics are separate evidence levels.

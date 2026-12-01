# Agent-neutral installation and MCP registration

This repository uses the open Agent Skills folder format. The Skill itself is not tied to a specific model vendor or agent. A compatible agent must be able to read local files and execute scripts. Full tool-assisted operation additionally requires an MCP host that supports local stdio servers.

## Install the Skill and its runtime

Windows:

```powershell
git clone https://github.com/Mason-zy/robot-payload-cad-skill.git
cd robot-payload-cad-skill
.\install.ps1
```

Linux/macOS:

```bash
git clone https://github.com/Mason-zy/robot-payload-cad-skill.git
cd robot-payload-cad-skill
bash ./install.sh
```

The installer:
- Copies the Skill into the common user-level `~/.agents/skills/robot-payload-cad` location (override with `-SkillHome` / `--skill-home`).
- Creates an isolated Python 3.12 environment outside the Skill directory.
- Installs build123d/OpenCascade, MuJoCo, trimesh, PyYAML, pypdf and the official MCP Python SDK v2.
- Attempts to install FreeCAD for interactive STEP inspection (unless skipped).
- Tests imports and the MCP server module.
- Attempts MCP registration for detected clients and writes a generic `mcp-config.json` fragment.

The Skill directory is portable. If an agent uses a different skill discovery path, copy the folder there or pass that path to the installer. The Agent Skills specification does not mandate one universal installation directory.

## MCP registration

The MCP server uses local stdio. The generic configuration fragment is written to the runtime directory as `mcp-config.json`:

```json
{
  "mcpServers": {
    "robot-payload-cad": {
      "command": "/absolute/path/to/python",
      "args": ["/absolute/path/to/mcp_server/server.py"],
      "env": {"PYTHONUNBUFFERED": "1"}
    }
  }
}
```

The installer attempts CLI registration for detected Claude Code and Gemini CLI clients, and JSON registration for detected Claude Desktop, Cursor and Gemini settings files. For other MCP hosts, add the generated entry to that host's MCP configuration. Configuration locations and schema wrappers are host-specific; the MCP server itself is standard.

To register into a known JSON config manually:

```powershell
$Py = "$env:LOCALAPPDATA\robot-payload-cad\.venv\Scripts\python.exe"
& $Py scripts\register_mcp.py --python $Py --server "$HOME\.agents\skills\robot-payload-cad\mcp_server\server.py" --runtime-dir "$env:LOCALAPPDATA\robot-payload-cad" --target "PATH_TO_AGENT_MCP_CONFIG.json"
```

After registration, restart/reload the agent and verify that the `robot-payload-cad` server is connected and its tools are visible.

## Agent behavior

- A Skill is instructions and workflow knowledge; it does not itself expose tools.
- MCP exposes deterministic CAD and simulation operations to the agent.
- Install both to get the complete workflow.
- If an agent supports Skills but not MCP, it can still run scripts directly, but the MCP tools will not be available.
- Never mark a tool as connected solely because a config file was written.

# External MCP integrations

This Skill does not vendor MCP server source code. It provides repository addresses so an agent can inspect, install and register the external server that fits the current task and host.

## Recommended addresses

- **CAD modelling / measurement:** https://github.com/pzfreo/build123d-mcp
  - Local STDIO server using the build123d CAD engine.
  - Useful for incremental feature modelling, preview, geometry measurement and STEP/STL export.
- **Unitree robot simulation:** https://github.com/shaoxiang/unitree-mujoco-mcp
  - Unitree-oriented MuJoCo integration. Inspect the repository's current README, source origin, supported robot variants and model paths before installing.
- **General MuJoCo simulation:** https://github.com/Rongxuan-Zhou/mujoco-mcp-server
  - General-purpose simulation, contacts, trajectories and analysis. Check platform/rendering requirements before choosing it.
- **Official Unitree model source (not an MCP server):** https://github.com/unitreerobotics/unitree_mujoco

## Installation policy

1. Check whether the current agent already has suitable CAD/MuJoCo tools. Do not install duplicate servers.
2. Read the external repository's current installation instructions; do not assume its command or configuration has not changed.
3. Install only the MCP server needed for the current stage. The CAD server and simulation server are separate capabilities.
4. Register the server using the current agent host's documented MCP configuration mechanism. Do not assume a vendor-specific config path or silently overwrite existing config.
5. Verify the server appears in the agent's tool list and call a harmless inspection tool before relying on it.
6. If host configuration cannot be automated, return the exact repository address and the minimal host-specific setup instructions.
7. Never copy external MCP server source code into this Skill repository. Local Python dependencies and helper scripts are installed by scripts/setup.ps1 or scripts/setup.sh.

MCP is an optional tool transport, not the source of engineering truth. Deterministic local CAD and MuJoCo checks must remain reproducible from project files and scripts.

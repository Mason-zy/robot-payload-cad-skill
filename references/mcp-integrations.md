# External MCP integrations

MCP server source code is intentionally not included in this repository. The Skill provides external project addresses; the agent should inspect each project's current README and install only what the selected task and host require.

## CAD authoring

**build123d MCP**

https://github.com/pzfreo/build123d-mcp

Provides incremental parametric CAD authoring, rendering, measurement, repair and STEP/STL export through build123d/OpenCascade. The upstream project supports local stdio installation via uv. The runtime installer performs a package preflight/cache step; the current agent host still needs its own MCP registration.

## Unitree robot simulation

**Unitree MuJoCo MCP**

https://github.com/ros-claw/unitree-mujoco-mcp

Use when the selected robot variant and required controller/simulation features are supported. Inspect the current source, model paths, supported variants, platform requirements and tool list before installing.

## General MuJoCo alternative

https://github.com/Rongxuan-Zhou/mujoco-mcp-server

A general-purpose MuJoCo MCP alternative. Check its current operating-system and rendering requirements before choosing it.

## Official robot model source (not an MCP server)

https://github.com/unitreerobotics/unitree_mujoco

Use this as an official model/simulation source. Inspect the exact robot variant, MJCF files and mesh dependencies; do not assume that all model revisions match the user's hardware.

## Installation policy

1. Check whether the current agent already has suitable CAD/MuJoCo tools. Do not install duplicate servers.
2. Read the external repository's current installation instructions; do not assume its command or configuration has not changed.
3. Prefer build123d MCP for CAD authoring. Add Unitree MuJoCo MCP only when the task requires its robot-specific controls or simulation tools.
4. Register servers using the current agent host's documented MCP mechanism. Do not assume a vendor-specific config path or silently overwrite existing config.
5. Verify the server appears in the agent's tool list and call a harmless inspection tool before relying on it.
6. If the host cannot register MCP servers automatically, give the exact repository address and minimal host-specific setup steps.
7. Never copy external MCP server source code into this Skill repository. Local Python dependencies and deterministic helper scripts are installed by the setup scripts.

MCP is a tool transport, not the source of engineering truth. Final claims must be backed by CAD geometry checks, MuJoCo output, source provenance and stated limitations.

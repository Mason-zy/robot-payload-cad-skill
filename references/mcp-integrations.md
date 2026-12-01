# External MCP integrations

The complete workflow uses two external local stdio MCP servers. Their source code is not vendored into this repository. The installer caches each server in a separate uv tool environment and writes a generic configuration fragment to `.robot-payload-cad/mcp-config.json`.

## 1. build123d-mcp — CAD authoring

Repository: https://github.com/pzfreo/build123d-mcp

Use for:
- persistent build123d modelling sessions
- incremental feature construction and repair
- interactive preview/rendering
- geometry measurement and feature inspection
- STEP/STL export

The installer preflights the upstream package using:

```bash
uv tool run --python 3.12 build123d-mcp@latest --version
```

The current agent host must register the generated stdio entry using its own documented MCP configuration mechanism.

## 2. mujoco-mcp-server — robot simulation and analysis

Repository: https://github.com/Rongxuan-Zhou/mujoco-mcp-server

Use for:
- loading MJCF models
- running MuJoCo physics steps
- inspecting contacts and forces
- evaluating trajectories
- batch/sweep tests and simulation analysis
- control and kinematics tools where supported by the selected model

The current upstream project uses the MCP v1 FastMCP API and declares `mcp>=1.26`. The CAD MCP uses MCP SDK v2. The installer therefore runs MuJoCo MCP in a separate uv tool environment constrained with `mcp<2`. Never merge these dependencies into one Python environment.

The installer preflights it with:

```bash
uv tool run --python 3.12 --with "mcp<2" --from git+https://github.com/Rongxuan-Zhou/mujoco-mcp-server mujoco-mcp --help
```

Rendering is disabled in the MCP process using `MUJOCO_MCP_NO_RENDER=1` for reliable headless operation. Use the separately installed MuJoCo viewer/Studio for interactive visualization.

## Optional Unitree-specific MCP

Repository: https://github.com/ros-claw/unitree-mujoco-mcp

Install only when the selected robot variant and robot-specific controller/control tools are required. Inspect the current source, model paths, supported variants, platform requirements, license and tool list before installing. Keep it isolated from MCP v2 dependencies.

## Official robot model source (not an MCP server)

https://github.com/unitreerobotics/unitree_mujoco

Use this as an official model/simulation source. Inspect the exact robot variant, MJCF files and mesh dependencies; do not assume all model revisions match the user's hardware.

## Registration policy

1. Run the repository installer. It caches both required MCP packages and writes `.robot-payload-cad/mcp-config.json`.
2. The agent should inspect the current host's MCP documentation and register both entries from that config. Back up the existing configuration and preserve unrelated servers. Host configuration paths and formats differ; do not assume a vendor-specific path.
3. If the host already has a suitable server, inspect its version and avoid duplicate entries.
4. Back up existing host configuration before editing. Never overwrite unrelated MCP entries.
5. Reload the agent and verify both servers appear and their tools are callable.
6. If the host cannot register MCP servers automatically or the configuration target is ambiguous, ask the user one focused question and provide the exact repository/config details.
7. Never upload private robot/device CAD to external MCP services. Both servers should run locally over stdio.

MCP is a tool transport, not engineering evidence. Final claims must be backed by CAD geometry checks, MuJoCo output, source provenance and stated limitations.

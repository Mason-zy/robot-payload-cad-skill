# MCP integrations

The complete workflow uses two external local stdio MCP servers. Their source code is not vendored into this repository; the installer caches them in isolated uv tool environments and writes a generic config fragment.

## 1. build123d-mcp — required CAD authoring server

Repository: https://github.com/pzfreo/build123d-mcp

Use this as the primary CAD authoring toolbox:
- persistent build123d modelling session
- incremental feature construction and repair
- interactive preview/rendering
- geometry measurement and feature inspection
- STEP/STL export and validation

The installer preflights/caches the upstream package using:

    uv tool run --python 3.12 build123d-mcp@latest --version

MCP launch entry:

    command: /absolute/path/to/uv
    args: ["tool", "run", "--python", "3.12", "build123d-mcp@latest"]

Read the current upstream README and tool list before changing the command or assuming tool names.

## 2. mujoco-mcp-server — required robot simulation server

Repository: https://github.com/Rongxuan-Zhou/mujoco-mcp-server

Use this general-purpose MuJoCo MCP for:
- loading MJCF models
- running simulation steps
- inspecting contacts
- evaluating trajectories
- batch/sweep tests and simulation analysis

The current upstream server uses the MCP v1 FastMCP API. The CAD MCP uses MCP SDK v2. The installer therefore launches MuJoCo MCP in a separate uv tool environment constrained with mcp<2. Do not merge both servers into one Python environment.

The headless launch entry is:

    command: /absolute/path/to/uv
    args:
      - tool
      - run
      - --python
      - "3.12"
      - --with
      - "mcp<2"
      - --from
      - git+https://github.com/Rongxuan-Zhou/mujoco-mcp-server
      - mujoco-mcp
    env:
      MUJOCO_MCP_NO_RENDER: "1"

Rendering is disabled in the MCP process for reliable headless operation. Use the separately installed MuJoCo viewer/Studio for interactive visualization.

## Optional Unitree-specific MCP

Repository: https://github.com/ros-claw/unitree-mujoco-mcp

Install only when the selected robot variant and its robot-specific controller/control tools are required. Inspect the current source, model paths, supported variants, platform requirements, license and tool list before installing. It also uses the older FastMCP API; isolate it from MCP v2 dependencies.

## Official robot model source (not an MCP server)

https://github.com/unitreerobotics/unitree_mujoco

Use this as an official model/simulation source. Inspect the exact robot variant, MJCF files and mesh dependencies; do not assume that all model revisions match the user's hardware.

## Installation and registration policy

1. Run scripts/install.ps1 (Windows) or scripts/install.sh (Linux/macOS). The setup caches both required MCP packages and writes .robot-payload-cad/mcp-config.json.
2. Inspect the current agent host's MCP documentation and register both entries from that config. Host configuration paths and formats differ; do not assume a vendor-specific path.
3. If the host already has a suitable server, inspect its version and avoid duplicate entries.
4. Back up existing host configuration before editing. Never overwrite unrelated MCP entries.
5. Reload the agent and verify both servers appear and their tools are callable.
6. If the host cannot register MCP servers automatically, ask which host/config file to target only after inspecting the available local configuration.
7. Never upload private robot/device CAD to external MCP services. These servers should run locally over stdio.

MCP is a tool transport, not engineering evidence. Final claims must be backed by CAD geometry checks, MuJoCo output, source provenance and stated limitations.

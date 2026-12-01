# External MCP integrations

The installer attempts to cache two external local stdio MCP servers in separate uv tool environments and writes a generic configuration fragment to `.robot-payload-cad/mcp-config.json`. The workspace's build123d or MuJoCo Python runtime can also run the corresponding CAD or simulation work.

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

Use the host's documented mechanism when the CAD MCP needs to be registered. Restricted CAD sessions may reject filesystem or configuration imports such as `pathlib` or `yaml`. Keep the geometry builder independent of file loading. Read the parameters with the local runtime and pass resolved values through the supported CAD tool interface, or build locally and import the resulting STEP for inspection.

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

## Official robot model source (not an MCP server)

https://github.com/unitreerobotics/unitree_mujoco

Use this as an official model/simulation source. Inspect the exact robot variant, MJCF files and mesh dependencies; do not assume all model revisions match the user's hardware.

## Registration policy

1. Reuse suitable servers already available to the host. Use the installer when provisioning is needed.
2. If the task requires a new registration, use the host's documented mechanism. Back up existing configuration and preserve unrelated entries.
3. Reload if the host requires it, then verify the relevant tool with a small CAD or simulation operation.
4. Use the local runtime if registrations are unavailable or would unnecessarily interrupt the work. Ask for host details only when configuration itself is required to proceed.
5. Keep private robot and device CAD local. These servers run over stdio.

MCP is a tool transport, not engineering evidence. Final claims must be backed by CAD geometry checks, MuJoCo output, source provenance and stated limitations.

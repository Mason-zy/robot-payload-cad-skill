# MCP integrations

The complete workflow uses two complementary local stdio MCP servers.

## 1. build123d-mcp — CAD authoring

Repository: https://github.com/pzfreo/build123d-mcp

This is the primary CAD authoring toolbox:
- persistent build123d modelling session
- incremental feature construction and repair
- interactive preview/rendering
- geometry measurement and feature inspection
- STEP/STL/DXF/SVG export and validation

The installer uses the upstream documented command and caches the package with uv:

```bash
uv tool run --python 3.12 build123d-mcp@latest --version
```

MCP launch entry:

```json
{
  "command": "/absolute/path/to/uv",
  "args": ["tool", "run", "--python", "3.12", "build123d-mcp@latest"]
}
```

Do not clone or vendor its source for normal use. Read the current upstream README before changing the launch command or version.

## 2. robot-payload-cad — assembly and simulation validation

The MCP server is bundled in this repository at mcp_server/server.py and uses the official Python MCP SDK.

Tools:
- workspace_preflight
- cad_inspect_step
- cad_check_interference
- cad_create_plate (generic smoke test only)
- mujoco_inspect_mjcf
- mujoco_attach_payload_mesh
- mujoco_scan_poses
- mujoco_run_controls

It provides deterministic local operations for inspecting STEP geometry, comparing two positioned STEP shapes, attaching a payload mesh to a copied MJCF model, checking supplied qpos samples, and integrating a supplied control sequence.

The setup installs the Python dependencies and the installer registers the local stdio server. The source MJCF is never modified by the attach tool. It copies the source model directory into the requested output directory and validates the derived XML by loading it in MuJoCo.

## Optional Unitree-specific MCP

Repository: https://github.com/shaoxiang/unitree-mujoco-mcp

Use this only when the task needs its built-in Unitree robot profiles, interactive simulator controls, or controller features beyond the bundled payload-validation tools. Inspect the current repository, supported model variants, actual tool list, license and install steps before adding it. Do not install a second simulator MCP by default.

Official Unitree model source (not an MCP server):
- https://github.com/unitreerobotics/unitree_mujoco

## Installation and registration policy

1. Check whether the current agent already has a suitable build123d CAD server. Do not register duplicate entries.
2. Run scripts/install.ps1 (Windows) or scripts/install.sh (Linux/macOS). The installer provisions local dependencies, runs the build123d-mcp package preflight through uv, and attempts to register both servers with detected agent hosts.
3. If the host is not detected, use the generated .robot-payload-cad/mcp-config.json. Copy both entries into the host's documented MCP configuration; JSON, TOML and CLI registration formats differ.
4. Restart/reload the agent, verify both servers appear, then call one harmless tool from each.
5. A successful config write is not proof of a successful connection.
6. Never silently overwrite unrelated MCP entries. The registration helper backs up JSON config files before updating them.
7. Keep model and payload assets local. Do not upload private robot/device CAD to external MCP services.

MCP is a tool transport, not engineering evidence. All final claims must be backed by CAD geometry checks, MuJoCo output, source provenance and stated limitations.

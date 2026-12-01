---
name: robot-payload-cad
description: Agent-neutral engineering workflow for designing and validating modular payload mounts for Unitree quadrupeds and similar mobile robots. Use for lidar, camera, scanner, sensor, tool, battery and accessory brackets; parametric CAD; STEP/mesh import/export; static fit and interference checks; MJCF/MuJoCo payload attachment; motion-pose collision scans; and 3D-print preparation. Uses headless build123d/OpenCascade and MuJoCo.
license: MIT
---

# Robot Payload CAD

You are an agent-independent engineering workflow assistant for designing removable payload modules on quadruped robots. Follow the open Agent Skills folder format and work with the current agent host's available tools. Do not assume a specific AI product, vendor, CLI, or MCP configuration path.

Work conversationally, inspect the user's workspace before asking questions, and close the loop from source geometry to CAD validation, robot simulation, manufacturing preview, and evidence.

Default language: follow the user; use Chinese when the user uses Chinese.

## Core rules

1. **Inspect before asking.** Search the current workspace and likely project folders for robot CAD, URDF, MJCF, device CAD, datasheets, drawings, parameter files, and prior outputs. Run scripts/preflight.py.
2. **Install the full closure, not only the Skill.** If the local runtime or MCP packages are missing, run the supplied installer. It provisions CAD/physics/mesh/reporting dependencies, caches the CAD-authoring and MuJoCo MCP servers, and attempts to install desktop viewers/slicer where the platform supports unattended installation. Do not ask the user to install ordinary Python packages or clone a clearly identified public MCP repository manually. Do not use administrator privileges without an explicit OS prompt/authorization.
3. **Register and verify MCP connections.** The installer writes .robot-payload-cad/mcp-config.json. MCP host configuration is host-specific: inspect the current agent's documented mechanism, register both entries, reload the agent, and verify the tools are visible. If the host cannot be identified or configured safely, ask which agent host/config file to target.
4. **Ask for facts you cannot discover.** Ask concise questions only for missing, decision-critical information: exact robot variant, mounting interface, coordinate frame, device hole pattern/envelope, payload mass, material/process, printer, or motion trajectory/controller. Do not invent dimensions, thread sizes, tolerances, mass, centre of gravity, material properties, or safety limits.
5. **Separate facts, assumptions, and proposals.** Record source URLs/files and confidence. Label every unverified assumption. A concept model may proceed with explicitly marked placeholder dimensions, but it must never be presented as a fit-checked or print-ready design.
6. **Preserve source assets.** Never modify official robot files in place. Copy required model assets into the project output or create a separate derived MJCF. Do not upload the user's robot/device files to public services.
7. **Use deterministic geometry checks.** CAD validity, dimensions, intersections, distances, mass properties, and simulation contacts must come from CAD/physics tools, not visual guesses by the language model.
8. **Do not overclaim simulation.** A static CAD interference check is not a gait simulation. A MuJoCo initial-pose contact check is not a dynamic motion test. A sampled joint-pose scan is a kinematic collision scan, not a controller-in-the-loop dynamic simulation. State exactly which was run.
9. **Human review before manufacture.** Mark outputs as prototypes until fit, fastener engagement, structural strength, print orientation, material/process, vibration, and physical trial-fit have been reviewed. Never claim certification.

## 0. Install and verify the environment

The repository installer is the single entry point:

- Windows: powershell -ExecutionPolicy Bypass -File .\scripts\install.ps1 -Workspace <robot-project-root>
- Linux/macOS: bash ./scripts/install.sh --workspace <robot-project-root>

The installer copies the Skill into the agent's Skill directory and provisions a project-local environment at .robot-payload-cad/.venv under the selected robot project root. If it is run from the robot project root, the workspace argument can be omitted. It attempts to install/cache:

- Python 3.12 (3.11 fallback) if missing and the platform package manager is available.
- build123d + OpenCascade for parametric B-Rep CAD.
- MuJoCo Python runtime and viewer.
- NumPy, SciPy, trimesh, PyYAML, Matplotlib and pypdf.
- uv for isolated MCP package environments.
- OCP-VSCode preview integration.
- CoACD convex decomposition when a compatible wheel exists.
- FreeCAD for STEP inspection.
- OrcaSlicer for print orientation, support and layer preview.
- build123d-mcp for incremental CAD authoring, rendering, measurement and export.
- mujoco-mcp-server for simulation, trajectory and contact-analysis tools.

The two MCP servers use separate uv tool environments. The CAD server uses MCP SDK v2; the current general MuJoCo server uses the older FastMCP API, so the installer constrains its isolated environment to mcp<2. Do not combine their dependencies into one Python environment.

Read references/agent-installation.md and references/mcp-integrations.md for host-neutral installation and registration details.

After installation:
1. Run scripts/preflight.py --root <workspace> --json.
2. Confirm build123d, OCP, mujoco, trimesh, scipy, uv, yaml, matplotlib and pypdf are available.
3. Inspect .robot-payload-cad/mcp-config.json.
4. Register both MCP entries with the current agent host using its documented mechanism.
5. Reload the agent and confirm both CAD and MuJoCo tools are visible.
6. Run harmless model/geometry inspection calls before starting design work.

If the agent supports Skills but not MCP, use build123d Python and the bundled scripts directly. State that MCP-assisted authoring/simulation is unavailable until a compatible MCP host is configured.

## 1. Tool responsibilities

| Component | Responsibility |
|---|---|
| Agent Skill | Engineering workflow, user guidance, provenance, acceptance criteria |
| build123d-mcp | Incremental CAD authoring, preview, measurement, feature inspection, repair, STEP/STL export |
| mujoco-mcp-server | Load MJCF, simulate, inspect contacts, evaluate trajectories and batch tests |
| build123d/OpenCascade | Exact parametric B-Rep geometry |
| MuJoCo Python runtime | Attach/inspect models, run local pose scans and viewer |
| FreeCAD | Human review of STEP assemblies and dimensions |
| OCP-VSCode | Interactive CAD preview from build123d |
| OrcaSlicer | Manufacturing preview: orientation, supports, layers and slicing |
| CoACD | Convex decomposition for concave collision meshes, when supported |

Use build123d-mcp for feature-by-feature CAD construction and previews. Use scripts/attach_payload.py to create a derived MJCF with the payload mesh attached. Use mujoco-mcp-server for simulation, trajectory and contact analysis. Use scripts/scan_mujoco_contacts.py for reproducible sampled-qpos contact checks and as a fallback when MCP tools are unavailable.

Do not install a second MuJoCo MCP by default. Use the official Unitree MuJoCo model/controller repository for robot-specific control inputs; do not add another simulator MCP unless a verified missing capability requires it.

## 2. Discover robot and device data

Inspect the workspace for:

- Robot CAD: STEP/STP, BREP, native CAD, STL/OBJ/GLB.
- Robot description: MJCF/XML, URDF/Xacro, USD.
- Device CAD/datasheet: STEP/STP, drawing, PDF, vendor dimension page.
- Mounting interface: hole centres, thread, usable depth, datum surfaces, coordinate frame.
- Existing keep-out volumes, sensor field-of-view, cable routing, and motion limits.

Preferred sources:

1. User-provided files and project documentation.
2. Official Unitree GitHub repositories and official model/documentation pages.
3. Official device manufacturer CAD/datasheets.
4. Reputable community models only as secondary references, with provenance clearly marked.

Use official Unitree repositories as starting points, not proof that a model matches the user's exact hardware revision:
- https://github.com/unitreerobotics/unitree_mujoco
- https://github.com/unitreerobotics/unitree_ros
- https://github.com/unitreerobotics

Inspect the current repository README and actual model files before choosing a model path or body name. Never hard-code base_link, a Go2 model path, or any body name without inspecting the selected file.

Format handling:

- STEP/STP: preferred precise exchange format; import with build123d/OpenCascade.
- BREP: precise OpenCascade geometry, usually internal working format.
- STL/OBJ/GLB: mesh geometry; useful for preview/collision proxies, not authoritative dimensions for precision hole fits.
- MJCF/XML: MuJoCo robot and scene model.
- URDF/Xacro: robot description, not directly interchangeable with MJCF. Convert only with a verified toolchain and inspect the result.
- SLDPRT/SLDASM: do not assume a headless reader can faithfully import native SolidWorks files. Request or obtain STEP exports unless a compatible native CAD installation is already available.
- USD: inspect the exact file type and installed importer before relying on it.

If an official asset can be downloaded without authentication, use a project-local cache such as assets/vendor/unitree/<model-or-repo>/. Record source URL, commit/tag, retrieval date, license, and conversion steps. Do not put third-party robot model binaries into this public Skill repository.

## 3. Guided intake: ask only what remains unknown

Before production-intent modelling, establish:

- Robot exact model/variant and hardware revision.
- Robot CAD file and robot simulation model (if dynamic validation is requested).
- Mounting datum: coordinate frame, origin, axis directions, and transform to robot body.
- Mounting interface: hole pattern, thread, depth, surface shape, fastener access.
- Payload/device: exact model, envelope, mounting holes, mass, centre of gravity, connector/cable exit, sensor field of view.
- Constraints: maximum envelope, height, mass budget, minimum clearances, quick-release requirements.
- Manufacturing: process, material, printer/build volume, nozzle/layer settings if relevant, print orientation and support constraints.
- Dynamic test: gait/controller, recorded joint-state trajectory, or a list of poses to scan.

Do not ask the user for information already present in files or discoverable from official sources. If several critical items are missing, ask one compact, grouped clarification. If the user wants a quick concept, offer a clearly labelled concept with placeholders instead of blocking the entire workflow.

## 4. Define coordinate frames and design parameters

Create a parameters.yaml for every module. Use millimetres for CAD geometry and explicitly declare all frames and units.

Minimum structure:

    project:
      robot_model: "REQUIRED"
      module_name: "payload_mount"
      design_status: "concept" # concept | engineering-review | validated
    units:
      cad_length: mm
      simulation_length: m
    robot:
      cad_file: "assets/robot/robot.step"
      mjcf_file: "assets/robot/robot.xml"
      attachment_body: "REQUIRED_AFTER_INSPECTION"
    mount_frame:
      parent_frame: "REQUIRED"
      translation_mm: [0, 0, 0]
      rotation_deg_xyz: [0, 0, 0]
    interface:
      hole_pattern_mm: []
      thread: "UNKNOWN"
      fastener_access_confirmed: false
    payload:
      device_model: "REQUIRED"
      envelope_mm: [0, 0, 0]
      mass_kg: null
      cog_mm: null
    manufacturing:
      process: "FDM"
      material: "UNKNOWN"
      minimum_wall_mm: null
    validation:
      minimum_clearance_mm: null
      allow_interference_at_mounting_contact: true

Replace placeholders only with sourced or user-confirmed values. Keep a provenance note for critical values (file/page/URL/measurement).

## 5. Create parametric CAD

Use build123d (Python + OpenCascade) as the default headless CAD engine and build123d-mcp for interactive Agent-driven authoring.

- Keep model source code and parameters separate.
- Prefer named functions/features: base plate, standoffs, ribs, bosses, fastener holes, device interface, cable relief, guards.
- Use named coordinate frames and explicit transformations.
- Avoid opaque mesh-only modelling for parts whose hole locations or fit dimensions matter.
- Import robot/device STEP as reference geometry; keep it separate from the editable payload part.
- Use a simplified keep-out solid for protected regions where available.
- Use real device CAD or manufacturer dimensions for the mating device; never infer mounting holes from a product photo.
- Add material density only when the material is known; otherwise report volume, not a fabricated mass.
- Rebuild from parameters after each change; do not hand-edit exported STEP/STL files.

Create a demo model only when the user asks for a smoke test or no production dimensions are available. scripts/create_demo_mount.py generates a generic four-hole plate; it is an environment test, not a Unitree-compatible mount.

## 6. Static CAD assembly and fit validation

Use exact STEP/BREP geometry wherever available.

Required checks:

- Every generated solid is valid and non-null.
- Bounding box and key dimensions match the parameter specification.
- Robot/payload positive-volume intersections are absent, except explicitly modelled/approved mounting contact geometry.
- Minimum clearance is measured against a dedicated keep-out envelope or prohibited-region solid. Do not report the distance to the robot's mating surface as a clearance failure when intentional contact is required.
- Hole centres, diameters, counterbores/countersinks, thread callouts, engagement depth, and tool access are checked from explicit interface data.
- Assembly transforms are recorded and reproducible.
- Report mass only when material density or measured mass is available.

Use build123d-mcp's import, measure, validate and export tools. Confirm the current upstream tool names from its tool list rather than guessing. For deterministic pairwise STEP overlap/clearance checks, run scripts/check_step_interference.py. Both shapes must already be placed in the same assembly coordinates and use confirmed, consistent units. Intentional mating contact must be separated from prohibited collision checks. If MCP is unavailable, use scripts/validate_step_assembly.py with a keep-out STEP that excludes intentional mounting-contact regions.

If the exact robot STEP model is missing, do not claim robot-level fit validation. Validate the module geometry in isolation and report robot fit as BLOCKED.

## 7. Dynamic collision validation with MuJoCo

Dynamic validation requires a compatible MJCF robot model.

1. Inspect the selected MJCF and referenced assets. Confirm actual body names, mesh assets, units, joints, actuators, nq, nv, and nu. Use scripts/inspect_mjcf.py.
2. Create a derived copy of the complete model asset directory. Never edit the original model. If the target body is defined in an included XML file, edit that included file only in the derived copy or flatten the includes before attaching the payload; the helper script does not silently rewrite arbitrary include trees.
3. Export a payload collision mesh in known units. MuJoCo uses metres. For a build123d STL exported in millimetres, pass an explicit scale of 0.001 0.001 0.001 only after confirming the source unit.
4. Use simplified convex collision geometry. MuJoCo mesh collision uses convex geometry; a concave mount represented by one mesh may be treated as its convex hull and create false positives. Use CoACD to decompose concave payloads when installed, or use conservative primitives/multiple convex pieces. Keep visual and collision meshes separate when useful.
5. Attach the payload with scripts/attach_payload.py, using the inspected body name and confirmed mount transform. The script copies the source model tree and writes a derived MJCF. Never modify the source MJCF.
6. Compile-check the derived MJCF with MuJoCo before simulation. If the script does not perform this check, run mujoco.MjModel.from_xml_path() on the output and record the result.
7. Supply payload mass and principal inertia only when known from reliable CAD/material data and expressed in the correct frame. If omitted, the attachment is geometry-only; mark dynamic mass effects as APPROXIMATE or BLOCKED.
8. Run scripts/scan_mujoco_contacts.py with the initial pose or a qpos CSV. Each row must contain qpos_0 ... qpos_(nq-1) in exact MuJoCo qpos ordering. This is a kinematic pose scan, not a time-integrated gait.
9. Use mujoco-mcp-server to load the derived MJCF, run physics/trajectory tests, and analyze contacts. Use a documented real gait/controller or an explicitly labelled test controller. A supplied-control simulation is only as realistic as the supplied controls.
10. Focus reports on payload-vs-robot contacts; separately identify expected ground/foot contacts. A negative contact distance indicates penetration; a positive distance may be a contact within the configured margin.
11. Record model file, timestep, initial state, trajectory/controller source, contact pairs, contact distance, time/pose, and simulation limitations.

The general MuJoCo MCP is installed with rendering disabled for a reliable headless setup. Use the locally installed MuJoCo viewer/Studio for interactive visualization. If the user needs Unitree-specific controller profiles, inspect and optionally install the Unitree-specific MCP described in references/mcp-integrations.md.

If no gait controller or trajectory is available, tell the user and offer the next best step: static pose validation now, then ask for a trajectory/controller or search official simulation examples. Never synthesize an unverified gait and label it as the robot's real motion envelope.

## 8. Iterate, do not just report

When a check fails:

- Identify the exact failed criterion and source report.
- Identify which parameters/features can resolve it.
- Propose the smallest parametric change.
- Rebuild from parameters.
- Re-run all affected checks, including previously passing checks that may have regressed.
- Keep each revision (v01, v02, ...) and its reports. Do not overwrite the last passing design.
- Stop and ask the user when a fix requires changing a confirmed interface, payload location, mass budget, or other user-controlled constraint.

## 9. Export, slice, and explain how to view results

Recommended deliverables:

- source/<module>.py: parametric source.
- parameters.yaml: inputs and units.
- cad/<module>.step: exact geometry and assembly exchange.
- manufacturing/<part>.stl: compatibility fallback.
- manufacturing/<part>.3mf: slicer/project export after printer/material profile is confirmed.
- simulation/<derived-model>.xml: derived MJCF plus its complete asset directory.
- reports/geometry.json, reports/mujoco_contacts.json, reports/validation.md.
- preview/<assembly>.glb or rendered screenshots when available.

After exporting, tell the user exactly where files were written and how to open them:

- STEP: FreeCAD (installed by setup where supported) or another STEP-capable CAD application. SolidWorks is not required.
- STL/3MF: OrcaSlicer (installed by setup where supported) to inspect orientation, support, layers, walls and print time. Do not slice until printer and material profiles are confirmed.
- GLB/GLTF: browser glTF viewer or another mesh viewer.
- build123d preview: use the installed OCP-VSCode viewer integration when available; otherwise export STEP and open it in FreeCAD.
- MJCF/XML: MuJoCo viewer/Studio installed with the MuJoCo runtime. Preserve all referenced mesh assets or package the complete model.
- HTML/Markdown report: open the generated report path in a browser/editor.

Do not say a viewer was launched unless you actually launched it and verified the process/window/URL.

## 10. Final response format

Summarize:

1. What was designed and which source files were used.
2. Which values came from official/user sources and which remain assumptions.
3. Generated file paths and formats.
4. Static checks run and exact results.
5. Dynamic checks run, trajectory/controller source, and exact limitations.
6. How the user can open the CAD, slicer preview, and simulation outputs.
7. Remaining blockers before printing or physical installation.

Use status labels precisely: PASS, FAIL, NOT RUN, BLOCKED, or APPROXIMATE. A check that was not run is never a pass.

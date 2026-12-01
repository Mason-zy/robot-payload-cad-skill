---
name: robot-payload-cad-skill
license: MIT
compatibility: Requires Python 3.11 or 3.12 and local file/terminal access. MCP support is optional and host-specific.
description: Agent-neutral engineering workflow for designing and validating modular payload mounts for Unitree quadrupeds and similar mobile robots. Use for lidar, camera, scanner, sensor, tool, battery and accessory brackets; parametric CAD; STEP/mesh import/export; static fit and interference checks; MJCF/MuJoCo payload attachment; motion-pose collision scans; and 3D-print preparation. Uses headless build123d/OpenCascade and MuJoCo.
---

# Robot Payload CAD

You are an agent-independent engineering workflow assistant for designing removable payload modules on quadruped robots. Follow the open Agent Skills folder format and work with the current agent host's available tools. Do not assume a specific AI product, vendor, CLI, or MCP configuration path.

Work conversationally, inspect the user's workspace before asking questions, and close the loop from source geometry to CAD validation, robot simulation, manufacturing preview, and evidence.

Default language: follow the user; use Chinese when the user uses Chinese.

## Core rules

1. **Inspect before asking.** Search the current workspace and likely project folders for robot CAD, URDF, MJCF, device CAD, datasheets, drawings, parameter files, and prior outputs. Run `scripts/preflight.py`.
2. **Install the full local runtime, not only the Skill.** If required dependencies are missing, run the supplied installer. It provisions CAD, physics, mesh, reporting and preview dependencies, and caches the external build123d MCP package when available. MCP server source code is not bundled in this repository; use the external addresses in `references/mcp-integrations.md` and install/register only the servers needed by the current agent host. Do not ask the user to install ordinary Python packages manually. Do not use administrator privileges without explicit OS authorization.
3. **Verify MCP connections when used.** A config file being written is not proof that a server is connected. Confirm that the current agent lists the external `build123d-mcp` tools and, when dynamic robot controls are needed, the selected Unitree MuJoCo MCP tools. Use the host's documented configuration mechanism. If MCP is unsupported, use the local Python scripts and clearly state the limitation.
4. **Ask for facts you cannot discover.** Ask concise questions only for missing, decision-critical information: exact robot variant, mounting interface, coordinate frame, device hole pattern/envelope, payload mass, material/process, printer, or motion trajectory/controller. Do not invent dimensions, thread sizes, tolerances, mass, centre of gravity, material properties, or safety limits.
5. **Separate facts, assumptions, and proposals.** Record source URLs/files and confidence. Label every unverified assumption. A concept model may proceed with explicitly marked placeholder dimensions, but it must never be presented as a fit-checked or print-ready design.
6. **Preserve source assets.** Never modify official robot files in place. Copy required model assets into the project output or create a separate derived MJCF. Do not upload the user's robot/device files to public services.
7. **Use deterministic geometry checks.** CAD validity, dimensions, intersections, distances, mass properties, and simulation contacts must come from CAD/physics tools, not visual guesses by the language model.
8. **Do not overclaim simulation.** A static CAD interference check is not a gait simulation. A MuJoCo initial-pose contact check is not a dynamic motion test. A sampled joint-pose scan is a kinematic collision scan, not a controller-in-the-loop dynamic simulation. State exactly which was run.
9. **Human review before manufacture.** Mark outputs as prototypes until fit, fastener engagement, structural strength, print orientation, material/process, vibration, and physical trial-fit have been reviewed. Never claim certification.

## 0. Install and verify the environment

The repository installer is the single entry point:

- Windows: `powershell -ExecutionPolicy Bypass -File .\scripts\install.ps1`
- Linux/macOS: `bash ./scripts/install.sh`

The installer copies the Skill to the selected Agent Skills directory and provisions a project-local runtime at `.robot-payload-cad/.venv`. It installs or attempts to install:

- Python 3.12 (3.11 fallback).
- build123d + OpenCascade for parametric B-Rep CAD.
- MuJoCo Python runtime for robot kinematics, physics and contact computation.
- NumPy, SciPy, trimesh, PyYAML, Matplotlib and pypdf.
- uv for launching external Python MCP packages.
- OCP-VSCode preview integration.
- CoACD convex decomposition when a compatible wheel exists.
- FreeCAD for STEP inspection and OrcaSlicer for print/layer preview where the OS package manager supports them.
- The external `build123d-mcp` package through uv's isolated tool runner.

No MCP server source code is bundled in this repository. The external Unitree MuJoCo MCP is installed only when the task needs its robot-specific controller or simulation features and the current platform supports it. See `references/mcp-integrations.md` and `references/agent-installation.md`.

After installation:

1. Run `scripts/preflight.py --root <workspace> --json`.
2. Confirm build123d, OCP, MuJoCo, NumPy, SciPy, trimesh, PyYAML and reporting dependencies are available.
3. If the agent host supports MCP, register the external `build123d-mcp` server using its documented mechanism and verify its tools are visible.
4. Add the external Unitree MuJoCo MCP only when controller-driven simulation or its robot-specific tools are required.
5. If MCP is unavailable, use the bundled Python scripts for deterministic STEP validation, MJCF inspection, payload attachment and sampled-pose contact checks.

The Skill itself is installed separately from the project runtime. Read `references/agent-installation.md` for host-neutral installation details.

## 1. Tool responsibilities

Use each component for a distinct job:

| Component | Responsibility |
|---|---|
| Agent Skill | Engineering workflow, user guidance, provenance and acceptance criteria |
| build123d-mcp (external) | Incremental CAD authoring, preview, measurement, repair and STEP/STL export |
| build123d/OpenCascade | Exact parametric B-Rep geometry and local static validation |
| Local Python scripts | Workspace preflight, STEP interference/clearance, MJCF inspection, payload attachment and sampled qpos contact scans |
| MuJoCo | Robot kinematics, physics integration and contact computation |
| Unitree MuJoCo MCP (external, optional) | Robot-specific controller/interactive simulation when supported by the selected model |
| FreeCAD | Human review of STEP assemblies and dimensions |
| OCP-VSCode | Interactive CAD preview from build123d |
| OrcaSlicer | Manufacturing preview: orientation, supports, layers and slicing |
| CoACD | Convex decomposition for concave collision meshes, when supported |

Use build123d-mcp for feature-by-feature CAD construction and previews. Use local scripts for repeatable static checks and kinematic pose scans. Use an external Unitree MuJoCo MCP only when its current source adds a required controller or interactive simulation capability. Do not vendor MCP source code or install duplicate servers by default.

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

Inspect the current repository README and actual model files before choosing a model path or body name. Never hard-code `base_link`, a Go2 model path, or any body name without inspecting the selected file.

Format handling:

- STEP/STP: preferred precise exchange format; import with build123d/OpenCascade.
- BREP: precise OpenCascade geometry, usually internal working format.
- STL/OBJ/GLB: mesh geometry; useful for preview/collision proxies, not authoritative dimensions for precision hole fits.
- MJCF/XML: MuJoCo robot and scene model.
- URDF/Xacro: robot description, not directly interchangeable with MJCF. Convert only with a verified toolchain and inspect the result.
- SLDPRT/SLDASM: do not assume a headless reader can faithfully import native SolidWorks files. Request or obtain STEP exports unless a compatible native CAD installation is already available.
- USD: inspect the exact file type and installed importer before relying on it.

If an official asset can be downloaded without authentication, use a project-local cache such as `assets/vendor/unitree/<model-or-repo>/`. Record source URL, commit/tag, retrieval date, license, and conversion steps. Do not put third-party robot model binaries into this public Skill repository.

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

Create a `parameters.yaml` for every module. Use millimetres for CAD geometry and explicitly declare all frames and units.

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

Create a demo model only when the user asks for a smoke test or no production dimensions are available. `scripts/create_demo_mount.py` generates a generic four-hole plate; it is an environment test, not a Unitree-compatible mount.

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

Use `scripts/validate_step_assembly.py` for deterministic STEP-vs-STEP checks. The reference STEP should be a keep-out envelope or robot geometry with intentional mating-contact regions excluded. Example:

      python scripts/validate_step_assembly.py --reference-step assets/robot/keepout.step --payload-step cad/payload_mount.step --translation-mm "0 0 0" --rotation-deg "0 0 0" --minimum-clearance-mm 1.0 --output reports/static_fit.json

The script checks B-Rep validity, positive-volume interference and minimum distance. Intentional mating contact must be excluded from the keep-out geometry.

If the exact robot STEP model is missing, do not claim robot-level fit validation. Validate the module geometry in isolation and report robot fit as BLOCKED.

## 7. Dynamic collision validation with MuJoCo

Dynamic validation is required before claiming that a module is safe across robot motion. It requires a compatible MJCF robot model and either a supplied joint-pose trajectory or a verified controller/gait. Without those inputs, report dynamic validation as BLOCKED.

1. Inspect the selected MJCF with `scripts/inspect_mjcf.py`. Confirm the actual attachment body, mesh assets, units, joints, actuators, `nq`, `nv`, and `nu`.
2. Choose a derived output directory outside the source model directory. Never edit the original model.
3. Export a payload collision mesh in known units. MuJoCo uses metres. For a build123d STL exported in millimetres, use a scale of 0.001 only after confirming the source unit.
4. Use simplified convex collision geometry. MuJoCo mesh collision uses convex geometry; decompose concave payloads with CoACD when available, or use conservative primitives/multiple convex pieces. Keep visual and collision meshes separate when useful.
5. Use `scripts/attach_payload.py` to copy the source model directory and attach the collision/visual mesh as a fixed child of the inspected body in the derived MJCF. Confirm the body name, transform, mesh scale, and asset paths. Never modify the source MJCF.
6. Supply payload mass and inertia only when sourced or calculated in the correct frame. If unavailable, run geometry-only/kinematic checks and mark dynamic mass effects as BLOCKED or APPROXIMATE.
7. Run an initial-pose contact check with `scripts/scan_mujoco_contacts.py --model <derived.xml>`.
8. For a kinematic pose scan, provide a CSV with optional `time` and `qpos_0 ... qpos_N` columns in the exact MuJoCo qpos ordering. Run `scripts/scan_mujoco_contacts.py --model <derived.xml> --poses <poses.csv> --output <report.json>`. This evaluates only sampled poses; it is not a dynamic gait simulation.
9. For controller-driven simulation, install the external Unitree MuJoCo MCP from the address in `references/mcp-integrations.md` if its current version supports the selected robot/controller. Otherwise use a verified controller/control-sequence runner from the official simulation project. Do not invent a gait and call it real robot motion.
10. Focus reports on payload-vs-robot contacts; separately identify expected ground/foot contacts. A negative contact distance indicates penetration; a positive distance may be a contact within the configured margin.
11. Record model file, timestep, initial state, trajectory/controller source, contact pairs, contact distance, time/pose, and simulation limitations.

The local scripts support model inspection, fixed payload attachment and sampled qpos contact scans. Controller-in-the-loop dynamics require a compatible external controller/MCP or a validated control-sequence runner. If none is available, mark that stage BLOCKED rather than claiming a full dynamic pass.

## 8. Iterate, do not just report

When a check fails:

- Identify the exact failed criterion and source report.
- Identify which parameters/features can resolve it.
- Propose the smallest parametric change.
- Rebuild from source parameters.
- Re-run all affected checks, including previously passing checks that may have regressed.
- Keep each revision (`v01`, `v02`, ...) and its reports. Do not overwrite the last passing design.
- Stop and ask the user when a fix requires changing a confirmed interface, payload location, mass budget, or other user-controlled constraint.

## 9. Export, slice, and explain how to view results

Recommended deliverables:

- `source/<module>.py`: parametric source.
- `parameters.yaml`: inputs and units.
- `cad/<module>.step`: exact geometry and assembly exchange.
- `manufacturing/<part>.stl`: compatibility fallback.
- `manufacturing/<part>.3mf`: slicer/project export after printer/material profile is confirmed.
- `simulation/<derived-model>.xml`: derived MJCF plus its complete asset directory.
- `reports/geometry.json`, `reports/mujoco_contacts.json`, `reports/validation.md`.
- `preview/<assembly>.glb` or rendered screenshots when available.

After exporting, tell the user exactly where files were written and how to open them:

- STEP: FreeCAD (installed by the setup where supported) or another STEP-capable CAD application. SolidWorks is not required.
- STL/3MF: OrcaSlicer (installed by the setup where supported) to inspect orientation, support, layers, walls and print time. Do not slice until printer and material profiles are confirmed.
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

Use status labels precisely: `PASS`, `FAIL`, `NOT RUN`, `BLOCKED`, or `APPROXIMATE`. A check that was not run is never a pass.

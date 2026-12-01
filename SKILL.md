---
name: robot-payload-cad
description: Build and validate parametric CAD for robot payload mounts and standalone articulated fixtures. Use for reference-image reconstruction, brackets and clamps, STEP assembly export, fit and interference checks, MuJoCo mechanism or robot-payload simulation, and print preparation.
license: MIT
---

# Robot Payload CAD

Use build123d/OpenCascade and MuJoCo with the tools available on the current host. Follow the user's language.

## Choose the workflow

- **Robot-mounted payload.** When the task calls for integration with a specific robot, identify the revision and mounting frame. Use the robot-specific discovery and attachment steps below.
- **Standalone mechanism.** When evaluating a fixture or gripper in its own setup, model the device and its mating objects in a standalone scene. Use [the standalone workflow](references/concept-and-standalone.md) for pose checks and simulation.
- **Geometry or manufacturing only.** Use the CAD and export checks relevant to the requested deliverable. Run simulation or slicer checks when they are needed for the user's task.

When reconstructing from photos or renders, use [the reference evidence guidance](references/concept-and-standalone.md#work-from-available-evidence) to document the basis of the geometry and its dimensions.

## Core rules

1. **Inspect before asking.** Search the workspace for relevant CAD, scenes, drawings, datasheets, photos, parameters, and prior outputs. Ask only for missing inputs that block the requested result.
2. **Record provenance.** Link each important value to a measured or published source, user confirmation, or a labelled concept assumption. Make concept assumptions editable. Keep real interface, material, mass, and safety parameters unknown until supported.
3. **Preserve source assets.** Use project-local copies or separate derived files for edits. Keep private robot and device assets local.
4. **Measure with CAD and simulation tools.** Check geometry validity, dimensions, intersections, distances, and contacts with the relevant solver. Report whether the run was static, sampled kinematic, or time-integrated and state the limits of that test.
5. **Keep prototype status until physical validation.** Manufacturing and installation require review of fit, fastener engagement, structural strength, material and process, vibration, and physical trial-fit.

## 0. Verify the environment

Reuse the workspace's working tools, including any project-local runtime at `.robot-payload-cad/.venv`. For a new or uncertain workspace, run `scripts/preflight.py --root <workspace> --json` and verify the needed tool with a small CAD or simulation operation.

If provisioning is needed, use [agent installation](references/agent-installation.md). For host configuration requested or required by the task, use [MCP integrations](references/mcp-integrations.md). A working local build123d or MuJoCo runtime can complete the corresponding work when an MCP connection or optional desktop app is unavailable.

## 1. Tool responsibilities

| Component | Responsibility |
|---|---|
| Agent Skill | Engineering workflow, user guidance, provenance, acceptance criteria |
| build123d-mcp | Incremental CAD authoring, preview, measurement, feature inspection, repair, STEP/STL export |
| mujoco-mcp-server | Load MJCF, simulate, inspect contacts, evaluate trajectories and batch tests |
| build123d/OpenCascade | Exact parametric B-Rep geometry |
| MuJoCo Python runtime | Build and compile scenes, run pose scans and time-integrated tests, launch the viewer |
| FreeCAD | Human review of STEP assemblies and dimensions |
| OCP-VSCode | Interactive CAD preview from build123d |
| OrcaSlicer | Manufacturing preview: orientation, supports, layers and slicing |
| CoACD | Convex decomposition for concave collision meshes, when supported |

Use build123d-mcp for interactive geometry and previews when available. Use the MuJoCo MCP or Python runtime for physics and contact analysis. For robot-mounted payloads, `scripts/attach_payload.py` creates a derived MJCF and `scripts/scan_mujoco_contacts.py` performs reproducible sampled-qpos checks.

Do not install a second MuJoCo MCP by default. Use the official Unitree MuJoCo model/controller repository for robot-specific control inputs; do not add another simulator MCP unless a verified missing capability requires it.

## 2. Discover robot and device data

Inspect the workspace for the interfaces that apply to the chosen workflow:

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

For production-intent work, establish the applicable items below. Resolve robot details when the result depends on a robot interface.

- Robot exact model/variant and hardware revision.
- Robot CAD file and robot simulation model (if dynamic validation is requested).
- Mounting datum: coordinate frame, origin, axis directions, and transform to robot body.
- Mounting interface: hole pattern, thread, depth, surface shape, fastener access.
- Payload/device: exact model, envelope, mounting holes, mass, centre of gravity, connector/cable exit, sensor field of view.
- Constraints: maximum envelope, height, mass budget, minimum clearances, quick-release requirements.
- Manufacturing: process, material, printer/build volume, nozzle/layer settings if relevant, print orientation and support constraints.
- Dynamic test: gait/controller, recorded joint-state trajectory, or a list of poses to scan.

Use existing files and official sources first. Group questions about missing decision-critical inputs. For a concept, proceed with labelled placeholders when geometry or motion can still be evaluated.

## 4. Define coordinate frames and design parameters

Create a `parameters.yaml` for each module. Use millimetres for CAD geometry and declare the frames and units. In a standalone model, record the fixture or world frame, mating geometry, and motion parameters. The robot fields below apply to a robot integration.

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

Use sourced or user-confirmed values for verified parameters. Keep a provenance note for critical values and label dimensions used for a concept or simulation scenario.

## 5. Create parametric CAD

Use build123d (Python + OpenCascade) as the default headless CAD engine and build123d-mcp for interactive Agent-driven authoring.

- Keep model source code and parameters separate. For a restricted CAD MCP, load configuration in the host-side entry point and pass resolved parameters to the geometry code. [MCP integrations](references/mcp-integrations.md)
- Prefer named functions/features: base plate, standoffs, ribs, bosses, fastener holes, device interface, cable relief, guards.
- Use named coordinate frames and explicit transformations.
- Avoid opaque mesh-only modelling for parts whose hole locations or fit dimensions matter.
- Import robot/device STEP as reference geometry; keep it separate from the editable payload part.
- Use a simplified keep-out solid for protected regions where available.
- Use real device CAD or manufacturer dimensions for the mating device; never infer mounting holes from a product photo.
- Add material density only when the material is known; otherwise report volume, not a fabricated mass.
- Rebuild from parameters after each change; do not hand-edit exported STEP/STL files.

Use `scripts/create_demo_mount.py` for an environment smoke test. For a reference-image concept, build the requested geometry with explicitly scoped placeholders.

## 6. Static CAD assembly and fit validation

Use exact STEP/BREP geometry wherever available.

Apply the checks relevant to the assembly and its requested interfaces:

- Every generated solid is valid and non-null.
- Bounding box and key dimensions match the parameter specification.
- Reimport each delivered STEP and compare its solid count, coordinate bounds, and validity with the source assembly. When exporting multiple poses, give each pose its own shape instances and check the exports after all pose assemblies have been constructed. [STEP export check](scripts/check_step_export.py)
- Robot/payload positive-volume intersections are absent, except explicitly modelled/approved mounting contact geometry.
- Minimum clearance is measured against a dedicated keep-out envelope or prohibited-region solid. Do not report the distance to the robot's mating surface as a clearance failure when intentional contact is required.
- Hole centres, diameters, counterbores/countersinks, thread callouts, engagement depth, and tool access are checked from explicit interface data.
- Assembly transforms are recorded and reproducible.
- Report mass only when material density or measured mass is available.

Use build123d-mcp's import, measure, validate and export tools. Confirm the current upstream tool names from its tool list rather than guessing. For deterministic pairwise STEP overlap/clearance checks, run scripts/check_step_interference.py. Both shapes must already be placed in the same assembly coordinates and use confirmed, consistent units. Intentional mating contact must be separated from prohibited collision checks. If MCP is unavailable, use scripts/validate_step_assembly.py with a keep-out STEP that excludes intentional mounting-contact regions.

If robot fit was requested and the exact robot STEP is missing, validate the module geometry in isolation and report robot fit as BLOCKED.

## 7. Motion and collision validation with MuJoCo

Compile the delivered scene with the runtime. For a standalone fixture or mechanism, use [the standalone workflow](references/concept-and-standalone.md). The steps below apply to an existing robot model with a payload attached.

1. Inspect the selected MJCF and referenced assets. Confirm actual body names, mesh assets, units, joints, actuators, nq, nv, and nu. Use scripts/inspect_mjcf.py.
2. Create a derived copy of the complete model asset directory. Never edit the original model. If the target body is defined in an included XML file, edit that included file only in the derived copy or flatten the includes before attaching the payload; the helper script does not silently rewrite arbitrary include trees.
3. Export a payload collision mesh in known units. MuJoCo uses metres. For a build123d STL exported in millimetres, pass an explicit scale of 0.001 0.001 0.001 only after confirming the source unit.
4. Use simplified convex collision geometry. MuJoCo mesh collision uses convex geometry; a concave mount represented by one mesh may be treated as its convex hull and create false positives. Use CoACD to decompose concave payloads when installed, or use conservative primitives/multiple convex pieces. Keep visual and collision meshes separate when useful.
5. Attach the payload with scripts/attach_payload.py, using the inspected body name and confirmed mount transform. The script copies the source model tree and writes a derived MJCF. Never modify the source MJCF.
6. Compile-check the derived MJCF with MuJoCo before simulation. If the script does not perform this check, run mujoco.MjModel.from_xml_path() on the output and record the result.
7. Supply payload mass and principal inertia only when known from reliable CAD/material data and expressed in the correct frame. If omitted, the attachment is geometry-only; mark dynamic mass effects as APPROXIMATE or BLOCKED.
8. Run scripts/scan_mujoco_contacts.py with the initial pose or a qpos CSV. Each row must contain qpos_0 ... qpos_(nq-1) in exact MuJoCo qpos ordering. This is a kinematic pose scan, not a time-integrated gait.
9. Use the MuJoCo MCP or Python runtime to load the derived MJCF, run physics/trajectory tests, and analyse contacts. Use a documented gait/controller or an explicitly labelled test controller.
10. Focus reports on payload-vs-robot contacts; separately identify expected ground/foot contacts. A negative contact distance indicates penetration; a positive distance may be a contact within the configured margin.
11. Record model file, timestep, initial state, trajectory/controller source, contact pairs, contact distance, time/pose, and simulation limitations.

The installer configures the general MuJoCo MCP for headless use. Use the local MuJoCo viewer for interactive playback.

If a real trajectory is unavailable, run the checks supported by the available data and identify the unverified motion range. Use official model/controller examples where they apply.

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

Select deliverables for the requested scope:

- source/<module>.py: parametric source.
- parameters.yaml: inputs and units.
- cad/<module>.step: exact geometry and assembly exchange.
- manufacturing/<part>.stl: compatibility fallback.
- manufacturing/<part>.3mf: slicer/project export after printer/material profile is confirmed.
- simulation/<model>.xml: standalone or derived MJCF, its complete asset directory, and any driver needed to replay the test.
- reports/geometry.json, reports/mujoco_contacts.json, reports/validation.md.
- preview/<assembly>.glb or rendered screenshots when available.

After exporting, tell the user exactly where files were written and how to open them:

- STEP: FreeCAD (installed by setup where supported) or another STEP-capable CAD application. SolidWorks is not required.
- STL/3MF: OrcaSlicer (installed by setup where supported) to inspect orientation, support, layers, walls and print time. Do not slice until printer and material profiles are confirmed.
- GLB/GLTF: browser glTF viewer or another mesh viewer.
- build123d preview: use the installed OCP-VSCode viewer integration when available; otherwise export STEP and open it in FreeCAD.
- MJCF/XML: MuJoCo viewer/Studio installed with the MuJoCo runtime. Preserve all referenced mesh assets or package the complete model.
- HTML/Markdown report: open the generated report path in a browser/editor.

For an interactive handoff or playback request, follow [the viewer handoff checks](references/visualization.md).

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

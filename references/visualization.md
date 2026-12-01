# Viewing generated models and simulation

## CAD and meshes

- STEP/STP: open with FreeCAD or another CAD application that supports STEP. SolidWorks is not required.
- STL: open with a slicer (PrusaSlicer, OrcaSlicer, Cura) or mesh viewer.
- GLB/GLTF: open with a browser 3D viewer such as the user's own show3d project, or any glTF viewer.
- build123d source: rerun the Python script after changing parameters; keep the source and parameter file together.

## MuJoCo

For a scene that contains the requested behaviour in MJCF, use the installed viewer:
`python -m mujoco.viewer --mjcf path/to/model.xml`

When the motion depends on a separate controller or phase script, launch its viewer entry point and give the user the same start command or launcher. Include the XML, relative assets, and required driver in the delivered directory or archive. Load the delivered scene with those assets to verify portability.

## Interactive handoff

When asked to open or play a simulation, launch the native viewer where available and verify the window. For a requested single playback, verify the required phases and the final state from simulation state, a run log, or the actual viewer. Hold the final state in the open window so the user can orbit it. Explain the relevant controls for that viewer.

## Explain what was actually produced

Tell the user:
- exact output paths
- which viewer opens each format
- how to start the viewer
- the verified viewer state when an interactive launch was requested
- the validation performed and any remaining limits

Never claim a browser viewer is hosted or accessible unless you launched it and verified the URL.

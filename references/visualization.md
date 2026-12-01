# Viewing generated models and simulation

## CAD and meshes

- STEP/STP: open with FreeCAD or another CAD application that supports STEP. SolidWorks is not required.
- STL: open with a slicer (PrusaSlicer, OrcaSlicer, Cura) or mesh viewer.
- GLB/GLTF: open with a browser 3D viewer such as the user's own show3d project, or any glTF viewer.
- build123d source: rerun the Python script after changing parameters; keep the source and parameter file together.

## MuJoCo

Open an MJCF XML with the MuJoCo viewer if the installed package supports it:
`python -m mujoco.viewer --mjcf path/to/model.xml`

For portable sharing, include the complete asset directory or create a self-contained MJZ package. Do not send only an XML that references missing relative mesh paths.

## Explain what was actually produced

Tell the user:
- exact output paths
- which viewer opens each format
- how to start the viewer
- whether a viewer was actually launched or merely recommended
- what checks ran and what did not

Never claim a browser viewer is hosted or accessible unless you launched it and verified the URL.

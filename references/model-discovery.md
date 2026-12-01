# Robot and payload model discovery

## Search order

1. Current workspace and user-designated folders.
2. Official Unitree GitHub and model documentation.
3. Official device vendor CAD/datasheet pages.
4. Community models as secondary references only.

Starting points:
- https://github.com/unitreerobotics/unitree_mujoco
- https://github.com/unitreerobotics/unitree_ros
- https://github.com/unitreerobotics

Inspect repository README, release/tag, actual file tree, model variant, mesh references, license, and coordinate conventions. Never assume that an asset called Go2 or B2 matches the user's exact hardware revision.

## File interpretation

- STEP/STP: precise boundary-representation geometry; preferred for fit.
- STL/OBJ/GLB: mesh preview/collision data, not precise hole-fit authority.
- MJCF: MuJoCo simulation scene/model.
- URDF/Xacro: robot description; conversion to MJCF needs validation.
- SLDPRT/SLDASM: request STEP export if no compatible SolidWorks installation is available.

Keep a local manifest with source URL, commit/tag, retrieval date, license, file hashes, conversion commands, units, and frame transforms. Never commit large vendor robot model binaries into this Skill repo.

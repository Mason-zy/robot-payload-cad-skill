# Reference reconstruction and standalone mechanisms

## Work from available evidence

Record the role of each reference. A drawing with a confirmed revision can establish dimensions and interfaces. Photos or concept renders can establish visible features and relative proportions. A report or related patent may establish a mechanism used in comparable equipment. Link related sources to the features they support and record which sources identify the exact product.

Recreate the requested part when the images lack a scale reference by putting provisional sizes and test geometry in editable parameters marked as assumptions. Keep unobserved fasteners, load limits, material, mass, and real mounting details unknown. If two references disagree, name the reference used for the overall appearance and explain the affected feature.

## Build and check the assembly

Set a datum on the part or its mating object. Model stationary parts, moving subassemblies, and removable fixtures separately. Define joint axes, limits, and intentional mating contacts in that frame. Derive pose variants from the same parameters.

Sample the assembly or operating path, including how a mating object reaches the jaws or cradle. Include intermediate joint angles and the path of any removed fixture. Check cross-body positive-volume overlap and clearance with B-Rep geometry where feasible. Report the sampled range and the permitted contacts. A checked endpoint establishes clearance at that endpoint.

For STEP variants, create independent instances of reused parts before assigning them to separate assembly parents. In build123d, `shape.moved(Location())` creates an independent placed instance. Shared objects can lose their assembly-tree entries when assigned to a second parent, even if the original in-memory geometry still appears complete. Reimport each export and compare with a baseline recorded from the source assembly before export. [STEP export check](../scripts/check_step_export.py)

## Run the native simulation

Build a standalone MJCF with the mechanism and its mating geometry. Model the carrier, workpiece, or guide only to the fidelity required by the test. State which degrees of freedom the test jig constrains. Use the same datums and range of motion as the CAD, and convert dimensions to metres at the scene boundary.

Create collision shapes that preserve openings and concave gaps using convex segments or appropriate primitives. Keep detailed meshes for display. Define expected contacts and check other contact pairs for unintended collisions.

Provide a runnable control or playback sequence when the requested action is absent from the MJCF. Record initial state, commands, timestep, checkpoints, and contact outcomes. A pose replay and a time-integrated control test establish different evidence. Label assumed inertia, held axes, and ideal locks as test conditions.

For a sequence involving locking followed by detachment, verify that closure is reached before release. If retained support is part of the claim, remove simulated carrier support and check that the required contacts persist at the specified endpoint. State any remaining constraints and the simulated duration.

Ship the scene with its referenced assets, parameters, and any required driver. Compile the delivered scene from its output directory so a missing or incorrectly placed dependency is caught before handoff. Review the important transitions in visual previews and confirm that small status markers are legible. [Viewer handoff](visualization.md)

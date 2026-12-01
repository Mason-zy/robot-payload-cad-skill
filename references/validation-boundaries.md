# Validation boundaries and acceptance

## Static geometry

A static fit check requires:
- the correct robot CAD revision
- the correct payload/device geometry
- verified mounting frame and transforms
- explicit fastener/interface data
- defined keep-out geometry and clearance threshold

A STEP model can prove geometric overlap/non-overlap for the supplied shapes. It cannot prove thread engagement, material strength, vibration resistance, or actual fit on a different hardware revision.

## Dynamic simulation

Distinguish:
- initial pose contact check
- sampled kinematic pose scan
- controller-in-the-loop dynamic simulation

Record model, timestep, trajectory/controller, initial state, collision filtering, contact pair, distance, and run duration. MuJoCo mesh collision uses convex collision geometry; create convex proxies or decomposition for concave shapes.

## Manufacturing

Check slicer preview, build volume, orientation, overhangs, walls, hole allowances, support access, material suitability, and expected layer anisotropy. Values must be tied to the selected printer/material/process.

## Status vocabulary

- PASS: the specified deterministic check ran and passed.
- FAIL: it ran and failed.
- BLOCKED: required input/model/tool unavailable.
- NOT RUN: not executed.
- APPROXIMATE: ran with stated simplifications or assumptions.

No automated result is a substitute for physical trial-fit and engineering sign-off.

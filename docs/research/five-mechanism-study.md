# Five-mechanism pilot

This completed pilot evaluated five mechanisms in Blender. It produced private text prototypes, simple RGB prototypes, realistic scenes, and scenes with added background clutter. It tested answer flips and the removal of image 3 as diagnostics. The geometry checks below use the pilot's programmatic labels. See the [current authoring workflow](../architecture/authoring.md) for the Lean and release requirements.

## Results and review

| Case | Base | Twin | Evidence visible in the original images | Added distractors |
| --- | --- | --- | --- | --- |
| Laundry cupboard sweep | B, hits | A, opens | The barrel hinge and door span set the swept area. The final floor view distinguishes the near hamper from the one beyond that area. The exact check finds a collision near 46 degrees despite clear endpoint poses. | Towels, detergent, floor mat and a small wash tub. The question names the lidded wicker hamper. |
| Covered equipment cart | A, left | B, right | The tray latch fixes the meter's corner in the open tray. The next shot relates the latch to the push handle. The last shot locates that handle relative to the workshop doorway after the turn. | Stool, parcel, toolbox and workshop runner. |
| Pantry support contact | A, one | B, two | The teapot identifies the board. The low view shows the left stack touching and distinguishes the right gap from the spacer that closes it. The board is supported by the wall bracket in both worlds. | Tea tins, folded cloth, floor basket and paper bag. |
| Storage bin under a workbench | A, fits | B, does not fit | The handle fixes the bin orientation. Shared square floor joints support the scale comparison. The low side view reveals the stop and the usable depth. The programmed depth margins are +0.23 m and −0.16 m. | Tool case, cans, offcuts outside the bay and a kneeling mat. |
| Cable continuity under a desk | A, left plug | B, right plug | The lamp cord enters the left grommet and the plug photo fixes the endpoint order. The under-desk view shows the two straight runs or the crossing with the cords at different depths. | Notebook, pencil case, pen cup and a paper box. |

Removing image 3 leaves both authored worlds feasible for all five groups. The 15 rendered pairs passed the geometric label, decisive-image change and retained-image checks. The maximum retained per-channel difference was one level in the prototype and realistic stages. All retained dressed pairs were pixel-identical in RGB. The programmatic labels use the authored geometry. The picture-based rationale was checked by the author against the rendered originals.

Camera review caught a stop visible in a retained workbench image, ambiguous cable entry paths, and a cart oracle view that hid the meter. Revising those viewpoints improved the checks. The private sweep image shows an attempted intermediate pose. The continuous clearance calculation determines whether the door can reach it.

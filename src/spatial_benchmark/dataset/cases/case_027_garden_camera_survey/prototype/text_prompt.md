# Candidate 027 · Community garden camera survey

A community garden is selecting a fixed camera mount for a recording of a rectangular sowing bed. Two view-through hatches expose its complementary rim silhouettes. Shared survey coordinates join the silhouettes into a footprint. Two other views show the candidate mount centers and the gaps in the opaque permanent trellis. The question compares the width and position of the ray bundle from each mount with each opening.

## Public question

The terracotta rim in Images 1 and 2 is the same horizontal rectangular rim, with sides parallel to the paving axes. These two square-on survey elevations show it through temporary windbreak hatches. The numbered coordinate marks indicate the same paving grid throughout, with one metre from one integer mark to the next on either axis.

Image 3 shows four possible camera mounting points. Put a tiny marker 5 cm directly above each outer corner. Put the lens directly above the gold center of a mount, level with the four markers. After the temporary windbreaks come away, the opaque permanent trellis in Image 4 is the only obstruction. It stands over line Y0, stays within 10 cm of that line on either side, and its two open bays run straight through it at marker height.

From which mounts can the camera see all four markers through a single open bay? Select all that apply. One or more may be correct.

- A. Mount A
- B. Mount B
- C. Mount C
- D. Mount D

## Visible inputs and geometry

| Image | Necessary clue | Capture design |
| --- | --- | --- |
| 1 | Both outer ends of the east span. | A level rectified elevation looking north from the interior strip in front of the sowing bed. The windbreak's fixed south hatch spans every tested east endpoint at rim height. Its opaque lips crop the plan surface. The camera's rays are parallel to Y, so the unknown distance behind the windbreak does not change the measured X endpoints. The fixed numbered X tags below the hatch establish offset and scale. |
| 2 | Both outer ends of the north span. | A level rectified elevation looking west through the east windbreak hatch. Its opaque lips perform the same role along X. The numbered Y tags define the common coordinate frame. Orthogonal capture records the complete north silhouette, including both ends, while collapsing the unsupported X information. |
| 3 | Labeled mount center positions in both coordinates. | A level overhead chart of the exterior path, cropped entirely south of the trellis. The visible Y−1 through Y−5 marks register the unseen Y0 line without showing the openings. The labeled metal circles and gold caps locate all four lens positions without giving their answers. |
| 4 | Both fixed openings and their registration. | An elevation from the narrow strip outside the trellis but in front of all four mounts. Photograph with the temporary hatches closed so the fixed windbreak conceals the bed through the openings. The outer jamb dimensions are visible near the X survey tiles. The straight, constant-X clear aperture at both depth faces follows from the public premise and is checked on the modeled meshes. |

The camera geometry certificate will check that all four selected rim endpoints are visible in the appropriate hatch image and that all candidate rays remain within the intended height regime. In the production comparison, inspect negative evidence with actual frusta and occluder meshes and verify whether the known survey registration tolerances encompass the retained appearance differences. Choose the strongest viewpoint that preserves the roles. The four-image minimum is scoped to this eligible source pool and the documented controls.

## Source-only solution

1. Use the first and second elevations to read two different intervals from physical survey marks. A single view gives no reliable bound on the position of the rim on the axis parallel to that view's sightline. The horizontal rim premise, its rectangular shape, and the common datum make the two intervals a registered set of four corners.
2. Place each lens center and the two jamb pairs in the same plan using Images 3 and 4. The elevations preserve their metric cross-axis coordinate. No heights need to be inferred because the query fixes the optical centers at rim height.
3. Trace each corner toward a mount. Test both faces of the screen slab for a common opening. Between its depth faces a ray is straight, so staying inside both open intervals admits it through the whole slab. The trapezoid of sightlines containing the entire rim also remains clear at any section when all four corners pass one opening. The wording does not ask about the camera sensor's finite optical field of view.
4. A clips the left jamb of the first bay, D clips the right jamb of the second, and C's corners project on both sides of the inner pier and require different openings. Every center ray alone clears some opening. Only B puts all four corner rays inside a single opening.

The nominal physical screen has front and back faces at Y=−60 and Y=+60 mm. The source intervals use the full public slab envelope of ±100 mm. The digital proxy provides the calibration anchors with ±1 px uncertainty and the profiles, mount centers and jamb edges with ±3 px uncertainty. B clears every face by at least 221 mm over those intervals. A, C and D have center-plane exclusion margins of at least 209, 157 and 148 mm respectively for their best competing openings.

## Paired omission candidates

| Omitted image | Changed feasible world | Full aperture answer | Decoded RGB on retained roles |
| --- | --- | --- | --- |
| 1 | The entire same-width bed shifts east while retaining its north span. | C | Exact for all three. |
| 2 | The bed occupies a deeper, shorter north span while retaining its east span. | B, C | Exact for all three. |
| 3 | B's mount moves further west and D's moves closer to the inner footprint. | D | Exact for all three. |
| 4 | The first opening widens west and the second tightens. | A, B | Exact for all three. |

The removed views change 44,077, 35,776, 16,724 and 80,921 pixels respectively in the proxy. Each individual omission permits a different answer under a defined geometry and the same wording. Each alternate has checked source separation with the complete alternate image set. Within the 12 proxy pairs, every retained view is pixel-identical. For native Blender comparisons, report genuine photometric or perspective residuals from the staged photo sets and verify their support impact before making a minimum-packet claim. The source bands and per-option signs are recorded in the local `geometry-and-rgb.json`.

## Physics, visual dressing and Lean plan

The proposed production arrangement is a single public garden block with an outside walkway, a fixed trellis and an inside sowing area. All render photos use an orthographic camera whose axis matches the recorded survey view, with the visible tags in the same physical frame as the bed, lens mounts and trellis. Use actual open hatches with opaque frames in the first two photos. Open one hatch while the other stays closed. Put the source camera for Image 4 within the outer strip between the mounts and trellis, and use the closed hatches backed by a fixed garden screen. The plain backgrounds through the apertures contain no target corner or cross-axis depth cue. Use focal-height and field checks to catch unintended overlap. Height-clearance and site-occupancy premises are separately stated in the prompt. Add subdued planter barrels, rolled hose, ornamental foliage and bench props after review, clear of all tested ray bundles, hatch marker silhouettes and survey features.

Serialize millimetre coordinates, physical aperture faces, camera witness samples, and original-image interval annotations in one scene JSON. For corner (p) from camera (c) at screen section (f), the crossing X coordinate is (((p_y-f)c_x+(f-c_y)p_x)/(p_y-c_y)). The denominator is strictly positive. Cross-multiply each side against a numeric jamb bound. The resulting polynomial is affine in each uncertain coordinate separately. Rational box-vertex evaluation gives inequalities across the entire independent uncertainty box. Reject each losing option with a specific counterexample corner at Y0 for every gap, and check both slab faces for every winning corner. Emit a per-option exact-world proposition and per-option source proposition, total checked set, camera contracts and omission worlds. Exact-world checks remain distinct from the assumptions supporting raw-photo source sufficiency.

Tag catalog 09, complementary silhouettes × intersect registered profile constraints. The recovered intermediate state is the bounded rectangular footprint. The query is simultaneous direct visibility of four corners through one physical bay. Suggested layout score 2 for linking the adjacent garden and walkway frames across the trellis datum, and query score 3 for combining two independent profile measurements with complete simultaneous sightline checks. The provisional target is medium, multiple-select. The shortest reviewed solution requires four original views.

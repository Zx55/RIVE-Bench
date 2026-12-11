# Source-validity repairs to the 300-item benchmark

The audit at commit `173b7e0` reviewed 300 frozen public packets against their exact RGB inputs, essential solution steps, and Lean statements. All 300 archived certificates replayed. The source review found missing geometric premises and several cases whose answer changed under defensible readings of the original measurements. The repaired board replaces 25 packets, keeps the same public identifiers, and contains 1,406 images. It is a new input version. Scoring receipts from the earlier board apply to their original manifest hashes. The active release includes the exact-version direct receipt index. Earlier authoring artifacts are indexed by the local archive manifest. 300-item audit (`work_dirs/runs/benchmark-300-review/report.md`) · Repaired board (`work_dirs/runs/final-300/board.json`) · Direct receipt index (`work_dirs/runs/final-300/direct-scores.json`) · Local archive (`work_dirs/archive-location.json`)

## Source and proof repairs

| Public cases | Repair and verification |
| --- | --- |
| 181, 183, 188, 220 | Use flush endpoints for answer-bearing optical boundaries. The earlier segment geometry extended each painted end by half the strip width. The revised two-lamp configuration separates the alternate shadows and improves the lamp-height calibration. The two-mask receiver case enlarges the aperture and image-reading margins. The shutter and shared-shadow cases align their physical lips and strips with the decoded rulers. |
| 190 | Re-space the bars and flush the finite mirror and bar ends. The base key remains BC. The paired eye move now yields C. |
| 197 | Ask about tag centers, re-space the shutter openings and verify both faces of each slab over the full stroke. Distinct slot pairs are separated by opaque slats. A has two visibility windows and D has three in the public scene. The alternate changes the key to D. |
| 212 | Restrict the question to the entire horizontal span shown in the eye-height plan. Both label ends must project inside the silver segment. |
| 221 | Make the stop detents and collar centers explicitly indexed on the marked ticks. This establishes the premise for testing exact alignment. |
| 235 | Show the installed hinge line in the support coordinates and extract its signed position from the photo. Calculate torque from the perpendicular workpiece distance to that line. |
| 126, 161, 218, 277 | Add the return-rail scale, specify line-of-sight scope, name detector-channel axes, and state the chronology of the image pairs, respectively. The ordered RGB hashes stay the same. |
| 253–260 | Name scene fixtures I–IV across the images, options and solution. Keep the verified mapping to A–D choice positions. |

The revised base and paired packets each have four Lean option theorems, with independent replay from the checked scene and selected originals. A separate source audit propagated the captured measurement intervals for 181, 183, 188, 190, 197, 212, and 220 and recovered the Lean verdict for every option in both scenes. The same independent margin check passes for 151, 157, 177, and 235. The interval propagation remains part of the source audit for these cases. The 289 certificate also carries its signed source bounds into Lean. Optical intervals (`work_dirs/runs/benchmark-300-corrections/rgb-interval-audit.json`) · Mechanical intervals (`work_dirs/runs/benchmark-300-corrections/mechanical-rgb-interval-audit.json`) · Per-packet kernel receipts (`work_dirs/runs/benchmark-300-corrections/acceptance.json`)

## Hardening with visible margins

| Case | Bypassed check | Shortcut result | Revised key |
| --- | --- | --- | --- |
| 151 | Use both fitted cable spans and the fixed terminal route. A passes by one pitch, and B is one pitch short. | BCD if only the shortest cable is rejected | ACD |
| 157 | Carry the whole clip through the signed rear guide after front-gate clearance. B hits the rear lip by one pitch, and D clears by one pitch. | BD from the front gate alone | D |
| 177 | Apply the take-over clutch and keep teal travel continuous across the change of ratio. A and D have two pitches of order separation in opposite directions. | AD using the initial ratio for the whole motion | D |
| 289 | Check both signed guide limits at the continuous maximum of the rotating silhouette. The widest guide A fails at its near edge. | A by choosing the widest guide; ABCD by checking stop poses alone | BD |

Cases 157 and 177 each add one source photograph. They establish the independently fitted rear guide and the transfer clutch, respectively. The existing supplementary views remain part of their public packets. The revised profiles and question types are tied to the new manifests. The audit has pending metrology and optional hardening candidates. Case 106 remains a measurement-sensitivity watch. The solution notes for 052 and 067 document their present proof scope. Original audit and remaining candidates (`work_dirs/runs/benchmark-300-review/report.md`)

## Matched retest of the 25 revised items

Both models received the same tool-free boxed protocol as in the original evaluation. The comparison joins exact manifest, prompt, and response receipts. It covers only the 25 changed public packets. The Qwen request for 220 reached its 32,768-token context limit and accounts for the one incomplete revised response. Changed-only board (`work_dirs/runs/benchmark-300-corrections/changed-only-board.json`) · Paired item results (`work_dirs/runs/benchmark-300-corrections/retest-boxed/paired.md`)

| Model | Original correct | Revised correct | Wrong to correct | Correct to wrong |
| --- | ---: | ---: | ---: | ---: |
| Qwen3.8-27B | 3/25 | 3/25 | 3 | 3 |
| GPT-5.6 Sol Medium | 12/25 | 15/25 | 6 | 3 |

On the four hardened packets, Qwen moves from 3/4 to 0/4 and Sol remains at 4/4. Sol's visible solutions apply the newly necessary checks in all four cases. Qwen finds the interior maximum correctly in 289 but admits the widest guide after skipping its limiting signed edge. In 157 it uses the added rear view to reject B and misses A's front-height constraint. These are observed behaviors on the changed packets. Four trajectory comparisons (`work_dirs/runs/benchmark-300-corrections/retest-boxed/shortcut-review.md`)

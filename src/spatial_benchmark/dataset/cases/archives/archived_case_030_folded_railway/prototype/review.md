# Fold-down model railway review

The released question asks which named pair would have a continuous rail route after both installed leaves are lowered. It states the 50 mm ruler pitch, the strict 12 mm lateral alignment criterion, and the turn limit below 10°. The nominal answer is **D**, station and goods yard. The archived twin reroutes the west engine-shed track and gives **C** without moving the east leaf or the named approaches.

## Public evidence

| Position | Role | Evidence |
| --- | --- | --- |
| 1 | Low overview | Names the four buildings and shows the continuous fixed approach to each hinge. The two attached leaves rise above the camera, so their curves near the free edges remain hidden. |
| 2 | West installed leaf | Shows the two rail paths, the free caps, a 50 mm tip ruler with a turquoise center mark, paired brass fasteners in either trim and the hinge hardware against the fixed table. |
| 3 | Loose spare leaf | Shows a single straight track by the ochre trim on the separate workbench. It resembles a continuation for the engine shed and mill. |
| 4 | East installed leaf | Shows the opposite hinge, matching 50 mm scale and both free-edge tangents in the mirrored turquoise–ochre layout. |

The core uses positions 1, 2 and 4. The supplemental photo remains in the full packet. The lowered overhead state is private. The native rendering is CPU Cycles. Export strips PNG metadata while retaining the exact decoded RGB.

## Geometric model

The rail heads lie on two equal bridge leaves hinged on opposite outside edges. Lowering preserves the ochre-to-turquoise coordinate. The local hinge-to-tip direction on the west leaf points east after lowering. The local hinge-to-tip direction on the east leaf points west. The joining tangent therefore uses the east local slope with the opposite sign. The station and goods-yard tips are angled in their original photos and both carry slope +0.24 when the lowered route is read eastward.

The paired caps are compared at the shared join plane across a 1 mm expansion seam. An observed lateral center discrepancy under the conservative 12 mm cutoff guarantees overlap of the corresponding 14 mm steel heads throughout the accepted angle envelope. Both hinge axles lie at rail-head height. Slight underside relief keeps the timber and rail ends behind the join plane during the fold. In the flat meshes each fixed approach reaches its paired rail at hinge height. Support and clutter bounds clear the relevant approaches or bridge span.

| Pair | Nominal lateral gap | Nominal turn | Verdict |
| --- | ---: | ---: | --- |
| A. Engine shed and mill | 0 mm | 44.58° | Fails the turn condition. |
| B. Station and mill | 510 mm | 36.28° | Misses the join laterally. |
| C. Engine shed and goods yard | 510 mm | 8.31° | Misses the join laterally. |
| D. Station and goods yard | 0 mm | 0° | Aligns and joins smoothly. |

The source check reads the lateral scale from the outer ruler marks and registers the origin at the rail heads using four visible trim fasteners. The renderer checks the rulers' fixed pitch and their clearance below the rails in both poses. Independent ±3-pixel intervals on the native 3150-pixel leaf images cover the readouts, including the cap center extrapolated 0.5 mm to the join plane. The base passing pair's lateral gap is at most 10 mm, leaving 2 mm below the public limit. The other fully aligned pair fails the turn. The cross-pairs miss the lateral limit by at least 488 mm. Re-reading the base leaf views at 768 pixels with ±1-pixel allowances preserves all four verdicts and leaves 1 mm below the lateral limit. At ±4 native pixels the base passing margin reaches the lateral boundary. The 10° test uses the inner and outer tangent bounds 0.176 and 0.177.

## View necessity

| Omitted role | Possible same-scene change | Alternate answer |
| --- | --- | --- |
| Low overview | Swap the station and engine-shed models on the same fixed tracks. Both hinge photos and the spare keep the same visible geometry. | C. Engine shed and goods yard |
| West installed leaf | Divert the shed’s west track to the correct heading at +210 mm and move the station route outboard. The already visible hinge approaches remain in place. | C. Engine shed and goods yard |
| East installed leaf | Divert the mill’s east track to the correct opposite heading at +210 mm and move the goods yard route outboard. The already visible hinge approaches remain in place. | B. Station and mill |

All three alternatives were rendered with the same cameras and retain the spare crop. The answer changes in each omission. Across retained photos the 99.9th percentile of per-pixel differences is at most 2/255. The spare remains at most 1/255 in each alternative. A first draft had vertical terminals on the correct pair. The final curves remove that one-view shortcut by giving both correct ends nonzero local slopes.

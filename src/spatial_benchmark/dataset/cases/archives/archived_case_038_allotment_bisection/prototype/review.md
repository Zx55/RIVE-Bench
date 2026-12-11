# Allotment area division review

The released question asks which bed would be split most evenly in plan by a straight line between two brass pins. **C**, Herbs, is the base answer. The archived twin moves only the south pin and gives **A**, Beans.

## Photographic evidence

| Position | Role | Evidence |
| --- | --- | --- |
| 1 | Onions tile | The ceramic center lies on the cut line and between the outer edges of the surrounding rectangle. The missing corner is mostly outside this crop. |
| 2 | South gate | One brass pin with its matching pair of warm, white-centered courtyard index squares. |
| 3 | Complete bed plan | All four soil outlines and names, the L-shaped notch, and both pairs of fixed paving indices. |
| 4 | North gate | The other brass pin with the corresponding blue index pair and fixed light and dark paving edges. |

The full packet opens with the supplemental Onions detail. The primary source set uses positions 2, 3 and 4. Both pin centers fall beyond the crop of the plan. The completed cut-line overlay is private.

## Area and source checks

The cameras all face vertically down. The observed paving fiducials register both pin coordinates and every inside edge to a common orthogonal plan. Marks have an independent uncertainty of ±1.10 pixels. The two pin centers determine an affine line. For a rectangle crossed between its two horizontal edges, its signed area difference is its height times the sum of the endpoint offsets from its horizontal midpoint. The Onions shape is the outer rectangle with a rectangular corner removed. The signed cut for that corner is subtracted before taking the absolute difference. The normalized imbalance divides the absolute difference by the full area of the actual bed.

Lean propagates measured interval bounds through both line evaluations, all products and the signed rectangle subtraction. Each rectangle has a valid clipping branch throughout the source uncertainty. Both exact worlds use positive full areas and a common positive pin separation. The conditional comparisons include the denominator bounds on both beds. An independent polygon-clipping calculation agrees with the affine areas in the base and all three controls.

| Bed | Nominal section areas | Source interval for normalized imbalance |
| --- | --- | ---: |
| A. Beans | 32.222% and 67.778% | 28.55–43.60% |
| B. Onions | 63.017% and 36.983% | 16.35–37.87% |
| C. Herbs | 47.000% and 53.000% | 1.73–11.10% |
| D. Peas | 72.222% and 27.778% | 36.75–53.34% |

The closest source comparison leaves at least 5.25 percentage points between the certified ranges. In the archived twin the minimum source separation is 2.69 points. The raised bed edging and nearby potted plants leave each inside boundary visible in the plan.

## Omission controls

| Missing primary photo | Compatible completion | Alternate answer |
| --- | --- | --- |
| South pin | Move only that pin east within the threshold. The closest split is 50/50, followed by 55.889/44.111. | A. Beans |
| Bed plan | Swap Herbs and Peas on the unchanged planting polygons. | D. Peas |
| North pin | Move only that pin west within the threshold. The closest split is 50/50, followed by 54.243/45.757. | D. Peas |

The retained decoded images have at most one intensity level of change in any channel. The camera source hashes, independent clipping results and formal interval comparisons are bound to the exported packet.

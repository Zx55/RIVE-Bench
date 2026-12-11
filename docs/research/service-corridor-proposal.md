# Case 004 · Two Carts to the Freight Lift

The item asks which of two badge-identified carts can reach the freight lift through each of two branches. Both routes start in the stockroom, share the dispatch throat, pass through different rooms, and meet at the lift lobby. The copy-room branch crosses an offset side door and turns towards records. The kitchen branch crosses a narrower mandatory opening. The four options each describe a complete trip by one cart. [Case definition](../../src/spatial_benchmark/dataset/cases/case_005_service_corridor/case.py)

## Evidence across views

| View | Contribution |
| --- | --- |
| 1 | Bind the badges to the loop and T handles. |
| 2 | Match the handles in reverse view and measure the outer wheel spans. |
| 3 | Register the common throat and the two branch entrances. |
| 4 | Locate the copier, the first turn, and the transverse doorway. |
| 5 | Measure the compulsory kitchenette opening and identify the approach to the lobby. |
| 6 | Measure the onward copy-room opening into records. |
| 7 | Join both approaches in the same freight-lift lobby. |
| 8 | Connect the other side of the transverse doorway to the west turning area. |
| 9 | See both branch entrances and the turn off the dispatch throat. |
| 10 | Place an upper bound on both cart lengths using the parking bars. |
| 11 | Register the records exit and the west side of the lobby at shorter range. |
| 12 | Trace the floor between the kitchenette entrance and its narrow threshold. |

The private configuration uses 0.32 m and 0.64 m cart widths. The kitchenette opening is 0.48 m. The copy-room branch uses a 0.96 m transverse opening and a 0.86 m onward opening. The source photos use the common tile pitch as a visual scale. The badges swap in a private counterfactual while the scene geometry stays fixed.

## Frozen reference

The world check uses a path through the ordered apertures, a rectangular sweep for each translation, and an enclosing square for each in-place turn. The compulsory kitchen cut rules out the wider cart. A single scene JSON binds the exact world to the RGB-derived measurements and checked coverage of 47 sweeps across the three positive routes. Lean checks all four option verdicts, including the two copy-room turns, conditional on the recorded grid correspondences and the visual clearance review. [Case review](../../src/spatial_benchmark/dataset/cases/case_005_service_corridor/prototype/review.md) · [Usage](../usage/README.md#service-corridor-prototype)

The reviewed floor in Images 4 and 8 contains a 1.344 m clear square at each turn after propagating the grout-point uncertainty. The wheel and parking-bar upper bounds require at most a 1.342 m square for the wider cart. The 2 mm residual is between conservative source bounds. The exact simulated wide-cart route has at least 109 mm of clearance over its sweeps. [Reviewed source derivation](../../src/spatial_benchmark/dataset/cases/case_005_service_corridor/solution.md)

The sole primary export uses the twelve original images listed above, in order. The private review tests subsets of the registered evidence, including a fresh repartition attempt without Image 3. Removing Image 1 leaves pixel-identical originals in two checked worlds with different answers. The other omissions lose a measured bound or a required segment from the reviewed coverage. Minimality applies to the registered evidence within this camera pool. The frozen originals, scene, and proof are retained as case 004. [Artifacts](../usage/README.md#retained-benchmark-artifacts)

The reference scores 4 for layout complexity and 5 for query complexity. Registering the two branches, their offset doors, and their return to the same lobby gives the layout score. Carrying both cart envelopes through the continuous routes gives the query score.

The model responses to the frozen item are part of the [45-item boxed evaluation](pilot-100.md#final-boxed-answer-evaluation-for-the-45-item-checkpoint).

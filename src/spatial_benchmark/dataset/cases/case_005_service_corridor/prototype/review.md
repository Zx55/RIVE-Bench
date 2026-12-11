# Case 004 · Two Carts to the Freight Lift

## Route reconstruction

The camera pool covers the stockroom, dispatch, kitchenette, copy room, records passage, utility passage, and shared freight-lift lobby. The first two views bind badge colour to the cart footprint. Views 4 and 8 show opposite sides of the transverse copy-room doorway and the turning floor. View 6 measures the onward opening into records. View 7 joins the approaches to the shared lift. Views 9–12 cover the dispatch floor, cart lengths, the west lobby approach, and the floor leading to the kitchen throat. The solver must evaluate each cart along each branch.

The authored motion witness crosses four openings through the kitchenette and five through the copy room, counting the shared dispatch throat. It checks every straight sweep and encloses each in-place turn in a conservative square. The base labels are A, B, and D. The yellow cart's smallest positive sweep gaps are 79 mm through the kitchenette and 175 mm through the copy room. The blue cart's copy-room witness has a 109 mm minimum gap. Its kitchenette route is cut by the 480 mm gate.

## Original-image checks

| Image | Measured span | Conservative interval in tiles |
| --- | --- | --- |
| 2 | Loop-handle cart wheel envelope | 0.974–1.257 |
| 2 | T-handle cart wheel envelope | 2.061–2.441 |
| 3 | Shared dispatch throat | 3.091–4.279 |
| 5 | Compulsory kitchenette opening | 1.443–1.734 |
| 6 | Onward copy-room opening | 2.607–3.122 |
| 10 | Parking bar spacing, an upper bound on both cart lengths | 3.319–3.742 |

Lean checks the four option verdicts in the exact scene. The source intervals put the wide cart at least 0.327 tiles above the kitchenette opening's upper bound. The two reviewed copy-room patches each enclose a 1.344 m square in scene units after accounting for the fitted floor-plane uncertainty. The wheel-span upper bound and parking-bar upper bound require a turn square of at most 1.342 m. Lean checks containment and carries the visually reviewed clear-to-cart-height premise to each turn. Complete positive route certificates also require the straight and turning sweeps to be joined through each registered doorway. Camera minimality is checked after those connections are supported.

The visible turn outlines span about five tiles on each side. The smaller checked squares are inset to accommodate image registration uncertainty. The 2 mm difference is the slack between those inset squares and the inflated worst-case cart envelope. The authored wider cart has a diagonal of about 1.12 m, and the exact continuous route has a minimum clearance of 109 mm.

The paired render audit passes in the greybox, furnished, and dressed stages. The badge swap changes only image 1. The retained RGB arrays match exactly when that view is omitted, and the two authored answer sets differ. The paired Lean witness records the ambiguity privately.

The raw RGB measurements supply width and length bounds. Clear polygons and matched doorways are visual premises. Each reviewed polygon is fitted against its original grout crossings, including their pixel uncertainty. Lean checks that the registered patches cover each complete sweep. The departing cart's starting footprint is vacated, and the other cart remains in place. [Evidence roles](../../../../../../docs/research/service-corridor-proposal.md#evidence-across-views)

The final packet and Lean checks are retained as case 004. [Artifact locations](../../../../../../docs/usage/README.md#retained-benchmark-artifacts)

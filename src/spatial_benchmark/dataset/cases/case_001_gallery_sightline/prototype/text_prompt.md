# Gallery sightline survey prototype

In an optical-art gallery, two identical front-facing display fixtures have opaque matching backs. A red rear clip identifies the disc under test. The solver must connect a rear floor fixture through three photographs of the staff return to place the marked disc in one of the two front bays. They then check for a direct constant-height ray from each floor marker through both opening banks.

| Original | Necessary visible feature |
| --- | --- |
| 1 | The four marked positions, first movement joint and tee-shaped west threshold grate |
| 2 | The nearest three apertures, their face depth and slab contacts, and adjacent floor joints |
| 3 | The farther three apertures, their face depth and slab contacts, and adjacent floor joints |
| 4 | Two repeated front disc assemblies and the terminal clear gallery |
| 5 | West threshold to west turn, with a transverse displacement of −18 tile rows |
| 6 | West turn to east turn, following the same transverse tile row |
| 7 | East turn to inner rear grate, reversing the west shift by +18 rows |
| 8 | Inner rear grate and the clipped disc, which sits one row beyond it |

The directed sequence of room and aperture observations closes a loop from the viewing room through the middle and display galleries, the rear bay, and the east, north, and west returns. The direct front-to-back observation admits two bay registrations eight rows apart. The staff return leaves one compatible registration. The orientation uses square floor joints and distinct shared grate geometry. Broad four-row inlays expose each long offset without inferring perspective distances from the apparent size of a remote fixture.

The physical gallery geometry comes from [layout.py](../layout.py). The text prototype uses one 0.50 m floor tile per stated unit. The two display faces sit on rows 5 and 13. The base accepts A and C. The paired return geometry selects the other bay and accepts B and D. The camera and relief trim preserve the distinction between the two physical aperture banks.

Layout difficulty is 5 because the solver resolves a true repeated-interface ambiguity through loop closure. Query difficulty is 3 because the reconstructed target goes into four independent two-bank sightline decisions. The eight-image count remains provisional until the final review accepts the minimal eligible pool.

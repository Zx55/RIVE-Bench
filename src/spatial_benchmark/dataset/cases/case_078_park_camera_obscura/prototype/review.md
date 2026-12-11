# Camera obscura source review

The three evidence views and the supplementary cart view are native Blender CPU Cycles originals. The two exterior charts are orthographic and include the same two colored rail members. The front roof edge is directly above the wall plate, and the paving joints provide a one-meter reference. Benches, paving texture, planters, and the visitor lighting are scene dressing.

## Evidence roles

| Packet position | Role | Evidence |
| --- | --- | --- |
| 1 | Core | The rear view of the translucent screen shows the single amber test spot and the inside edges of the green strips. The turquoise and copper vertical frame members locate the horizontal axis. |
| 2 | Supplementary | The amber head on casters has a similar tint but belongs to a separate movable fixture. |
| 3 | Core | A camera under the roof shows the fixed amber fixture with a square bolted footing and the shared rail and wall registration. |
| 4 | Core | From above the roof, the four colored candidate centers are visible against one-meter paving. The roof hides the fixed amber lamp. |

## Optical model and finite margins

The amber exposure is an emissive screen profile generated from the analytic intersection of the fixed lamp-to-aperture line with the real receiving plane. The other lamps are unlit in that image. The modeled optical hole is 8 mm in radius and the four candidate source disks are 45 mm in radius. The control with a farther amber fixture uses a 48.533 mm calibration radius so the visible amber exposure preserves the same radial profile. The finite screen spread is at most 40 mm for the pictured lamp depths. Native Blender rays check the hole and receiving plane independently for the center ray and all horizontal and vertical combinations of four peripheral aperture and lamp points, 25 per lamp in all four scenes.

The calibrated visual marks use the exact annotated depths in the paving grid. The source certificate allows 12 mm of variation in the measured horizontal lamp center, screen spot, and strip edges. The amber line constrains the wall position of the pinhole within 12 mm. Horizontal errors of the aperture and remaining lamp centers allow at most 24 mm of projected position change. The smallest nominal passing margin after the finite spot envelope alone is 102 mm.

## Alternate scenes

The other pinhole at (x=-0.350) m changes the amber exposure and yields A. Moving the fixed amber lamp to ((0.710,6.400)) m while placing the pinhole at (x=0.950) m preserves the exact amber exposure and yields B and D. Relocating the violet fixture changes only the high yard photograph and yields B and C.

Of nine held comparisons, 6 are pixel-identical. The others differ by at most 2 of 255 channel levels, with mean differences below 0.000035. The shifted amber control preserves the physical spot profile.

The final manifest SHA-256 is `99d9a11f83abc9aef73086a5758b3182b4e9a31ed262f63a6012b2122242e1e5`.

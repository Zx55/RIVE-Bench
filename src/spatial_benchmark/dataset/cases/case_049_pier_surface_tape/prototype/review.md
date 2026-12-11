# Pier surface tape prototype review

The five exact RGB originals are in `originals/`, ordered by `item.json`. The private contact sheet is `visual-contact.jpg`. `layout.json` defines the connected exposed surfaces, studs and inlays. `metrics.json` records all exact developments and five counterworlds. `source-intervals.json` records robustness over provisional metrology bounds, and `metric-plan.png` shows the two leading developed routes. The prototype uses direct orthographic rendering of the physical face textures and fixed flush hardware. All five RGB omission comparisons are in `controls/receipt.json`.

## Construction and camera roles

The 2.10 m wide, 0.45 m deep, 1.20 m high rectangular pier has a shared square course pitch of 150 mm. Its four sides meet at vertical seams, and its flat top connects all four. The pier sits on paving, which is excluded by the wording. Center marks and inlays are flush. The visible grout pattern is a shallow engraved datum, so the intended tape model uses flat intact faces and sharp, right-angle seams. Green straps with distinct square and round brass repairs wrap the two corners of the same left end face. The face ruler is a physical reference fixed to the front facade. Its center lies just left of the fourth column joint. Each crop includes enough of this ruler and the course grid to keep its elevation and horizontal register.

| Image | Visible evidence | Required inference |
| --- | --- | --- |
| 01 | Blue stud and low facade courses. The square repair is at the left corner. The repeated face ruler and fourth column joint are visible near the stud. | Locate the starting center in the shared face chart. |
| 02 | Red stud on the opposite wide facade. The round repair is at the right corner and the whole fourteen-unit width is visible. | Recover the red position with the horizontal sense reversed. |
| 03 | Whole short end face with both square and round repairs, the paving contact and the coping edge. | Register the two facades, establish the eight-unit top height and the three-unit depth. |
| 04 | Low inlays A and B with their complete interiors beside the same ruler. | Test the shortest route against both low patches in their registered positions. |
| 05 | Higher inlays C and D beside the same ruler. | Continue the already developed line across two different heights on the same surface. |

A and B lie on either side of the lower course ruler, so both are plausible immediately after leaving the blue stud. C and D require a horizontal drift on the top-going route. All options are on one face. A count of crossed faces establishes no option. The close-ups omit both studs, the top edge, and the other pair of patches. The long opposite-facade crop shows the red stud and the two side limits, with the top just beyond the crop. The short-face view witnesses the full height while the wide facades are edge-on and their marked interiors remain concealed.

## Metric derivation

Use the front facade coordinate `(x,z)` with `x` increasing away from the mended short end and `z` increasing upward from the paving. The measured prototype coordinates in 150 mm units are `W=14`, `D=3`, `H=8`, blue `(4,2.70)` and red `(8.5,5.40)`. The red stud appears around 5.5 units from the left edge in Image 2, which is the opposite side from the square repair on the front. The short side and repairs bind the physical horizontal sense of both. The signed inference `14−5.5=8.5` matters to the inlay verdict.

For the crown route, unfold the initial wall, top and rear wall into one plane. The vertical distance in this development is `5.30+3+2.60=10.90`, with horizontal shift `4.50`, so the straight-line length is about `11.793` units. For the best upright route, the left side develops a horizontal run `4+3+8.5=15.5` and a height gain `2.70`, so its length is about `15.733` units. The right-side route is longer again. All six remaining simple mixed developments have even larger planar chord lower bounds. The base winning margin is about 0.591 m to the actual second-best route, with no disputed vertex or seam tangencies. Even over the declared source intervals the gap stays above 0.51 m.

A shortest surface path can be taken straight within each rectangular face. A route that revisits one face can replace its intervening detour by a chord on that convex face. The five-face edge-adjacency graph gives nine simple schedules from the front to the back. Unfolding each schedule is isometric, so the Euclidean distance of its developed endpoints lower-bounds every route in that schedule even when the straight chord leaves a prescribed face. A shortest route cannot pivot through a convex outer corner, where the unfolded sectors leave less than a full turn. Travelling along an edge can be assigned to either incident face and cannot evade the same chord lower bounds. The winning crest line crosses both shared seams at interior positions and in order, which realizes its lower bound. Mixed developments in the prototype are expressly checked even though their lower bounds already separate them.

The front segment of the shortest path follows `x(z)=4+4.5(z−2.70)/10.90` until its top exit at `x≈6.188`. This line has an interior witness in each of A, C and D and remains entirely right of B over B's complete height band. The three witnesses have strict horizontal and vertical margins over the inlay edge pads. Treating the front segment as vertical through the blue stud hits A only. Using the red image's left-to-right coordinate without reversing the far facade gives A only as well. Wrapping the tape around the upright faces without checking the crest yields B. These competing geometric readings produce meaningful different output sets.

| Option | Base result | Decisive check |
| --- | --- | --- |
| A | True | At the low pad's mid-height, the developed line has reached roughly x=4.53 inside its boundaries. |
| B | False | Throughout this low pad's height range, the line remains beyond its right edge. The taller control realizes the valid left-side route through B. |
| C | True | Near the center of the second marked band, continuing drift takes the centerline to roughly x=5.17. |
| D | True | Near the upper band, the line passes around x=5.66 within D. |

The correct set is **A, C, D**.

## Omission controls and scope of the proof

| Omit | Feasible physical change | Answer |
| --- | --- | --- |
| 01 | Relocate the blue maintenance stud to x=4.93 on the same low course. Its whole marker remains below the two patch camera crops. | D |
| 02 | Relocate the red stud to x=5.5 at its original height. This is the physically feasible signed misregistration. | A |
| 03 | Add a matching squared upper stone section so H=11.5. Neither facade survey includes the crest. The true shortest route goes around the left. | B |
| 04 | Exchange labels A and B on the two low restoration patches, in their same visible positions. | B, C, D |
| 05 | Place the D inlay farther to the right at the same height. | A, C |

Each alternate keeps a feasible shortest route and at least one answer. All four retained observations are re-rendered and pixel-identical for every omission. The first two controls affect only a flush stud, the third alters the previously cropped height, and the final two affect only their respective close-up regions. No extra original is useful before this reasoning has been reviewed.

A production Lean certificate can work with exact rational developments. The finite adjacency and face charts enumerate the nine schedules. Every valid straight competitor length is at least its squared unfolded chord length. The chosen affine development yields a feasible positive sequence of seam intersections and a strictly smaller upper length bound than all other lower bounds. Arbitrary input intervals control the affine vector components and both squared lengths through signed interval arithmetic, including width, depth, height and all signed stud coordinates. For the four inlays use three interior witness levels and one whole-band exclusion. These become inequalities after multiplying by the known positive developed length. The baseline exact world witnesses consistency. The five explicitly rendered controls witness insufficiency of their reduced packets.

The most important remaining production risk is whether a rear-to-front sign mistake can be rejected from visible corner repairs while keeping the top and blue stud genuinely clipped out of the other source roles. Preserve the modeled sharp seams, complete inlay margins and the fixed ruler beside both detail views. Any realistic rounding should be visibly negligible and its possible shift should be bounded before release. The exact prototype has planar faces and sharp corners, and both route ranking and inlay crossing remain stable over the declared interval audit.

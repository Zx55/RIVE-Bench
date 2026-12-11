# Ceramic sign refit

An architectural salvage workbench holds four separated pieces of a glazed lettering panel. Each has the same footprint on its glazed face, while the ceramic backing has two projecting lips on one side and two shelved recesses on the other. The solver first identifies the relative order and orientation of the real pieces using the undersides and frame. The final judgment uses different surface geometry and asks which painted stripes span the restored face.

## Solver text

The four loose pieces fill the gap. Refit them glazed side up with the small top notches toward the red rail. Each buried lip must seat in its matching recess. Which lettered pairs would be joined by an unbroken painted stripe on the refitted face? Select all that apply. One or more may be correct.

| Option | Text |
| --- | --- |
| A | Pair A |
| B | Pair B |
| C | Pair C |
| D | Pair D |

## Original views

| Image | Physical observation | Why it matters |
| --- | --- | --- |
| 1 | Rear of the actual end frame with its red top rail and front-side end names | Fixes alignment and the two end-seat profiles. |
| 2 | Two loose pieces turned over around their upright axes | Shows the recessed shelves, projecting lips, top notches and asymmetric through-hole patterns on the first pair. |
| 3 | Other two loose pieces in the same rear inspection setup | Supplies the profiles and through-hole patterns of the second pair. |
| 4 | All four glazed faces in a shuffled order | Shows the painted curve ends and the same through-holes and notches. Lipped holder plates cover the backing perimeter. |
| 5 | Front of the end frame with a removable blank spacer in the gap | Shows A–D endpoints at fixed heights and the red top rail. The spacer covers the backing joint under the edge of the gap. |

The level of each rear view comes from the red rail and the same top notch. The square through-hole is off center and goes from the left in the glazed view to the right in the rear view. It excludes a simple in-plane turn after the top is aligned. The round through-hole is separately positioned for each piece. Pairing its displacement from the square after x is reversed identifies each piece. The marker holes are actual holes through both layers. The short return walls and recovered pale floor of a female shelf distinguish it from both paint and a complete cutout.

## Source derivation

Number the four visible possible stations from the bottom. The paired station sets are 1+3, 2+4, 1+4 and 2+3. For the private chart call those alpha, beta, gamma and delta. In the front frame, the four loose pieces have left recesses and right projecting lips in the pairs P alpha→beta, Q beta→gamma, R gamma→delta and S delta→alpha. Front-up orientation and the redirected top rail fix which side of a piece faces which neighbor. Both frame ends carry the alpha pattern. The left anchor admits P, whose lips require Q, then R and S. The right anchor accepts S. The strip edges can now be compared in that assembled order.

| Option | Across the five joins from left to right | Verdict | Prototype guard |
| --- | --- | --- | --- |
| A | 22, 22, 0, 0, 0 mm center gaps | Broken at the left end and first interior seam | 5 mm separation |
| B | 0, 0, 0, 0, 0 mm | Continuous from the two fixed letters through all loose pieces | 7 mm overlap |
| C | 22, 22, 0, 0, 0 mm center gaps | Broken at the left end and first interior seam | 5 mm separation |
| D | 0, 0, 0, 0, 0 mm | Continuous from the two fixed letters through all loose pieces | 7 mm overlap |

All four front silhouettes accept every permutation in the gap. Exhaustively checking paint connectivity over the 24 permutations gives a unique most-connected order QRSP, with A, B and C continuous. All *interior* backing joints also seat perfectly in that cyclic shift. Both photographed end fittings reject it. In particular, the left anchor puts alpha lips against the beta recesses of Q. The visible decoration thus favors a different answer if a solver maximizes apparent visual continuity or skips the fixture check.

## Physical dimensions and decision margins

Each loose glazed face is 148 by 286 mm. The removed pieces fill a 592 mm interval between 63 mm fixed end faces. All five joints close at the planar glazed seam, with no body material between their corresponding painted edge traces. The rigid datum rail and lower ledge hold the common height. The matching parts slide into one another along the rail with the right end shoe unfastened, then the removable shoe slides in and clamps at its surveyed position. This provides an actual assembly path for lips projecting below the glazed layer. The front capture holders admit the fragments from the rear and cover all exposed backing beyond their identical 148 mm fronts. The separate spacer in the frame front survey is screwed only into the observation rails. It lifts out before installation and cannot reveal the current seat profile.

The underside backing is 11 mm deep and the glazed body above it is 8 mm. Each lip extends 13 mm and is 17 mm wide. A corresponding shelf has 16 mm depth and 23 mm width. It provides 3 mm clearance at the tip and both flanks, with broad registered body support beyond the key. The nearest wrong-level shelf lies 32 mm away from the lip edge even before the solid backing surrounding it is considered. The end fittings and fragments share these dimensions. The old front faces may have intentionally interrupted ornament. No step assumes the original artwork maximizes the number of intact rows.

The ideal stripe width is 12 mm. Its edge center occupies one of two visible levels 22 mm apart within each lettered track. Simultaneous independent center error of 1.8 mm and half-width error of 0.7 mm leave at least 7 mm of overlap at a matched seam and at least 5 mm of separation at a mismatched seam. Adjacent tracks have at least 12 mm edge separation even if both center bands, both width bands and both interior excursions are adverse. The guarded consequences therefore apply to the actual painted region, including its full transverse width and every seam on the selected strip. There is no path via a neighboring lettered track.

## Answer-changing omissions

| View withheld | Feasible alternative behind the retained originals | Refit | Answer |
| --- | --- | --- | --- |
| 1 | The frame end seat pair has beta backing cutouts on the same fixed glazed pieces. The front spacer still hides the ends. | QRSP | A, B, C |
| 2 | P and Q trade both backing profiles with the same overlying glaze, holes and top notch. | QPRS | A |
| 3 | R and S trade both backing profiles with the same overlying glaze, holes and top notch. | PQSR | D |
| 4 | The D stripe on R runs into the other visible level on its right edge. The underlying body and the other three stripes stay fixed. | PQRS | B |
| 5 | The right-hand B endpoint on the fixed glazed face is painted at the other level. Its backing profile stays fixed. | PQRS | D |

Every variant lies in the same family of positive-width solid shelves and lips and possesses one complete refit. The visual alternatives were all rendered independently. In each comparison the altered observation changes and all four retained originals have identical decoded RGB arrays.

## Production proof plan

Build the actual rectangular ceramic bodies, notch and two through-holes, positive-depth lips and shelved pockets, and opaque holders in a common CPU-rendered geometry. Before release, measure the mouth wall against the exposed floor and confirm recoverable stations in both returned camera frames. Measure the asymmetric through-hole coordinates and signed top so front-to-rear matching is unique at the chosen size. Rectify each front image from untampered rectangular body edges and the top datum, then bound both endpoint centers and stripe widths at every join using actual RGB. Check that the joints can close while the right shoe is released, that the frame and holder mask behavior follows physical occlusion, and that no other observation exposes a changed pocket or stripe.

For Lean, check one compatible front-up order in the 24 permutations and derive verdicts from interval overlap and noncrossing track constraints. Use finite positive-margin profile classes whose source bounds establish compatible or incompatible lip stations, with independent paint endpoint bands. Each negative option needs one necessarily disjoint seam. Each positive option needs necessarily overlapping intervals at every seam and the distinct-row separation guards. Repeat the geometry and source statements for all five feasible omission worlds so their outcomes remain valid under source uncertainty. Leave the private registration chart, answer, bounds and controls outside the original-only packet.

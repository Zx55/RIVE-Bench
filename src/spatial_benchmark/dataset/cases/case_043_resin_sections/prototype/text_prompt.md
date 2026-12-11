# Resin billet sections

Provisional source package `case_043_resin_sections`. The five originals show a resin coupon block under the opaque jacket of a machining setup. Four small ports in each of three faces expose the color of the resin at different heights. The top layout plate carries four proposed rectangular cut-face samples. A brass datum on the remaining face specifies one common saw elevation. All five images describe one stationary setup.

The solver has to recover two oblique planar interfaces from color inequalities at three spatially separated port rows, align them to the top layout, and reason about the connected component of the middle material inside each outlined rectangle. All four rectangles contain blue resin and admit a blue segment. A and C each miss an entire short edge for different material reasons. One horizontal and one vertical rectangle pass, and length order reverses between the orientation pairs.

## Public wording

The resin block fills its jacket. The ports show the resin behind them. The blue middle layer meets the other two colors along flat seams. Make a level cut at the tip of the brass pointer and project the four outlined rectangles straight down onto the cut face. Inside which rectangles would a continuous blue region reach both short sides? Select all that apply. One or more may be correct.

| Option | Text |
| --- | --- |
| A | Rectangle A |
| B | Rectangle B |
| C | Rectangle C |
| D | Rectangle D |

## Difference from the board

Reviewed the question in each of the 40 baseline records and added 041–043. Baseline 006 checks an inferred center of mass against support lines. Baseline 026 measures one ramp plane and follows its steepest descent to a boundary. Baseline 031 uses recess depth to recover a core midpoint and baseline 032 uses liquid displacement to recover a stone dimension. The new item recovers two material interfaces jointly from discrete categorical probes and applies their half-plane intersection to four local spanning-region predicates. Expanded 041 recovers sphere correspondence through parallel-beam projections and checks a swept gauge, 042 transports cube orientation through mechanical turns, and 043 tests hoop topology. The catalog's closest abstract mechanism is 013, which intersects two visible roof planes to infer their ridge. Here the separated internal planes never meet in the block. The certificate uses clipped area continuity at a horizontal level.

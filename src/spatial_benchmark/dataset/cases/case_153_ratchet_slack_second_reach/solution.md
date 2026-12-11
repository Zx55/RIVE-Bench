# Source-only solution · Backlash and first reach of a lug

**Answer.** AC

## Original observations

- **Image 1.** The gap between the engaged and free contact faces fixes the maximum dead travel.
- **Image 2.** The seated stop marks give both forward strokes and the common reversing stroke.
- **Image 3.** Each lug is labeled on the stationary carriage frame and the hard stop is fixed to that frame.

## Continuous calculation

1. Use the visible pawl and backlash gap to derive which drive motion transmits.
2. Advance from the slack side, then recover the slack exposed by the backstroke while the carriage stays held.
3. Compare the lug against the first-stroke reachable extent and the final newly swept interval.
4. Clip the final interval against the independent hard stop to decide first reach.

| Option | Verdict | Source-derived geometric witness |
| --- | --- | --- |
| A | Pass | The first stroke reaches 8 and the second would reach 20 without the stop. Lug 11 must be newly reached in that second interval and below stop 12. |
| B | Fail | The first stroke reaches 4 and the second could reach 15 without the stop. Lug 13 lies past stop 12. |
| C | Pass | The first stroke reaches 9 and the second would reach 16 without the stop. Lug 10 must be newly reached in that second interval and below stop 12. |
| D | Fail | The first stroke reaches 2. The final forward stroke is one tick, shorter than the two ticks of renewed slack, so the carriage stays at 2. Lug 3 lies below the hard stop but remains unreached. |

Comparing the lugs only with the first-stroke extent and the hard stop gives ACD. The finite final cam stroke excludes D. The private slack intervention changes the key to A.

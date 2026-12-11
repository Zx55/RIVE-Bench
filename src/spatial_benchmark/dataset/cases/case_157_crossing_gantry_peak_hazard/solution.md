# Source-only solution · Coupled crossing-gantry sweep clearance

**Answer.** BC

## Original observations

- **Image 1.** The seated lift cam's triangular side profile fixes the load top heights; the independent blade height fixes contact.
- **Image 3.** The same drive clock ties the lift rise and fall to the two occupancy windows.
- **Image 4.** First-carrier finite bounds determine where the load can be under the blade.
- **Image 5.** Blade occupancy must be simultaneous with load occupancy; a projection crossing does not by itself imply contact.

## Continuous calculation

1. Bind the fitted lift profile and blade underside to the common travel axes.
2. Recover the piecewise lift envelope from the separate time registration.
3. Intersect the two moving bodies' crossing occupancy windows to localize possible contact.
4. Evaluate the lift over the full feasible interval, including an interior peak even when both ends are clear.

| Option | Verdict | Source-derived geometric witness |
| --- | --- | --- |
| A | Fail | Simultaneous crossing [7, 11]. Maximum top 11, against blade underside 9. |
| B | Pass | Simultaneous crossing [3, 5]. Maximum top 8, against blade underside 9. |
| C | Pass | Simultaneous crossing [11, 13]. Maximum top 67/8, against blade underside 9. |
| D | Fail | Simultaneous crossing [3, 13]. Maximum top 11, against blade underside 9. |

The private one-view intervention changes the key to C.

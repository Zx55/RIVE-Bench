# 230 · Coupled crossing-gantry sweep clearance

Which setups let the loaded gantry run without its load touching the crossing blade? Test contact only while both carriers occupy the marked crossing, and use the blade underside as the contact limit. Select all that apply.

- **A.** Setup A
- **B.** Setup B
- **C.** Setup C
- **D.** Setup D

## Private design

Formal outcome BC. The intervention gives C. Passing a mark, occupying a bay, and the intermediate motion follow the actual encoded mechanism, not a set of sampled poses.

1. Bind the fitted lift profile and blade underside to the common travel axes.
2. Recover the piecewise lift envelope from the separate time registration.
3. Intersect the two moving bodies' crossing occupancy windows to localize possible contact.
4. Evaluate the lift over the full feasible interval, including an interior peak even when both ends are clear.

## Observation/counterworld plan

- **Image 1.** Gantry lift profile and fitted blade. The seated lift cam's triangular side profile fixes the load top heights; the independent blade height fixes contact. Without it, change only {'start': 7} and obtain C.
- **Image 2.** Shared drive timing at turnaround. The same drive clock ties the lift rise and fall to the two occupancy windows. Without it, change only {'turn': 5} and obtain C.
- **Image 3.** Loaded gantry approach rails. First-carrier finite bounds determine where the load can be under the blade. Without it, change only {'bB': 7} and obtain C.
- **Image 4.** Crossing-blade carriage rails. Blade occupancy must be simultaneous with load occupancy; a projection crossing does not by itself imply contact. Without it, change only {'pC': 8} and obtain B.

The supplementary capture shows A stationary blade on a maintenance rack, visibly unconnected to the crossed timing rails. Physical identity is distinct from the working hardware. Neutral working metals and station lettering avoid associating a clue hue with the answer.

## Exact shortcut outputs

- intersection endpoints only gives BCD.
- treat blade as stationary gives B.
- treat gantry as stationary gives C.

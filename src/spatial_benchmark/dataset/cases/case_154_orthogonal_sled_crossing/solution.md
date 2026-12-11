# Source-only solution · Orthogonal sleds with a fitted pause cam

The public packet gives **CD**. Image 1 shows the parallel spare stand and its incompatible slotted pad. Image 2 gives shaft rates 2 and 3 and second-sled start delay 2. Image 3 gives the signed register distances. Image 4 gives half-length 2 and master cutoff 7. Image 5 gives a four-tick pause when the first sled center crosses coordinate 3 from behind. Only B and C cross the contact. Even C's nose is still a unit short of the crossing at the trip.

For each sled calculate the times its nose reaches and its tail leaves the crossing, accounting for startup or pause as applicable. Intersect the two intervals with the live time window. All values below are exact ticks and endpoint inclusion does not change whether overlap has positive duration.

| Setup | First occupancy | Second occupancy | Overlap before tick 7 |
| --- | --- | --- | --- |
| A | [15/2, 19/2] | [8, 28/3] | None. The overlap begins one tick after cutoff. |
| B | [8, 10] | [13/3, 17/3] | None. The tripped cam makes the first entry too late. |
| C | [6, 8] | [6, 22/3] | One tick. |
| D | [5, 7] | [16/3, 20/3] | Four thirds of a tick. |

Ignoring the pause yields **BD**. The private bypass has the same four other views and changes the key to **BD**. Ignoring the master cutoff gives **ACD** because A's unrestricted overlap is [8, 28/3].

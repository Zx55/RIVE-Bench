# Returning inspection trolley exposure windows

**Answer C.** Recover the reversal at station 12, one time tick per track unit outbound and two time ticks per track unit on return from Image 2. Image 3 gives the bay intervals. Image 4 gives each enable window. Image 5 sets the final cutoff at tick 25.

| Station | Outbound occupation | Return occupation | Enabled | Usable outbound and return durations |
| --- | --- | --- | --- | --- |
| A | [7, 10] | [16, 22] | [13, 17] | 0 and 1 |
| B | [1, 4] | [28, 34] | [3, 31] | 1 and 0 |
| C | [4, 7] | [22, 28] | [0, 27] | 3 and 3 |
| D | [7, 9] | [18, 22] | [3, 17] | 2 and 0 |

Intersect each occupation interval with the enable interval and stop clock. The archived return-only shortcut gives AC. The private control moves only A's enable contact to tick 1, restores A's outward exposure and gives AC.

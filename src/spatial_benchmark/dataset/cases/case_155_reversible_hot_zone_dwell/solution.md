# Source-only solution · Powered dwell on a return carriage

The yoke in Image 6 engages the square coupling. Image 1 calibrates that branch at 3 track units per tick. The carriage travels outward at 1 unit per tick, reaches station 13 and starts its return at tick 17 after a 4-tick dwell. The heater limits come from Image 2. The individual power windows come from Image 4. Image 5 sets a strict threshold of 5 ticks. The disconnected unit in Image 3 is a spare.

For a heater spanning [a,b], outward dwell lies in [a,b] and return dwell lies in [17+(13-b)/3,17+(13-a)/3]. Intersect each visit with the heater's own power window, then add the durations.

| Sample | Powered outward | Powered return | Total | Verdict |
| --- | --- | --- | --- | --- |
| A | 4 | 2 | 6 | Pass |
| B | 3 | 1 | 4 | Fail |
| C | 2 | 0 | 2 | Fail |
| D | 2 | 1/3 | 7/3 | Fail |

The checked answer is **A**. The private round-drive control changes only Image 6 and gives **B** with totals 4, 6, 2 and 2. Counting powered and unpowered visits together on the square branch gives **AD**.

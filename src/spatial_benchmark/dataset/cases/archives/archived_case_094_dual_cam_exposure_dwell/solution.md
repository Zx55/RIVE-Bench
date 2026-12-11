# Source-only solution · Synchronized double-cam exposure dwell

**Answer.** CD

Image 1 measures two units of advance per input tick for the left cassette with the two-peg fork, and three for the right cassette with the one-peg square. In Image 6 the square sits on the continuous shaft to the first cam, and the fork sits on the shaft to the second. The rates are therefore 3 and 2 respectively. Image 2 shows a round-socket spare without a working axle.

Images 3 and 4 give the start and length of each station's clear window on the corresponding cam. Divide each start and end by its cam's rate to get time in input ticks. By Image 5, the two clear periods must overlap continuously for more than 2 ticks, with operation ending at tick 8.

| Station | First cam clear | Second cam clear | Common clear before tick 8 | Verdict |
| --- | --- | --- | --- | --- |
| A | [14/3, 20/3] | [7, 16] | Empty | Fail |
| B | [2/3, 4] | [7, 31/2] | Empty | Fail |
| C | [10/3, 6] | [5/2, 8] | [10/3, 6], lasting 8/3 ticks | Pass |
| D | [8/3, 19/3] | [2, 11] | [8/3, 19/3], lasting 11/3 ticks | Pass |

Images 1–5 also admit the two physically interchangeable cassettes in their opposite fitted positions. With that fitting, the rates are 2 and 3 and only D passes. The installed locator profiles in Image 6 distinguish the two worlds.

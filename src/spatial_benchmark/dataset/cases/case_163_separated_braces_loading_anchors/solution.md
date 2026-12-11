# Two braces under the loading frame solution

Image 1 gives the local near-foot indices and marked pad widths. Image 2 gives the far indices, opposing index directions and key pin positions 1 and 3. Image 3 gives the anchor ratings 5, 9, 12 and 4 and the marked load 12. Image 4 gives the stop spans and total overhang of 1.

Add 1 to each near index and subtract each far index from 3, taking both results modulo four. Require distinct anchors and sufficient combined capacity. Add the total overhang to the pad width, then compare with the marked stop span.

| Setup | Anchors | Combined rating | Pad plus total overhang | Stop span | Verdict |
| --- | --- | --- | --- | --- | --- |
| A | 1 and 1 | Shared | 5 | 9 | Fails distinctness |
| B | 0 and 3 | 9 | 5 | 9 | Fails rating |
| C | 1 and 2 | 21 | 7 | 10 | Pass |
| D | 2 and 1 | 21 | 10 | 12 | Pass |

The checked base answer is **CD**. Index numbers identify attachment locations. Adding them to D's length gives 13 and incorrectly excludes it. In the private control, the second key moves to 2. A and B then pass, C shares an anchor, and D still passes. The control answer is **ABD**.

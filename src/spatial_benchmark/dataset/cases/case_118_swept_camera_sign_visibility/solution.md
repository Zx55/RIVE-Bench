# Source-only solution

Image 1 registers the depth of the slide at Y=0, the mask and post at Y=6, and the red sign at Y=12. Image 2 measures the four unraised moves in the rear view. Its X tick labels descend from +17 on the image left to −12 on the right. The lower track carries moves A, B, and D, while C is on the higher track. Image 3 shows the foreground mask at X=[−1,1], Z=[2,5] and the fixed outer post at X=[6,8], Z=[1,10]. Use the foreground edge studs and violet scale for those two rectangles. The differently labeled camera slides behind them are at Y=0.

Image 4 shows a disconnected spare fixture. The red sign in image 5 spans X=[−1,1], Z=[3,9]. The fitted lock in image 6 raises the camera by four ticks, giving actual heights 5 for A, B and D and 9 for C.

At the halfway-depth mask plane, average each eye position with the sign coordinates. At one shot, the whole rectangular sign projects to a rectangle. During the continuous move its projected rectangle slides horizontally, so the swept footprint reaches from the least projected X of the left sign edge to the greatest projected X of the right sign edge. The vertical projected interval stays fixed.

| Move | Swept X interval | Projected Z interval | Entire sign stays visible |
| --- | --- | --- | --- |
| A | [−4.5,4.5] | [4,7] | No. The middle of the move carries the lower part of the sign behind the blue mask. |
| B | [−5.5,−2.5] | [4,7] | Yes. It stays to the left of the fitted mask. |
| C | [−4,2] | [6,9] | Yes. It passes over the mask and stays left of the post. |
| D | [5.5,8.5] | [4,7] | No. It intersects the fixed outer post. |

The answer is **BC**. The flush-riser control gives **B**, while the other mask detent with the raised riser gives **C**. Both A endpoint frames clear the mask, as does A's center ray across the whole motion. Neither shortcut checks full visibility throughout.

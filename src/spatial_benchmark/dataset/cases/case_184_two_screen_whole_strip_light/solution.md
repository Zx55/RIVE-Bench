# Source-only solution

The receiver strip extents are visible in image 1. Images 2 and 3 show the two slot intervals in each screen. Image 4 is an unseated spare. The actual colored feet in image 5 place the near and far screens at Y=4 and Y=8, respectively. The receiver lies at Y=12.

In image 6, the removable calibration pin is at (X,Y)=(2,1). Its shadow sample on the card at Y=3 is X=6. The line through the two points reaches Y=0 at X=0, which identifies the tested lamp. The alternative sample X=0 reaches the other physically possible lamp mount at X=3. Remove the pin and card for the task.

For lamp lateral coordinate L, each slot projects to the receiver by `X' = L + 12(X−L)/Y`. With L=0 the near intervals project to (−12,−3) and (6,18), and the far intervals to (−9,−3) and (3,12). At the center planes the joint lit set is their real intersection `(−9,−3) ∪ (6,12)`.

| Strip | Receiver extent | Verdict |
| --- | --- | --- |
| A | [−8,−5] | Entirely in the left component |
| B | [13,14] | Passes the near screen but passes beyond the far projected edge |
| C | [4,5] | Passes the far screen but lies in the near gap |
| D | [−7,10] | Both ends are lit and the interior crosses a dark gap |

The same four verdicts hold at both physical faces of each screen. The public key is **A**. The min–max envelope would give ACD, just checking both lit endpoints would give AD, and one screen alone would give AB or AC. The other physically calibrated lamp changes the joint union to `(−10.5,−9) ∪ (1.5,9)` and gives **C**.

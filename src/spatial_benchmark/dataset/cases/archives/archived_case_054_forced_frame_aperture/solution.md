# Source-only solution

The two white sights in images 1 and 2 lie at (3,0,21) and (9,6,33) in the common coordinate system. Image 3 shows an unfitted packaging frame. The mounted lock in image 6 puts the eye at X=−6 on the line through the two sights. Interpolating that line gives the eye at (−6,−9,3). The unused eye at X=0 would lie at (0,−3,15) and align to the same sights.

The installed mask in image 4 is centered at X=3 and opens over Y=(−3,3) and Z=(18,24). The outline survey in image 5 is at X=9. The projection ratio from the fitted eye to the mask relative to the target is `9/15=3/5`. The near sight is the projection of the far sight, so project any far transverse coordinate u by `near_sight + (3/5)(u−far_sight)` in its respective axis.

| Outline | Projected Y | Projected Z | Fits through the mask |
| --- | --- | --- | --- |
| A | [−2.4,4.2] | [19.8,23.4] | No, right edge |
| B | [−0.6,2.4] | [18.0,28.2] | No, vertical extent |
| C | [−7.2,−3.0] | [19.2,22.8] | No, left edge |
| D | [−1.8,1.2] | [20.4,22.8] | Yes |

The exact option checks use both faces at X=2.92 and X=3.08. The public key is **D**. The front-seat control gives **AD**, with smaller projection ratio 1/3 and the same white sights. A center-only check through the rear seat gives ABD.

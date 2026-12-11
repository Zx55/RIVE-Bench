# Candidate 012 Stage sightbank

## Text prototype

A scenic workshop uses two sets of painted rails to recover a viewing mark on an open tiled court. The workshop team wants to know which of four labeled rod pairs will look as if they cross from that mark. Five original views show the two red stripes, the two blue stripes, the brass eye-height gauge, the A/B rods, and the C/D rods. Viewpoint is the hidden state. Strict interior intersection of projected centerline segments is the separate geometric query. The public packet uses the same four answer phrases, “Rod pair A” through “Rod pair D.” The answer is **B and D**.

Each fixture uses regular orthogonal floor tiles and upright bands one tile width apart. The blue floor seam and the numbered Y set-out rows give a common signed coordinate system. The gold row zero and green row eight repeat the numbered seam pattern. The hinge square on the height stand repeats one floor-tile width on an upright face and the horizontal apron. The top/bottom of the stand and its brass mark appear together. The marked floor-grid crossing is visibly a plausible guess, and using it yields D alone. Looking straight towards the stage along an orthographic direction yields no crossings. The red and blue sights can be taken by turning on the same spot. Their projected stripe segments are separated along their shared lines, and the stripe supports do not block the intended sights.

This adds a projective constraint from apparent collinearity to the corpus. Earlier optical examples trace or intersect reflected rays, use angular visibility and occlusion, or recover a physical position from related shadows. The pipe-overpass example separates physical connectivity from a photographed crossing. Here two world line pairs give separate planes through an unphotographed eye, and the recovered point predicts apparent intersections of finite, noncontacting segments in a third area. The late rod pairs supply independent geometry and a second projection step. No released camera is at the recovered station.

## Shortest supported solution

1. Image 1 shows both feet of each red rail and their relative offsets in the floor chart. A straight line in a perspective image back-projects to a plane through the eye. The plane that contains the two parallel red lines has the side-elevation trace \(z=1.6+0.75y\). The numerical frame here uses metres, with the blue seam at \(x=-0.65\) and the gold row at \(y=-0.36\). In a photo-derived solution the frame can instead be expressed entirely in tile widths with zero at that intersection.
2. Image 2 does the same in the orthogonal direction. The blue lines give \(z=1.6+0.65x\). Their two planes still admit a line of eye positions. Image 3 gives \(z=1.6\) from the center mark just above the third full tile-width tick. Together these observations give \((x,y,z)=(0,0,1.6)\), on an empty part of the floor. The paint crossing lies about 1.3 tiles west and 0.72 tiles south of this mark.
3. Images 4 and 5 give near horizontal rods along the near line at \(y=4\), with the matching inclined rods along the far line at \(y=8\). From the recovered eye, extending the near rod's sight plane to the far row doubles the near rod's vertical and horizontal offsets from the eye. The far rod must run through the resulting horizontal height. The x-position at that height must also lie inside the extended near span. Tests in front-plane units follow.

| Pair | Candidate height on far row, m | Far rod straddles this height | Candidate x on near row, m | Near rod x span, m | Verdict |
| --- | ---: | --- | ---: | --- | --- |
| A | 1.26 | Yes | −3.200 | (−2.91, −2.29) | Misses a near end |
| B | 1.64 | Yes | −1.341 | (−1.56, −0.32) | Interior crossing |
| C | 1.28 | No | 1.903, extrapolated | (0.23, 1.37) | Below the far rod |
| D | 1.84 | Yes | 2.243 | (1.91, 3.20) | Interior crossing |

The nominal screen-plane signs survive independent trial widths of ±0.095 m in each eye-floor coordinate, ±0.055 m in eye height, and ±0.025 m in each rod coordinate. A's near-span guard is at most −0.088 m, B's smaller guard is at least +0.065 m, C's far-straddle guard is at most −0.387 m, and D's smaller guard is at least +0.112 m. Scaling to a normalized pinhole with a 700-pixel focal length gives minimum decisive separations of about 15, 11, 33, and 19 pixels, respectively. These are design guards for production pixel metrology.

## Omission worlds

| Withheld image | Physically changed geometry | Resulting eye, m | Answer |
| --- | --- | --- | --- |
| 1 | The red rails are mounted at different offsets and the far red rail is lowered. | (0, 1.42, 1.60) | A, B |
| 2 | Both blue rails are moved sideways together. | (1.05, 0, 1.60) | A, B, D |
| 3 | The brass center mark is lowered. | (−0.80, −0.693, 1.08) | D |
| 4 | The far B rod and both mounts are raised 0.80 m. | (0, 0, 1.60) | D |
| 5 | The far D rod and both mounts are raised 0.80 m. | (0, 0, 1.60) | B |

The open station rectangle spans x from −1.5 to +1.45 m and y from −0.9 to +1.6 m in the private layout. The base and all omission stations are interior. The calibration wing and gauge pocket remain outside the line segments from the stations to the relevant fixture axes. Rods have positive depths from every listed station and the sight corridors stay clear. Each changed packet is rendered from the same five cameras with a fixed scene otherwise. The omission audit compares decoded RGB values in every retained position. An answer-changing rival exists for each single deletion, which covers all smaller image subsets.

## Production verification plan

Draw a pixel witness on each intended contact location, fixture/rod centerline endpoint, and the brass center of the wide-tick gauge. Mark supported blue seam and numbered Y rows, identifiable intersecting grouts and their tile indices, and enough noncollinear square landmarks to solve each local floor homography. Read the numbered row direction and matching seam side in both stage photos as well as in the calibration views. Infer the vertical projective transfer in each frame from the floor homography, the upright directions, and visually corresponding one-tile-height bands. At the height stand, crosscheck the transfer using the vertical edge of the photographed folding square and its matched side along the floor. Reproject all observed vertical references and set rational pixel bands for feet, rod centerlines and the notch. Leave the source unresolved if observable residuals or leave-one-witness checks exceed the guards. Renderer camera matrices and the layout serve world truth and replay.

Represent the positive in-plane depths by \(Y_b>Y_f>E_y\), where \(Y_b,Y_f\) are far and near row depth. Place the extended near sight plane at far height \(Z^*=E_z+(Y_b-E_y)(Z_f-E_z)/(Y_f-E_y)\). For far endpoints \((X_a,Y_b,Z_a)\), \((X_b,Y_b,Z_b)\), define \(N_z=Z_f(Y_b-E_y)+E_z(Y_f-Y_b)-Z_a(Y_f-E_y)\). A synchronized x-coordinate on the near row is \(X^*=N_x/[(Y_b-E_y)(Z_b-Z_a)]\), where \(N_x=[E_x(Y_b-Y_f)+X_a(Y_f-E_y)](Z_b-Z_a)+(X_b-X_a)N_z\). Prove the far endpoint height ordering per pair before clearing this denominator. The signed guard for each endpoint comparison is separately affine in each interval variable. The production proof can use rational corner witnesses with a checked affine interpolation lemma to extend each strict inequality throughout its coordinate box. Include a nominal measured witness, a stable centerline/physical-depth separation fact, independent option verdicts, and nonvacuous answer-changing completions. The current package is at CPU RGB prototype review.

The smallest sufficient source set is planned at five views. Images 1 and 2 supply two independent line-pair constraints followed by image 3's eye-height slice. Images 4 and 5 supply two separately needed groups of labeled finite segments. No optional originals are included because a full context view could leak a missing constraint or reduce the five-view dependency.

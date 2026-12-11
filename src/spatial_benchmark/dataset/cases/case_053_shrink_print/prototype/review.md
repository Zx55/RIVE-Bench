# Candidate 014 · Shrink print

Proposed package `case_053_shrink_print`. The reviewed five-picture prototype gave **A, C and D**. The candidate is ready for idea, geometry and RGB review. Neutral originals · Contact sheet · Private metric comparison

## Physical idea and scope

A print shop tests a matte oriented shrink film. Two test coupons come from the same roll, with their gauge spans cut parallel to the two perpendicular material directions. One cyan line and two red lines on the rigid gauge holders bind each measured span to its direction in the printed sheet. Both show an unheated reference coupon and a second coupon recovered after the same free heat cycle. Their gauge lines start together above two millimetre rules. The dark channel is an opaque inspection holder used after heating. It conceals each coupon's transverse edges without hiding its two ink ticks. A 70 mm initial coupon width stays wider than the 22 mm slit in every physical variant. This gives each photograph only the contraction in its keyed direction. Directional free shrink follows the film’s prior orientation, and the public setup specifies uniform scale factors over the printed field. [Directional heat-shrink film patent](https://patents.google.com/patent/WO2015004313A1/en) · [Biaxially oriented irradiated film patent](https://patents.google.com/patent/EP1184169B1/en)

After the same free heating, the technician lays the sheet flat over one keyed tray at a time. Each receiver has the same engraved datum point, with a single cyan stroke and a double red stroke indicating the two directions. A position comparison aligns the centers and line directions. The procedure allows the fiducial lines to change length. Each receiver has two rectangular panels inset flush into the tray. The panel faces, cross marks, and ruler ticks all lie in the same plane. The film stays flat over that entire plane. Rotation occurs within this plane. The axial views have independently chosen camera yaw, which can be removed with the visible orthogonal straight rule edges. Panel edges remain rotated by their own angles after that correction. Both panel pairs fit inside their tray insets with large mutual clearance. A distinct scene state is shown for each disjoint inspection role, with no released view of the predicted mounted film.

This mechanism recovers the nonrigid, anisotropic material map from two heated witness coupons, then asks where complete colored areas land against separately pictured, rotated boundaries. It differs from prior rigid/chiral placement, floor homographies, reflection or prism registration, unfolded routes, and time-dependent rigid sweeps. The raised print carrier and interchangeable frame layouts keep the process natural without giving an answer from the film or tray appearance alone.

## Shortest source solution

1. The single blue strip measures 500 mm before and 300 mm after heating. The double red strip measures 500 mm before and 405 mm after. Multiply each blue-axis component by 0.60 and each perpendicular red-axis component by 0.81.
2. The printed film and both receiver photographs show the same signed cross and metric ruler scale. Use it to orient all displacements about the matching center. The circle centers move with the film. Their circular ink boundaries turn into ellipses, narrower along blue and wider along red.
3. For each tray panel, check both ends of its two perpendicular edge-normal directions. Use the farther point of the ellipse in each direction. A, C and D have space on both axes. B's transformed center still lies inside its panel, yet part of its blue ink extends past one physical board edge.

The world chart uses millimetres. The positive cyan direction is `u=(4,3)/5` and the positive red direction is `v=(-3,4)/5`, in the same registered table axes. For a circle of center `q` and radius `r`, let `T=.60 uuᵀ+.81 vvᵀ`. The transformed center is `Tq`. At a panel center `c`, for each unit edge normal `n` and half width `h`, the remaining margin is `h−|n·(Tq−c)|−r‖Tᵀn‖`. Test both normals. The support term includes the whole ellipse, including points that differ from vertical and horizontal extrema in the tray photograph.

| Spot | Transformed center in mm | Smallest center-only inset | Narrowest whole-spot margin | Guarded result |
| --- | --- | ---: | ---: | --- |
| A | (−331.98, −165.56) | 97.88 mm | +37.28 mm | Contained by at least 14.70 mm |
| B | (365.55, −257.40) | 37.57 mm | −30.26 mm | Extends past an edge by at least 7.98 mm |
| C | (−329.26, 267.81) | 133.99 mm | +73.19 mm | Contained by at least 51.76 mm |
| D | (289.30, 192.07) | 118.05 mm | +29.38 mm | Contained by at least 7.30 mm |

The source-sized design guard allows independent ±0.006 shrink factors, ±0.75° material direction, ±3 mm printed center and radius, a ±3 mm common origin alignment, ±4 mm receiver center, ±0.60° receiver normals and ±3 mm halfwidth. The operator error for the material-axis uncertainty contributes at most `|sᵥ−sᵤ|·sin δ` plus the individual factor tolerance. Propagating Euclidean location and support errors proves every quoted sign conservatively. Complete geometry and bounds

Center-only testing gives all four. Averaging the shrink factors to an isotropic 0.705 gives B, C and D, falsely losing A by 37.2 mm and accepting B by 30.3 mm. Swapping material-axis registration gives B, including false B by 39.3 mm and rejected A, C and D by 111.7, 24.8 and 46.3 mm. Using the photographs' horizontal and vertical table rules as material directions gives B and C nominally. Leaving the film unheated misses every matching panel. The color-coded cross, paired coupon marks and real panel corners discriminate these shortcuts. The equal-width notion that every nearby ellipse can be ignored for containment also fails at B.

## Omission alternatives

| Withheld original | Feasible physical change with retained cameras held | Complete alternative answer |
| --- | --- | --- |
| 1 | Use a roll whose blue-direction factor is 0.79, keeping the red-direction factor 0.81. The before tick is still 500 mm and the heated span is 395 mm. | C |
| 2 | Use a red-direction factor of 0.67 and the same blue factor 0.60. The heated red span is 335 mm. | A, B, C, D |
| 3 | Print B at (404, −260) mm with a 67 mm radius using the same marked material. | A, B, C, D |
| 4 | Move only the A panel to (−275, −60) mm under the same alignment cross. | C, D |
| 5 | Move only the D panel to (395, 220) mm under the same alignment cross. | A, C |

All four retained RGBs decode exactly to the base for each row. The alternate geometries and whole-ellipse verdicts stay stable throughout their design bands. No supplemental view is required. The tray surfaces and other printed inks remain unchanged in both material controls. Omission RGB audit · Full alternate packets · Metric world

## Production proof and visual gate

Use photographed orthogonal ruler segments, mark centers and longer cross lines to calibrate each axial chart. Plan-view camera yaw is common to the straight ruler segments, panel sides and registration mark in the same photograph. Demonstrate ruler and coupon ticks in the same local plane, and measure the four actual printed discs and receiver sides from source pixels. Recheck uncertainty on the closer B and D decisions at the model's input size. Keep matte appearance on the film and tray surfaces, sharp milled panel edges and visually distinct single and double colored lines. The red/blue strip width from the untested direction must remain covered in the final crops, as it is in the prototype.

In Lean use rational shrunken centers and squared supporting distance. For each oriented side write the available distance as `d=h−n·(Tq−c)` using that side’s outward normal. A whole-ellipse inlier requires `d>0` and `d²>r²‖Tᵀn‖²` on all four sides. A rejected spot has at least one certified side with negative available distance or smaller squared clearance than full support. The Cauchy–Schwarz bound has a realizing point on the original disc, yielding both the accept and the reject implications. Separate GT coordinates from source metrology, derive safe product and square bounds from image-calibrated intervals, and certify realizability and held-role underdetermination for all five alternatives. Prototype margins currently rely on authoring allowances. Native image extraction and blind review will be separate gates after approval.

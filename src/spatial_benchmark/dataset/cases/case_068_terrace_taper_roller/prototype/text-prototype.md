# Terrace taper roller text prototype

Provisional source package `case_068_terrace_taper_roller`.

## Solver prompt

Start the tapered roller with its painted seam on the ground as shown. Let it roll on its side without sliding or reversing, in the indicated sense. Which marked patches does the ground-contact point on the small brass rim enter before the seam completes its first return to the ground? Select all that apply. One or more may be correct.

| Choice | Text |
| --- | --- |
| A | Painted patch A |
| B | Painted patch B |
| C | Painted patch C |
| D | Painted patch D |

## Independent photos

| Original | Evidence |
| --- | --- |
| 01 | The entire small brass rim seen end-on with a visible half-metre scale and its attached red generator line. A dark enclosing service wall masks the rest of the frustum. |
| 02 | The same roller's full large end seen from the other side, with its own half-metre scale next to the outer edge. The small end falls entirely inside the large end's projection. |
| 03 | A rail gauge across the actual end shoulders with the cone's flank protected by an opaque sling. The measurement endpoints are the two end planes along the axle. |
| 04 | The red line follows the ground-contact line to the small brass rim and the other end remains outside the access flap. A removable arrow, brass toe, dark teal triangle and dark navy square set the signed launch data. |
| 05 | The surveyed floor before the removable gauge and arrow were installed, with the same brass toe, triangle and square visible. Their noncollinear centers fix orientation and handedness. Four true circular ground patches and the scale give their positions. |

## Geometry

The axle span is 1.20 m. The brass and other roller radii are 0.70 m and 1.20 m. The true cone half-angle \(\beta\) satisfies \(\tan\beta=(R-r)/L\), with radius rise 0.50 m over the axle length. The slant distance between the two end contacts is 1.30 m. Extending their shared generator puts the stationary virtual apex 1.82 m from the initial small-end contact. The relevant rim has a radius of 0.70 m on the metal, and the swept floor locus radius is 1.82 m.

Unroll the conical side. The full small-rim material circle has arc length \(2\pi r\). Its attached seam returns after the ground contact runs through that much length along the floor orbit. Thus the advance about the virtual apex is \(2\pi r/\rho=2\pi\sin\beta\), or 138.46°. The fixture arrow sets the sign of the sweep. The path is an arc traced between the two material seam contacts.

**B** falls on that first arc. A sits on the same complete circle after the seam's first return. C lies inside the circle and becomes admissible for three physically separate changes to the tapered drum. D is on the reverse arc. Checks that ignore the angular limit can select A, and checking without the launch sense can admit D. A straight tangent does not reproduce the actual contact path.

## Matched physical alternatives

| Withheld original | Real change | Result |
| --- | --- | --- |
| 01 | Fit a 0.615 m small end on the same axle and large end. | C |
| 02 | Fit a 1.38 m large end with the same brass rim and axle. | C |
| 03 | Shorten the actual axle shoulder span to 0.87 m. | C |
| 04 | Set the same material seam on the toe and reverse the launch arrow. | D |
| 05 | Place only A earlier on the surviving orbit while all roller geometry stays exact. | A, B |

The hidden alternate end-radius changes keep the same floor toe and accessible segment of the contact generator. The fore and aft maintenance images use independent masks and scales. The service flap over the starting wheel shows a straight actual seam segment and fixed near touch trace while covering the moving curved profiles. The near crop ends before any permitted far rim and the fixed toe mark stays unchanged on the broad survey. Prototype controls render all five views anew with their designated local geometry.

## Source proof plan

The taper gives strict source intervals for the full orbit radius and material-return angle. Use monotonic interval arithmetic for the ratios, a signed bound on the travel sense from the arrow and positive-gaps observations at the original start and label centers. A patch's radial offset relative to the orbit is monotone as the radius and the apex move together with the same toe; bounds at both extremes and a positive bearing margin certify interior hits. Opposite-half separation, signed radial miss and a final-sector guard certify the exclusions. Use squared integer inequalities or conservative trigonometric wedge guards with an explicit analytic reduction; no dense angular sampling is needed for the proof.

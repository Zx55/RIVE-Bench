# Candidate 016 · Conservation cradle

Proposed source package `case_054_conservation_cradle`. The four original-only photographs constrain a planar stone plate in an outdoor conservation cradle. Each lettered spare assembly adds two hard rollers to a permanently installed pair. The final test asks which assembled cages block every nonzero initial in-plane motion. **B, C and D** are locked. A admits a combined slide and twist even though a centered spin and a pure slide each fail.

The mechanism is unilateral form closure at four tangent contacts. The fixed rollers bear against the west and south edges. Each spare frame adds one east and one north roller. The pads have the same round profile and the same count in every option. The matching test blanks have the same clipped upper-left corner, single brass square, two-stud brass bar, and ruled edges as the stone plate. These features align both signed edge coordinates without relying on which side of the image a roller sits on. Each visible drum center gives its tangency coordinate along its own plate face. Only those tangent normal constraints survive in the public frictionless planar model. No external load direction, rolling motion of the plate, clearance test, or prescribed path decides an option.

## Solver-facing structure

1. Image 1 gives the west roller’s contact coordinate along the plate edge. The bottom roller stays outside this crop. Image 2 gives the bottom contact relative to the matching length datum. The visible two-stud brass bar runs parallel to the bottom ruled edge and perpendicular to the right edge. Its position to the right of the scribed centerline fixes the positive x direction. The left roller and right edge stay outside that crop.
2. Images 3 and 4 each show two separate spare assemblies around the keyed plate template. Each option supplies one right contact height and one top contact lateral position. The single brass square near the clipped corner identifies the upper-left quadrant. The two-stud bar resolves the signed bottom edge. Follow both tangent contacts to the same signed template frame.
3. Two opposite vertical faces prevent a pure horizontal slide, and the horizontal pair prevents a pure vertical slide. A combined turn can still let the contact points pull away. The two opposite sides constrain the sense of turn independently. A mismatch between their allowed senses locks the plate; matching senses leave a nonzero initial motion.

The two existing contact offsets are west `a=+0.31 m` along the y direction and south `c=−0.19 m` along x. Let `b` be the spare's right contact y and `d` its top contact x. At the pictured pose let the instantaneous center translation be `(u,v)` and angular rate be `ω`, positive counterclockwise. At either side point the horizontal velocity is `u−ω y`; at either end point the vertical velocity is `v+ω x`. Avoiding penetration at west and east gives `ωa≤u≤ωb`. The south and north contacts give `−ωc≤v≤−ωd`. Their compatibility is exactly `ω(b−a)≥0` and `ω(c−d)≥0`. Opposite signs force `ω=0` and then `u=v=0`. With one allowed turn sign, the midpoint of each translation interval gives simultaneous strict separation. This yields a feasible local motion with positive first-order separation at all four original tangent contacts.

| Assembly | Right minus left, m | Bottom minus top, m | Verdict |
| --- | ---: | ---: | --- |
| A | −0.23 | −0.30 | Clockwise turn plus translation |
| B | +0.21 | −0.77 | Blocks both turn senses |
| C | −0.65 | +0.40 | Blocks both turn senses |
| D | +0.26 | −0.22 | Blocks both turn senses |

For A, a clockwise angular rate of −1 rad/s with translation `(−0.195,−0.040) m/s` increases each west/east contact gap initially by 0.115 m/s and each north/south gap by 0.150 m/s. Any pure turn through the visible center runs into a pad in every option, so restricting the motion type gives ABCD. Examining only one opposed pair always leaves a turn sense. The main result survives ±27 mm at each independent contact coordinate. The resulting least absolute decisive offset is 156 mm. These are design intervals, with production pixel marks still pending.

## Answer-changing omission worlds

| Omitted role | Physical alternative | Locked assemblies |
| --- | --- | --- |
| 1 | Relocate only the old west roller upward from +0.31 to +0.69 m. | C |
| 2 | Relocate only the old south roller to +0.34 m from the center. | A, B, C |
| 3 | Put A's right roller at +0.58 m while its top roller stays in place. | A, B, C, D |
| 4 | Move C's top roller to +0.28 m while its right roller stays in place. | B, D |

The A and B letters were exchanged before blind evaluation to balance the cohort, preserving the four pairs of physical offsets. The corner chamfer was shortened to 110 mm to keep the raised west pad tangent to a straight face in the first omission world. The center shift is along the owning straight face and the corresponding round contact remains tangent. All other rollers, seating datums, materials and camera positions stay fixed. Both originals and every omission variant are rendered from the same scene layout. The numerical audit stores the sign bands and a strict-velocity witness for each permitted motion. The RGB audit records each role's actual decoded change.

## Production proof plan

Read the signed horizontal frame from the clipped corner, paired brass datums and ruled side strips on the stone and templates. For each contact mark the round head's center in the image and a conservative reference band from the straight face on the same chart. Recover one coordinate from each registration. The exact permanent and spare configurations use straight faces that are perpendicular in plan, nonrotating roller centers, positive physical vertical overlap at the tangent heads, and open clearance away from these contacts. The two directions bind the restored plate to the same nominal pose. Conditions involving vertical support stay outside the ideal planar test.

Use rational intervals for `b−a` and `c−d`. Lean checks their strict signs, proves the corresponding inequalities of the initial rigid motion, and combines the inequalities to force zero rotation and zero translation for each locked option. For each free option build the signed angular rate and exact midpoint translations and check strict separation against all contacts. Check all four nominal option results, a consistent measured-world witness, and each omission's independent retained source facts. Validate the whole physical contact masks and changed roles on final originals before freezing. The current gate contains actual simplified CPU RGBs and a text prototype.

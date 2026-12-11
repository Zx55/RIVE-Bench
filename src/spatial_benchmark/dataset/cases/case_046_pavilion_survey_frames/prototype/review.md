# Text and RGB prototype review

The five CPU RGB originals are in `originals/`. The private `visual-contact.jpg` collects the originals and `metric-plan.png` shows the recovered positions. The shared `layout.json` defines the bars, labeled frame assignments, and omission interventions. `metrics.json` gives their center coordinates, actual pair distances and interval determinant bounds. The five substitutes and pixel equality receipts are in `controls/`.

## Physical setup and source roles

Two survey bars carry spherical targets on symmetric shafts. A gold twin ring indexes one end of each bar, while silver collars repeat its identity. The upper bar carries one silver collar at either side and the lower bar carries a close pair at either side. An axial locator in each center bracket lets a bar seat in either of two end-for-end positions. When the assembly is installed on the pier, the target boots cover every colored surface without hiding the identity collars or gold index. The axis of each boot passes through its ball center. Both axes go through the vertical center stack and are separated in height. The replacement survey frames carry four different balls with straight steel struts. Three feet are seated on level stand cups, giving a separately visible plane and unambiguous apex for each frame.

| Image | Required observation | Interpretation defeated |
| --- | --- | --- |
| 1 | One silver band at each side. The twin gold rings sit beside green, with ivory opposite. | Either color could occupy either socket in the installed upper pair when this view is absent. |
| 2 | Two silver bands at each side. The twin gold rings sit beside coral, with blue opposite. | The second bar's indexed color is independent of the first bar's color assignment. |
| 3 | The installed higher bar runs across one paving axis, with its indexed endpoint on the far left. The lower bar runs along the perpendicular axis, with its indexed boot nearest the viewer. | The same two archived bars admit a physically feasible reversed lower installation. The photographed gold index rejects it and resolves the signed depth direction. |
| 4 | A and B are independently labeled. In each, the three visible bottom cups establish the lower plane and the fourth ball sits above it. | Either replacement can be built with the two target colors switched while retaining its geometry and label. |
| 5 | The same support-plane evidence on C and D, with different apex colors. | The still-unseen choices can each be swapped between hands independently of A and B. |

The five roles form the proposed sufficient minimum, with no supplementary frame. The later pavilion view provides the physical orientation and the identity joins. The silver collars also distinguish the pair frames when both gold marks appear on the left side of the image. The two nearer end caps face the camera and the common paving and plinth establish an upright 3D frame. An interpretation that copies the left-right sequence from the two bench photographs mistakes their freely chosen viewing azimuths for a common installation chart.

## Shortest solve and traps

Read which color is beside each gold index. In Image 3, the higher bar has green on the indexed end and ivory on its other end. The lower bar has coral at the indexed near end and blue farther back. This fixes the 3D handed arrangement. Imagine turning it until ivory is above the other three balls. Seen looking down from ivory, coral, blue and green go counterclockwise. A proper rotation keeps that order and may change which ball is highest in the camera image.

Each candidate's cups show the three balls that share a lower plane. In each view the camera is above that plane, so the order of the three supported colors is read from their visible triangle. Append the apex color to this counterclockwise list. A cyclic rotation of the first three entries leaves the result unchanged. The order `(coral, blue, green, ivory)` has positive signed volume in the recovered mount, so the positive candidates are precisely the even permutations of that list.

| Candidate | Counterclockwise lower triangle then apex | Verdict | Trap |
| --- | --- | --- | --- |
| A | Blue, green, coral, ivory | True | Its different yaw changes the visible horizontal order of the lower triangle. |
| B | Coral, ivory, green, blue | False | All distances fit and three colors can be aligned, placing the fourth on the other side of the matched face. |
| C | Blue, ivory, coral, green | False | Green is above as in a plausible turned reference. The fourth ball remains on the wrong side after aligning the first three. |
| D | Ivory, green, blue, coral | True | The apex color differs from A and from the imaginary standard position. Its lower color cycle is opposite to A after dropping the apex and sorting colors. |

The true set is **A, D**. The left frame in Image 4 and the right frame in Image 5 pass. The successes have distinct apex colors and opposite three-color winding relative to the nominal color order with the apex removed. This makes neither an unregistered 2D winding nor a fixed screen location a valid shortcut. Every candidate is a genuine same-size rigid arrangement, and both chiralities can put any three matching noncollinear points into coincidence.

## Coordinates and source margins

Use meters scaled by one 90 mm local unit. In the reference mount the center positions ordered coral, blue, green and ivory are `(0,-1,-√2/2)`, `(0,1,-√2/2)`, `(-1,0,√2/2)` and `(1,0,√2/2)`. All six distances are 2 units. Each replacement uses an equilateral horizontal base of radius `2/√3` and an apex `2√(2/3)` above it. Yaws differ between the candidates. The signed triple product in each intended configuration has magnitude `4√2` cubic units. The camera and layout values remain private.

With each Cartesian coordinate moved independently by up to 0.12 units, evaluating the multiaffine determinant at all 4,096 box corners keeps the positives above `3.57` cubic units and the negatives below `−3.61` cubic units. These are prototype metrology widths. The production source theorem can use qualitative registered axis/depth order or recover fresh conservative coordinate intervals after measuring rendered centers and support contours. The benchmark arises from recovering which labels occupy the extrema and comparing handedness. An exact geometric length measurement is unnecessary once the common distance premise is in place.

## Same-image alternatives and minimum packet

| Omit | Physical alternative | Changed answer |
| --- | --- | --- |
| 01 | Swapped green and ivory on the archived upper carrier. Matching boots hide their exchanged colors in the assembly. | B, C |
| 02 | Swapped coral and blue on the archived lower carrier. The mount remains covered. | B, C |
| 03 | Installed the lower carrier end for end using its symmetric center clamp. The uncovered survey photos remain applicable to the exact same parts. | B, C |
| 04 | Exchanged the first two base target colors on frame A, using the same center fixtures and plate. | D |
| 05 | Exchanged the first two base target colors on frame D, using the same center fixtures and plate. | A |

Each alternative keeps the six corresponding target distances physically realized for all five sets. For every row the intended original changes and the other four prototype frames are freshly re-rendered and verified pixel-identical. A collection omitting several roles also shares the rival for any one omitted role. All observations in the released packet can therefore be assigned distinct geometric work.

## Lean and production plan

Define congruent labeled noncoplanar arrays and their signed oriented determinant. A common six-distance table fixes the Gram matrix of the three vectors from a selected vertex, since twice a pairwise dot product is the sum of their squared lengths minus the remaining squared distance. The induced change of basis is orthogonal and its determinant is the ratio of the two oriented determinants. Thus orientations agree exactly when the unique rigid alignment is a proper rotation, with a translation taking care of the selected vertex. Certify the four world propositions and their exclusion cases under this criterion. A canonical integer tetrahedron with coordinates in `{−1,1}` permits exact geometrical parity certificates. Connect it to the authored yaws and level planes through the fixture geometry receipt. The source certificate should quantify over any compatible labeled chart in the visual intervals, using arbitrary common denominators and product bounds for the determinant or an equivalent orientation witness. The exact authored world witnesses compatibility, and the opposite determinant sign after each intervention witnesses insufficiency for its reduced view set.

The strongest current physical risk is a registration cue becoming partially hidden in the assembled view, particularly a lower silver collar or the farther boot. The boot axes, gold indexes and scope of each visible cup must all remain readable under realistic lighting and final model-size resizing. Use a true fitted opaque boot with the same center geometry for both colors at each end. The prototype resolves visibility with duplicated silver collars around both halves of each shaft; a future mesh-based ray and color audit should check this from exact final views. The independent blind visual solve remains a production gate.

## Locator and open socket review

Native camera 6 shows both indexed socket sleeves and one visible coral cap. The upper and lower sleeves are coaxial with their corresponding otherwise covered surveyed shafts. Candidate collars are visible on the midpoint of their physical strut in cameras 4 and 5. The projected midpoint is registered against the two matching colored centers, not against a horizontal height in the photographed candidate pose. One compatible chirality and one incompatible chirality remain in each socket group. All four Lean option verdicts are checked in the installed and cap-swapped states.

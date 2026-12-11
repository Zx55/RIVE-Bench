# Hand-cranked print registration jig

## Candidate question

A printmaking shop uses this jig to move a round stamp between positions over a plate. Each photo looks straight down from above. In Image 1 the brass crank is at one end of its curved slot. Move it along the slot until it reaches the other end, exactly a quarter-turn away. Image 2 shows the gear train with its cover removed. The two brass gears at its ends are fixed to the crank shaft and the stamp-arm shaft. The middle gears turn on separate axles.

Image 3 shows the raised arm at its starting position. Image 4 shows the proof plate installed with the arm briefly lifted off. The arm goes back at the same starting angle. Match the large brass hex bolt and the large round steel screw on the fixed frame in Images 3 and 4. After moving the crank to its other stop, lower the stamp straight down without moving the arm sideways. Which marked pad contains the entire round face of the stamp? Choose one.

- A. Pad A
- B. Pad B
- C. Pad C
- D. Pad D

## Intended inference

The crank turns counterclockwise as viewed from above. Four external spur gears meet at three successive meshes. Because the two end gears have matching pitch diameters, the third reversal drives the stamp arm through a clockwise quarter-turn. Image 3 supplies the projected output shaft, face center and circular face size. Image 4 is an upside-down orientation of the same top view at a somewhat different scale. Matching the fixed screw pair gives an orientation-preserving planar similarity. Transport the entire rotated stamp circle into the proof-plate photo. B contains it and the other three pads are separated from it.

The base peg starts with an x/y offset of 196/242 mm in the private fixture chart. It finishes at (242, −196) mm, while pad D, farther along the same quadrant, is centered near (33, −305) mm. The initial pose, signed motion and image registration are each necessary. The fixture comparison uses the full area and radius. The quadrant alone leaves at least B and D. These coordinates and the diagram are private.

## Scene and camera plan

The two main spindle axes are vertical and fixed 720 mm apart on the bench. The plain left bearing is under the press platen and the brass crank is directly above the right bearing. The visible gear pairs form one straight, coplanar train. With a 10 mm module, the standard four-gear assembly uses three 240 mm pair spacings between four 24-tooth gears. The matched alternative uses a 48-tooth center idler and two 360 mm spacings between unchanged 24-tooth end gears. Both physically keep the same shaft spacing and final magnitude. Changing the idler assembly can rephase the tooth outlines by sliding the gear onto its round clamp hub while leaving the keyed arm and input handwheel at their starting chart poses. The base and alternative use the same positive viewing axis. The knob pin rides in a cut slot formed by concentric inner and outer walls. The press stays raised through the swing. Its separate vertical slide lowers it only after the crank stops, and the circular stamp sides give the true face diameter.

| Image | Contents | Isolation during capture |
| --- | --- | --- |
| 1 | The fixed crank spindle, neutral lever, machined arc and unobstructed terminal stop. | Close overhead inspection with armored gear cover fitted. The press is outside the crop. |
| 2 | The full external train. Both end gears, all intermediate gears and each physical contact are visible. | Removable covers lifted and shaft accessories lifted off for an inspection with no other parts in shot. |
| 3 | Raised arm pivot and full cylindrical stamp tip, mounted over the bare platen with the fixed landmarks. | The upper platen physically covers the gears. The pad plate is absent and the input is outside the crop. |
| 4 | All four unobstructed pads, face boundaries and both fixed landmarks, with the fixture fully seated. | The keyed arm is lifted while the gear cover and input crop stay the same. |

## Matched controls and source audit

| Withheld source | Matched physical change | Answer | Full-face margin at ±3 px and ±2° | With one extra pixel |
| --- | --- | --- | --- | --- |
| None | Base | B | 25.93 mm | 14.33 mm |
| 1 | Reverse which half of the stop quadrant opens from the unchanged crank grip. | A | 46.50 mm | 34.63 mm |
| 2 | Install the 24/48/24 idler train at the same end shafts. | A | 46.50 mm | 34.63 mm |
| 3 | Seat the lifted arm in the nearby indexed position on the split keyed collar. | D | 32.83 mm | 20.09 mm |
| 4 | Move the two removable B/C pads to distinct slots on the fitted proof plate. | C | 29.42 mm | 17.82 mm |

All twelve retained proxy PNGs were byte-identical. The source audit propagates rotation and registration error, checks full-face containment and separation from the other three pads, and compares the recorded image roles across the matched controls. The closest rejected original pad is still separated from the uncertain circle by 46.82 mm with three-pixel allowance. A private numerical sweep rasterizes the two involute outlines at 0.25 mm and compares 361 input angles across a quarter-turn. Neither gear train has a sampled tooth intersection. Each tooth period repeats from the same external-mesh law. The source calculation also permits two degrees of combined drive-stop deviation in the stamp rotation.

Before acceptance, confirm the native crop shows the gear contacts and paired bolts at evaluation scale. Check that the slot is genuinely open to the pin and that its uncut side prevents an opposite movement, the arm is physically removable from an eight-way collar, all pads are within the plate, and the raised stamp clears every part across the swept arc. Verify independent source bounds from native marks and the four option verdicts for the chosen scene JSON in Lean. Native matched controls should alter a single photographed role without supplying a new cue in the retained photos. The production workshop will use a broad natural wood bench, old printmaking metal and ordinary tools, papers or towels outside the relevant geometry.

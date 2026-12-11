# 030 · Rail museum reach demonstrator

Two externally identical motorized carriers cross a museum display's rail bridge. The rail module can be assembled in two ways. With its cover shut, the two variants show the same docking positions and rails entering the cover. Track the carrier initially wearing the orange band through three timed, unlabeled observations. Then use a separate arm and receiver survey to determine which pads its tool can reach.

## Question

The two gray carriers run on the same rail exhibit. Image 1 shows the starting positions. Follow the carrier wearing the orange band in that image. The band was taken off before either carrier moved. Image 2 is a separate service photo showing the installed rails with the blue cover lifted. The rail layout stayed fixed throughout the run. Images 3, 4 and 5 are the next three snapshots of the same run in order, one after each drive pulse. A drive pulse releases each carrier for one move. It may stay where it is or roll in either direction to the very next brass stop on its rail. Its brake engages at that stop and holds until the next pulse. The two carriers cannot occupy the same stop or take the same rail segment in opposite directions during a pulse.

Test the tracked carrier while it is parked at its Image 5 stop. A spare of its swiveling telescopic inspection arm is shown fully extended in Image 6. The red point is the arm's contact tip. The arm underneath the carrier pivots directly below the carrier's center. It can turn freely in the horizontal pad plane and reach any radial distance up to the extension shown. Each pad is tested on its own, with the other carrier's arm stowed.

Image 7 shows the four lettered pad centers from above after the rail deck was lifted. The four colored studs mark the same plan positions on both layers of the frame. The deck and pad layer grids have 200 mm squares. The arm jig in Image 6 has 100 mm squares. Which listed pad centers can the tracked carrier reach? Select all that apply. One or more may be correct.

- A. Pad A
- B. Pad B
- C. Pad C
- D. Pad D

## Evidence roles and registered layout

| Image | Role | Source observation |
| --- | --- | --- |
| 1 | Tick zero and identity | The orange-banded carrier starts in one outer bend position. The other starts at the diagonally opposed outer stop. |
| 2 | Cover-off rail survey | Two visible traces connect opposite sides along the deck's two long axes. Neither connects two ports on the same side. The six uncovered route segments can be followed in this photo too. |
| 3 | Tick one | The two crowns sit just short of the hood in opposite rows. Indexed travel from the first positions makes one assignment feasible. |
| 4 | Tick two | Both carriers have entered the hood and stopped outside it again. Register the colored corner studs to see that each remained on the same row and crossed to the opposite side. |
| 5 | Tick three and terminal occupancy | Both crowns sit at the other outside bend from their row's stop in Image 4. The left/right worksheet order isn't preserved by the camera, so register the studs before carrying identity. |
| 6 | Separate extension observation | The arm's pivot and tip are above a measured 100 mm grid. |
| 7 | Separate pad-plane observation | The four colored stud axes transfer the stop into the pad chart. The lettered centers have distinct two-coordinate offsets, and one nearby-looking pad is still out of range. |

The deck is one accessible exhibit. Its visible left and right ends each contain an outside U-bend and form two task-relevant zones once the center panel occludes the crossing. The covered module has four portals. Alternative rail routes connect those portals pairwise. A third zone is the service layer below the deck. Four corresponding bolt axes join the two height planes. The arm jig is a separate observation of a rigid apparatus rather than a second exhibit layout.

The wheels are compact enough for the 145 mm turn radii. The installed path centerlines have tangent transitions into all brass stop locations and around both exterior turns. The twin substitutes two rounded U returns inside the same hood and shares the same four entry stubs. The cover is fixed during all chronological observations. It hides the actual tracks beyond the portals without hiding the stop centers.

## Verified proxy solution

In the private chart, lower row stops run 0–3 from left to right and upper row stops run 4–7 in the same signed frame. The full observation has one compatible sequence in a deliberately permissive enumeration of directed edges and waiting transitions. The target path is 0→1→2→3. The other path is 7→6→5→4. The target at stop 3 can reach **B and D**. The two U returns instead give paths 0→1→5→4 and 7→6→2→3, while preserving every chronological occupancy in the base. Stop 4 reaches **A**. The public names encode no private stop numbers.

The world checker records explicit paired acyclic-time itineraries, geometry of each rail curve, and continuous separation bounds. A pulse lasts eight seconds. A shared two-second acceleration and deceleration shoulder surrounds four seconds at cruise. This profile traverses the longest curved route at no more than 267 mm/s under a 280 mm/s capacity. The arrow-free direction choices stay feasible physically on both variant modules. Witness centerlines stay at least 383 mm apart after subtracting the two 102 mm body radii and conservative arc and sampling allowances. The drive's release-and-hold rule enforces the one-stop limit independently of time or speed.

The source script locates exposed stop and carrier centers in the retained RGB pixels, pairs them after a fit to the visible grid studs, and checks the solid rail-center strips in Image 2. Its shared bounded homography uses ±1.5 px calibration marks and ±2.5 px center marks. It reads the Image 6 pivot and tip and all four pad centers from their rendered regions. It then classifies each option independently by lower and upper squared distance and radius bounds. The geometry script, source script, and RGB audit bind to the same byte hashes. Bright swatch detection is a reproducible proxy annotation reader. Native Blender originals will need reviewed marks and physical projection uncertainty.

## Necessity controls

Each altered world admits a different answer. Six retained PNGs per omitted role match byte for byte, including the matched service frame when changing the initial identity or a time step. All omitted roles are also rendered independently. Available comparisons apply to this seven-role camera pool.

| Omit | Physical completion with preserved retained observations | Alternate answer |
| --- | --- | --- |
| 1 | Start the orange-ribbon target at 7 and the other at 0, then execute the same anonymous occupied stops. | A |
| 2 | Install paired left and right U returns under the same hood and follow the two valid return itineraries. | A |
| 3 | Start at 0 and 7. At the hidden tick take the outside bends to 4 and 3. Then reach 5 and 2, and end at 4 and 3. | A |
| 4 | Use the fixed through routing. Move the hidden tick back to 0 and 7, then around the outside turns to 4 and 3. | A |
| 5 | Leave the target stopped at 2 for the final pulse while the other moves from 5 to 4. | B |
| 6 | Install a shorter maximum extension with the same stowed arm and body housing. The midpoint reach to B disappears while the nearer D pad remains within the sweep. | D |
| 7 | Move only C's receiver head into the stable reach disk, under the unchanged opaque deck. | B, C, D |

The shortest intended solution registers both track side zones and the under-deck receiver layer. The ambiguous branch mapping and opposite-view surveys give **layout score 4**. Recovering a unique tracked stop across three transitions and carrying its uncertainty into four radial tests gives **query score 4**. The two scores are provisional until the native camera and evidence reviews. Catalog 27 uses bounded track motion to propagate candidate identities. The final queried quantity is horizontal arm reach, assessed separately for four centers.

## Production and Lean plan

Build the display as an operating model railway table with a low industrial mock-up, pale routed plywood, two dark-metal traction rails with wooden sleepers, circular low silver carriers with opaque body shells, recessed stop brakes and patchable maintenance rail modules. Both module variants share the entry stubs. Match closed hood images across the two variants with internal light seals or light isolation outside visible portal sight lines. Check projection and occlusion of curved paths with actual camera rays. Preserve full-body clearance around the 145 mm turns, four hood portals, and fixed scale pegs. Photos with an opened hood share the same apparatus reference marks. Use surveyed angled views or orthographic cameras as needed to make the two coordinate layers transferable. For any measurable crown height, use same-plane marks or propagate its parallax allowance.

The extended wand uses a stopped telescopic slide, centered swivel piston and red metallic tip, with a true horizontal pad target plane under the opaque deck. The deck is removable straight up from the locating bolts. Place supports outside the query sweep, retract the second tool when testing, and check that trim, bench structure and museum clutter do not intersect any query-plane sweep or reveal the installed connector. Add ropes, benches and framed exhibit labels fixed outside the motion and camera paths after checking the body and optical envelopes. Do not add captions identifying a route or carrier assignment to the primary images.

Lean can enumerate all no-pass endpoint assignments as a finite over-approximation under the public pulse rule, then prove the declared terminal unique in it. Verify each exact control itinerary and one-step feasibility. Use rail arclength upper bounds and per-leg spatial separation bounds on the true curved swept envelopes for physical witnesses. Encode measured stop and registration boxes from final original bytes as premises for a separate source theorem. The arm and pad-reading proof compares bounded squared distances with the squared maximum reach for each of the four choices. Matched alternatives tie each source role to a different answer. This is a proxy-level result pending native render, Lean and visual review.

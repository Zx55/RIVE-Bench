# Public 071 prototype

## Proposed question

If you try to open the laundry-room door to a right angle with the hall wall, what will it hit first?

- A. The wicker hamper.
- B. The wooden stool.
- C. The coat stand.
- D. Nothing before it reaches a right angle.

Choose one. The private base answer is B.

## Text prototype

The hall joins the laundry room through the reeded-glass leaf and the utility sink room through the matching solid leaf. The side entry turns off the east end of the hall. The laundry and sink rooms have the same floor finish, matching lower doors, and the same left-hinged outward swing as seen from the hall. Both leaves start 27° from closed. The washer identifies the laundry room. Which leaf it owns and whether that leaf sweeps into one of three ordinary furniture objects determine the outcome.

The task-relevant graph has the two rooms and their shared hall with one doorway per room. Only the target-room interface must be followed in the shortest solution through the explicit upper-panel match. The second room supplies an answer-changing alternative, and the jogged side entry supplies ordinary context. The floor plan and both arcs are in the private `prototype/plan_base.png`. The axes, poses, footprints, and cameras are in `world.json`.

| Proposed public position | Camera | Visible evidence and role |
| --- | --- | --- |
| 1 | `laundry` | The front-loading washer and the inside face of the same room's cream door. Its upper opening is filled with blue-green vertical reeded glass. No queried hall object is visible. |
| 2 | `low_leaf` | The wicker hamper is close to the cream door's lower panel. This is the adjacent utility sink room door. The crop shows the object and the shared lower panel design, and its upper panel is outside the frame. |
| 3 | `hall` | The wide view distinguishes the reeded and solid upper panels, shows each hinge against its jamb and the leaves already open into the hall, and shows the positions of the stool, coat stand, and hamper. Neither appliance is visible. |

The two-image subset is `laundry` and `hall`. The supplemental photo favors A because a hamper semantically belongs near laundry and genuinely lies in the nearby door's sweep. The solid upper panel above that hamper in Image 3 identifies the leaf as the adjacent door. Image 1 places the washer beside the reeded-glass leaf. A fourth `side_entry` photo increases place context. The proposed packet uses the three photos above.

## World verdict and margins

The laundry-room hinge is at (-1.68, -0.04) and its 0.96 m leaf opens from the wall toward negative y. The door centerline passes through the stool seat center, at offset (0.25, -0.70) from the hinge, around 70.35° from closed. That center is 0.743 m from the hinge. The photographed open angle is 27°, and the stool does not touch the door then. Its seat overlaps the door in height. Hardware protrusions and the furniture footprints are included when excluding other contacts. The wood seat can meet the advancing lower panel around 54° from closed. The shared object ordering follows once the stool is established as the only contact through 90°.

| Option | Plausible interpretation | Rejection or witness |
| --- | --- | --- |
| A | The hamper in the close photo sits in front of what looks like the laundry door. | It is beside the solid leaf. Its outer edge stays at least 2.69 m from the true hinge while the moving true leaf and handle stay within 0.97 m. The solid door does reach the hamper. |
| B | The reeded leaf sweeps toward the stool on the hall side. | A centerline pose between the photographed pose and the right angle reaches the seat center with over 0.21 m to spare along the leaf. |
| C | The coat stand is close to the left side of the reeded door. | Its entire silhouette remains more than 0.36 m west of the hinge, opposite the toe of this sweep. The door and handle extend at most 0.10 m to that side. |
| D | Clearance at the photographed pose appears to continue through the right angle. | The stool witness is around 70° and strictly inside the angular and radial bounds. A stool behind the arc would make D correct. |

The proof can avoid calculating the exact earliest angle. A pose through the center of the stool seat is a constructive hit, and the radial and signed lateral bounds exclude the hamper and coat stand over the full swing. Conservative tentative source bands put the stool center 0.20–0.32 m in the latch direction and 0.60–0.78 m into the hall, relative to the hinge. Together with a visible leaf length of at least 0.90 m and an initial opening below 45°, these give a strict interior witness. These source bands are provisional pending pixel review of the dressed frame. They can be estimated from the floor board orientations, the closed door span between casing posts, and the object contact points on the floor.

## Omission controls

The appliance control swaps the washer and utility sink between rooms. The hall, hamper crop, and side-entry view are byte-identical to the base. The moved washer is shown inside the solid leaf in the changed room view. A then replaces B. This witnesses the absence of the room match when Image 1 is omitted.

The clear-stool control moves only the stool 0.78 m farther into the hall. The room view and hamper crop are byte-identical to the base. The stool seat center moves to 1.50 m from the true hinge, exceeding the maximum moving door envelope even after allowing the stool's radius. D then replaces B. This witnesses the absence of the sweep judgment when Image 3 is omitted, even with the retained supplemental crop. The alternative furniture swap is a private geometry diagnostic with A as the answer.

## Private evidence graph

The washer and its enclosing doorway are the first visual constraint. Upper-panel identity transfers that doorway to the hall view. Hinge side, initial opening direction, and floor-relative positions constrain how the reeded leaf sweeps through the space. The separate geometric judgment decides what the reeded leaf can strike between its current pose and the right angle. Without the room view, either door can belong to the laundry. Without the hall view, the reeded door can either hit the stool or reach the right angle. The repeated lower panel alone does not distinguish them.

The minimal packet has two images, three necessary constraints, and one explicit physical correspondence. The natural stem is a single-choice easy candidate. Tentative structural values are B1, D1, J0, Q4, L1, and V0, yielding 135. The layout scoring treats the core solution as crossing the laundry–hall doorway with an explicit upper-panel match. The sink-room door creates the competing interpretation checked by the control.

## Prototype image review

The simplified RGBs establish the washer and panel match from opposite sides of the door. At 1060 × 760 the hinges, front floor seams, and three objects are distinguishable in the hall view. The coat stand is close to the left image edge. A 0.15 m target shift left in the final camera and a little clearance at the top will give it a complete silhouette. The wall return hides the hall obstacles from inside the laundry, and both rooms conceal their appliances in the hall view. The under-panel crop binds to the wicker hamper and lower rail while omitting the colored or solid upper field. The final dressing will add household supplies behind the washer, a distant wall shelf, baseboard joins, and a textured runner outside the sweep. Those props must preserve the two omission controls and remain outside the claimed door sweep.

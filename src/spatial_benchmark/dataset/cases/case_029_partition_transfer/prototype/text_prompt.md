# Survey marker across the partition

The question uses two near-broadside photographs of an opaque common partition. The front photograph locates an orange marker within one rail span. The reverse photograph locates four colored mounting plates. The task is to recover which back-side span shares the marker's physical position, carry over the position inside that span, and decide which plate is nearest along the wall.

Read the private layout along +x. The through-pier centers are P0 through P4 at 0, 1100, 3800, 5550 and 9100 mm. The near camera sees P0–P3. The reverse camera sees P4–P1 from left to right. The P1–P3 run is unique by its long and short gaps in reverse order. The orange marker is at x = 2000 mm on the first shared span in the base scene. The marker at x = 3100 mm in the twin remains on the same rail but makes the other plate on that rail nearest. The two pegs farther into the adjacent bay are substantive alternatives if a solver counts bays in unchanged screen order.

```text
receiver camera looks toward -y
view order:  P4 —— P3 —— P2 — green — blue — P1
                         red and yellow between P3 and P2

x axis:      P0 — P1 — orange — P2 —— P3 ——— P4
view order:  P0 — P1 — orange — P2 —— P3
survey camera looks toward +y
```

The floor-plan graph has the two workrooms as nodes with one shared partition interface. The query uses the opposite-face correspondence across this interface. The solver never follows a room-to-room walking route. The wall ends and the unused end pier on each side stay out of the eligible images. A single wall-facing original cannot supply both the marker and the receiver array.

The private design includes two matched omissions. With the marker view missing, move the marker into the adjacent rail span. With the plate view missing, slide two plates along their own rail. Both moves change the correct option and preserve the original on the opposite side. The same-bay marker shift verifies that matching the span alone cannot settle the answer.

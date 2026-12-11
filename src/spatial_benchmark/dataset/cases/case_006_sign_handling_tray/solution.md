# Mill sign handling tray solution

The base answer is **A and C**. The private socket-insert twin has answer **B and D**.

1. Images 1 and 2 both show the front of the same sign. The red diamonds identify the eyelet at one end and the beveled corner identifies the other end. When only the active hole supports the stationary sign, the center of mass lies along the direction of gravity below that hole. In each image, the cord runs along that direction. Imagine putting the two faces into the same upright orientation and transferring both cord lines onto one face.
2. The two lines cross around one third of the way from the end with the diamonds. Image 3 puts that end toward the tray's blue dot row, with the clipped corner toward the red triangle. The projected point is therefore on the blue side of the tray's midpoint.
3. Match the red triangle and blue dots in Images 3 and 4. The projected point lies between the straight guides for rails 4 and 5. Rails 3 and 5 bracket it and rails 4 and 6 also bracket it. The strips for rails 1 and 3 and rails 2 and 4 end before it.

The public setup fixes the sign level at the shown placement, so the question concerns the vertical line through its center of mass. Fitting rails leaves the weight line at the same tray point while the sign is held in that pose. The calculation uses the two chosen rail centerlines and strict geometric bracketing.

## Metric witness

In millimetres, the plumb traces in the upright sign frame satisfy `x + y = 920` and `83y − 33x = 24160`. Their unique intersection is (450, 470). The level dry fit applies `(1500 − x, 1100 − y)` to place the projection at (1050, 630). The steel mass and opaque shell retain their own geometry through the two suspended poses and the level fit. The rendered sign-to-tray rays sample the entire protected socket field. Both socket rows are in view in Image 4 and lie on opposite sides of the projected point along the length of the rails.

| Option | Nominal open interval in tray X | Verdict |
| --- | --- | --- |
| A | (880, 1170) | True |
| B | (300, 880) | False |
| C | (950, 1330) | True |
| D | (630, 950) | False |

The tray midpoint and the sign’s outline centroid both suggest B and D. The painted board is a hollow assembly with uneven internal mass. The relative directions of the two gravity lines locate its measured center. The minimum original-derived verdict margin for the four base options is 28.895 mm.

## Source constraints

The annotation transforms trace the corners and edges on the front of the sign and measure the centers of both cords. Each hanging photo supplies a constraint across the whole sign width. The lower edge and the unclipped long side establish the frame, with the artwork and clipped corner distinguishing the handed pose. The two overhead frames use separate metric rectifications bound by the colored tray inlays. The level sign front maps radially onto the tray datum through the normal camera. The assigned inset socket depth is carried as a separate position allowance. The projected Y interval falls between both sockets in each numbered pair, so the readout X at that Y lies in the hull of the two socket X intervals.

The private Lean instance stores the actual rendered source intervals and the exact world. It proves the hidden center bound by eliminating y from the two line equations, rejects the other sign pose using the visible clipped-corner and diamond order, and bounds the projected X before checking each rail choice for every admissible completion. It also checks that the exact world satisfies the source constraints.

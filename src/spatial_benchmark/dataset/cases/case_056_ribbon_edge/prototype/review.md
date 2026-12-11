# Candidate 017 · Ribbon-edge repair

Proposed package `case_056_ribbon_edge`. The reviewed five-picture prototype supported **A and D**.

## Physical setup

An exhibit conservator replaces edging tape between removable clasps on a closed fabric band. The upper and lower straight runs lie in parallel planes. The exposed return hoods bring the fabric from one run to the other around two end rollers. A smooth half twist is possible on the straight approach inside either hood. The left return preserves both sides in the base. The right return exchanges them. The exposed geometry in both housings is the actual flexible ribbon. It runs continuously through both mouth bars, with the ends of the local tracing colors visibly bordered by clean neutral fabric.

The four exposed ends of the two hood traces match the four ends of the straight surveys. Each mouth has a green end tab physically attached to the same transverse bar. One bore on the green tab identifies the left mouth and two bores identify the right one. The opposite end of the bar has a gray paired screw arrangement. The green side is fixed in the exhibit across upper, lower, left and right views. The lower survey looks from below so its green side moves to the other side of the picture. Its millimetre scale still increases from the single-bore to the double-bore mouth. Both green mouth tabs are visible in each close return view. The studio traces are local to that hood and stop at its bars. In a swapped return, the orange tracer meets the green upper tab and the blue tracer meets the green lower tab.

A crop could suggest a detached open strip because some of the edge beyond the roller is self-occluded. Each inspected return has two continuous neutral extensions passing under the same keyed bars that appear in the straight-run surveys. The short public premise specifies that these are runs of one closed band. The full straight ribbon edges span both keyed bars and show no twist between them. Within each return, the visible rim tracer at each mouth records the actual material edge identity. An arbitrary hidden half twist changing a connection would change the tracer found beside the same fixed green tab. Any unshown whole twist preserving both endpoint identities would preserve the connection inferred from the images. The two visible edge-length plaques already give the distances between the mouth planes.

## Shortest source solution

1. Use the matching green tabs to compare the two sides at both mouths of each return. The left preserves the green and plain sides. The right exchanges them. Following a rim around once therefore reaches the other apparent side of the upper run. Both apparent sides belong to one continuous rim.
2. Bind upper brass and lower silver clasps through the same left and right mouth keys. Each pair has one route using a single return whose connection matches both clasp sides. The opposite direction goes through three return sections and two complete straight runs, so it is longer than any available tape in the prototype.
3. Add the two clasp-to-mouth distances and the photographed return length. The detached tape is 1,150 mm long.

| Pair | Matched end | Length along the continuous edge | Worst-case guard across design bands |
| --- | --- | ---: | --- |
| A | Left, green to green | 902 mm | At least 223 mm of tape remains |
| B | Right, plain to green | 1,875 mm | Exceeds the tape by at least 694 mm |
| C | Left, plain to plain | 1,933 mm | Exceeds the tape by at least 758 mm |
| D | Right, green to plain | 1,001 mm | At least 118 mm of tape remains |

B and C belong to the same rim as their matching clasps. A connected-component test alone predicts all four. Taking whichever return looks closer from the two scale positions also predicts all four, since its nominal distances for B and C are 1,065 mm and 1,007 mm. In both cases the apparently closer return joins the wrong rim. Ignoring the visible exchange predicts A and C. Treating both return photos as symmetric camera flips also loses the phase change established by their fixed color and hole marks.

## Feasible counterworlds and numerical scope

| Withheld original | Change in the complete counterworld | Answer |
| --- | --- | --- |
| 1 | Add a half twist inside the left hood, preserving its 490 mm measured rim lengths and both mouth positions. | B, D |
| 2 | Remove the right half twist, keeping its 550 mm measured rim lengths and both mouth positions. | A, C |
| 3 | Move only the upper A clasp from 166 mm to 638 mm from the left bar. | D |
| 4 | Move the lower C clasp to the other side at the same longitudinal position. | A, C, D |
| 5 | Replace the 1,150 mm stock with the photographed 950 mm stock. | A |

The full RGB packet for each alternative was recomputed. All four retained images decode identically in each comparison. Both alternate return modes retain both physical keys and locally terminated colors.

An 80 mm semicircle and two straight approach pieces realize each return. The 104 mm wide ribbon is ruled across its width. When swapped, the upper approach rotates its cross direction from 0 to 180 degrees with zero end slope, then goes around the same semicircular roller. Its length is symmetric on both rims. In the untwisted return the extra length is twice the extension. In the twisted return it is one straight extension plus the arc of the corresponding helical rim. An independently checked numerical integration gives upper straight extensions near 119.34 mm on the base left, 100.91 mm on the base right, 60.71 mm on the reversed left, and 149.34 mm on the unturned right. Each realized length differs from its plaque by less than 0.01 mm in the private integration. The 160 mm gap between straight levels leaves at least 108 mm of upper ribbon and lower ribbon separation over the twisted extension. Copper and silver clasp locations in the survey sit well within the mouth planes.

The design allows ±3 mm on each full 950 mm straight run, ±5 mm on each clasp, ±7 mm on either return length and ±8 mm on the tape. Both 950 mm-control decisions retain at least 20 mm of guard at these bands. The path check admits either direction around either connected rim. In the odd case, a route using three returns already costs at least 3,343 mm before the terminal pieces are counted. In either even case, both compatible one-return candidates are tested, and the other edge component is disconnected.

## Production proof and image review

The native model should use separate physical sleeves over the same band and genuine masked crops of their inspectable geometry. Use a near-side survey position exposing both green tabs per return. Place longer neutral straight segments past the last colored pixels on both bars. Keep lower-run brass/silver indices accessible to a real underside camera and preserve the signed single/double ends. The ruler planes and tape endpoints must remain legible at model size. The cloth, roller, soldered sheet metal and rack hardware should be modeled as finite geometry. Fixtures and texture outside these roles carry no information about the other return.

Use the eight run-end nodes and an independently inserted clasp pair for each geometric query. Each accepted option supplies one certified route with total upper-bounded length below the stock’s lower bound. Negative options either have disconnected components or both simple route directions are lower-bounded above the stock’s upper bound. Lean can formalize the two direct return matches using an exclusive-or and prove the opposite-direction lower bound from the strip’s cycle structure. The admissible worlds use the local color/fixture matches and the independently measured interval bounds. Check exact world and per-option source verdicts, a realizable world for each source set, and one answer-changing held view alternative per omission. The present margins are design intervals from the RGB prototype. Native image calibration is a later gate.

# Under-sink drip plate

## Public draft

A drop starts at the center of the metal plate beneath the sink. It follows the steepest downhill line, then falls straight down from the edge. Which tub catches it? Choose one.

- A. The green tub.
- B. The blue tub.
- C. The terracotta tub.
- D. The cream tub.

## Private world

A shallow unlipped metal drip plate is mounted above four open storage tubs. Its center is halfway between the cabinet side rails and halfway between two matching transverse supports. The lower camera can register those supports with the tub mouths. The frame is level and provides the common room reference. A similar spare pan rests next to the sink in a different pose.

Use the plate center for the plan origin, x toward the right cabinet stile and y toward the back rail. The plate runs from -0.35 to +0.35 m in x and -0.25 to +0.25 m in y. Its height is an affine plane with slope (-0.16, +0.06). The descent vector is (+0.16, -0.06). It reaches the x=+0.35 edge at y=-0.13125 m before it can reach the front edge. The right-front green tub has mouth x in [0.24, 0.46] and y in [-0.205, -0.035], so the drop has at least 73 mm of inner margin. The base answer is A.

Each alternate mouth is the reflection of the green mouth across x=0, y=0, or both. Blue is right back, cream is left front, and terracotta is left back. Swapping the depth grade changes the answer to blue. Swapping the width grade changes the answer to cream. Swapping both gives terracotta. The corresponding inverted height planes pivot about the visible edge in the retained orthogonal grade image, so that edge and its grade remain fixed.

## Proposed evidence

| Camera | Visible role | Gate |
| --- | --- | --- |
| Front edge | The target's straight front lip against the fixed horizontal cabinet rail. The right end is lower by 112 mm. The front aperture hides the side edge and the drop zone beneath. | The matching depth counterfactual must preserve the visible front profile. |
| Side edge | The target's right-side lip against the level base rail. The front end is lower by 30 mm. The side access gap hides the other cross section. | The matching width counterfactual must preserve the visible side profile. The 30 mm difference must remain conspicuous. |
| Lower cavity | The four open tubs and recognizable fixture corners that register the rail rectangle. The camera is below the plate and does not provide the two grades. | The two grades together locate the drop against the tub mouths. A source-only reviewer can find each quadrant from the lower photo. |
| Spare close-up | A tilted cream-metal pan with an opposite front/back slant and similar local brushed finish. Its stamped round corner and surrounding upper ledge distinguish it from the straight plate below the sink. | The crop is an observation of the same scene. The extra cannot supply an independent route to the verdict. |

The angle control is independent of the tub geometry. With one grade sign missing, the retained measured edge can agree with placements that send the drop to different tubs. Final edge-view occlusion and control RGBs will test this claim.

## Reviewed simplified RGBs

The front image shows a 112 mm fall across the visible metal lip against the cabinet crossbar. The side image shows a 30 mm fall toward the open front, with the level lower rail next to it. The warm front rail and dark rear rail are also visible in the receiver image. Four metal support ends mark the corners of the plate's plan, so the receiver view binds both directions before the path is compared with the tub mouths. The spare pan's rounded fitting, separate worktop and plant pot locate it away from the sink. Its downhill pitch points the opposite way in depth and would suggest blue if it were treated as the sink plate.

Proposed release order is front grade, spare pan, side grade, receivers. The sufficient originals are positions 1, 3, and 4. Reversing depth about the front edge gives B and preserves every retained prototype PNG exactly. Reversing width about the right edge gives D and preserves every retained prototype PNG exactly. Swapping the green and blue tubs gives B while preserving both grade images and the spare crop. The private `prototype-receipt.json` has the hashes and first edge intersections.

The shortest source-only path registers the width grade to the front-to-back orientation and registers the side grade to the same cabinet. Combine the two signed grades and project their ray to the plate edge. Then transfer that exit vertically to the visible mouths. The proposed structural profile has two signed directional bindings, a derived slope vector, a local ray and mouth test, no regional interfaces, and three sufficient photographs. The prototype uses simplified level orthographic views to keep the directional strips easy to audit. For a dressed pass, keep the observable strip framing and add enclosure, trim, and ordinary stationary sink supplies clear of the ray.

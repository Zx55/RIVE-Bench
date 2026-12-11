# Nursery shade fraction prototype review

The item predicts coverage on four nursery propagation beds after fitting two opaque, level shade boards. The post image provides the sunlight direction to use for the prediction. The survey bed image predates fitting, so it shows all bed surfaces and their site datums without showing the final shade. The installation and measurement views show the two boards at their relevant fitting stages.

## Source chain

| Source photo | Required geometric observation |
| --- | --- |
| 01 | The known-height test post, its ground foot and the end of the post's straight shadow, within the signed site grid. |
| 02 | All four upper board corners and plumb posts, the upper elevation and the registered floor grid. |
| 03 | The lower board in its starting check position, its different elevation and the two permitted stop centers along the same horizontal guide. |
| 04 | The silver tongue fully seated in the left stop, beside the visibly open right stop. Only the fitting is exposed. |
| 05 | The four marked bed rectangles photographed from above before deploying either board. |

The ground chart is a physically marked paved site grid. The vertical pucks and plumb posts in the boards' measurement photographs align the pictured elevated rectangles with their ground coordinates. The lower board is pictured in its check position, and its keyed beam keeps orientation as it slides to the engaged seat. The fixed frame colors and stop signs tie that fit to the same rail stops in the adjustment photo. Both candidate stops fit the dimensions before reading the close-up. By design the photograph of the occupied seat shows both physical mouths and the engaged metal tongue in each alternate fit.

For the held test sun, divide the horizontal vector from the upright post's foot to its shadow tip by the post height. The resulting signed displacement per unit height applies to both boards. The pictured upper and lower elevations are 2.64 m and 1.19 m. Those unequal elevations produce different displacements. Using the undisturbed board outlines as shade instead changes the answer. Remove double counting by subtracting the rectangle common to both projected shadows and the bed.

## Area and failure modes

| Bed | Shade from upper board | Shade from lower board | Shade from either board |
| --- | --- | --- | --- |
| A | 81.8% | 26.9% | 81.8% |
| B | 38.5% | 21.9% | 38.5% |
| C | 38.7% | 37.3% | 61.6% |
| D | 18.1% | 30.3% | 36.8% |

A and C exceed half. The two independently measured contributions to C are each below half. B's first two columns sum to more than half, but its lower shadow already lies inside its upper shadow in that bed. Predicting either board independently, adding their contributions directly, or leaving the boards vertically above their shade all lead to a different result. The guards in `metric-audit.json` add independent planar edge uncertainty, tolerances in illumination and height, and both photographed stop-location errors to the lower translation. The guards use inside and outside footprint rectangles around each shadow and bed, establishing a conservative bound without depending on a near-half result.

## Physical alternative photographs

| Photo omitted | Change outside the available evidence | Answer |
| --- | --- | --- |
| 01 | Hold a different measured sunlight direction in the post fixture. | C |
| 02 | Use a broad replacement upper board. | ABCD |
| 03 | Fit a smaller lower board with the same key origin. | A |
| 04 | Engage the stop farther east. | ABD |
| 05 | Move the unpictured bed C farther north. | A |

The photo staging conditions hold across all control worlds. The nursery fence and paving are the same. Only the post shadow is present in the sun source. Each board is photographed for its geometry during fitting, and the close-up exposes just the fitted rail. The bare-bed photograph is separate, so no changed shade footprint leaks into its view. The native rendering plan will use the same partial capture stages and prove the actual visible plane chart and sun projection bounds.

## Distinction and check plan

The light direction is measured independently from a post shadow. This case projects two physically separated horizontal boards at unequal elevations, then tests the partial area of their union on measurable beds. Cover footprints in the earlier archive case are opaque static overlaps already tied to a plane. Here the projection and the occupied stop both change the area verdict. Its geometry also differs from a single ray intersection or an entire object fit. Kernel verification can bound clipped rectangle side lengths with min and max, multiply nonnegative lengths, and subtract the common area once. Whole-box positive guards for both coverage and deficit will be checked against each original option.

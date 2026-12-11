# Source-only solution

Image 1 shows a chalked unmounted cover. The post in image 2 rises 2 and casts a shadow run of +4, so a point at height Z has a signed floor back-projection `X'=X+2Z`. Image 3 independently gives the floor shadow footprint `14<X'<30`. The coplanar receiver strip rows lie within the awning's transverse span by the question premise.

Image 4 shows the fitted deck with support points `(X,Z)=(10,2)` and `(26,4)`. It has height `Z=2+(X−10)/8`, making `X'=1.25X+1.5`. Apply this map to both endpoints of each strip in image 5. The map is affine and preserves the interval between the endpoint values.

| Strip | X extent | Floor back-projection extent | Full shade |
| --- | --- | --- | --- |
| A | [7,8] | [10.25,11.50] | No, before the shadow |
| B | [12,14] | [16.50,19.00] | Yes |
| C | [19,25] | [25.25,32.75] | No, far edge beyond the shadow |
| D | [17,19] | [22.75,25.25] | Yes |

The public answer is **BD**. Using only the pivot's height would incorrectly admit C, as would checking its center instead of both endpoints. The level private strut control gives **BCD**.

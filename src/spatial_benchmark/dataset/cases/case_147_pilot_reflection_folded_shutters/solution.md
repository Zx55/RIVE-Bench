# Source-only solution

Read the upper test eye at (0,0) and emitter at (12,12) in image 1. The physical sampled spot in image 2 is (6,2) on the reflected line toward the test eye. Image 7 supplies the angle and the finite Y limits of the actual pane. With mirror plane `X−Y=k`, the reflected image of the emitter lies at `(12+k,12−k)`. Matching its slope to 2/6 gives k=6. The free offset is an inferred geometric quantity. Image 4 is a disconnected test fixture.

Image 3 establishes the four lower pairs with each eye on X=0 and each tag on Y=20. For a pair with eye coordinate e and tag coordinate t, unfold the tag to `(20+k,t−k)` and let `m=(t−k−e)/(20+k)`. The eye leg passes X=4 at Y=`e+4m`. The actual return leg reaches Y=10 at X=`k+e+(10+k)m`. The finite pane restricts the reflection coordinate Y=`(k+e)/(1−m)−k`.

| Pair | Entry Y | Exit X | Reflection Y | Through both shutters |
| --- | ---: | ---: | ---: | --- |
| A | 0.462 | 13.846 | 4.400 | Yes |
| B | 0.000 | 6.000 | 0.000 | No, exit |
| C | 2.462 | 9.846 | 3.043 | Yes |
| D | 7.231 | 10.923 | 5.742 | No, entry |

Image 5 sets the entry opening to `−4<Y<4`. Image 6 sets the exit opening to `8<X<16`. The physical pane spans `−12<Y<9`. The public key is **AC**. Ignoring the entry gives ACD, while ignoring the exit gives ABC. The physical alternate spot is (6,−2). Recovering the offset k=24 gives **BC** with the lower stations and shutters unchanged.

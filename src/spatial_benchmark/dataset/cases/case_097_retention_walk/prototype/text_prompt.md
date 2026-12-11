# Retention-court walk

## Candidate

When the pump holds the water at the black line, which lettered pads can you walk to from the white start without crossing a submerged walkway? Water fills every connected basin whose intervening sills lie below the held line. Walkways marked with a basin’s inset color are submerged exactly when that basin fills. Select all that apply. One or more choices may be correct.

Options are Pad A, Pad B, Pad C and Pad D.

## Private text prototype

The model yard has an inlet basin S at elevation reference zero. Six covered arches connect basin pairs S–B, S–C, B–D, B–E, C–D and C–E. Their sill heights are 2, 5, 5, 3, 2 and 5 on one full height ladder. The held line is 4. Water reaches S, B and E. Every evaluated edge has at least one whole tick of separation from the waterline. The two banks use complementary notch and paint keys. The docks expose continuous spans with no diagonal transfers between overlapping boards.

```text
Hydraulic edges           Pedestrian edges and color marks

S --2-- B --5-- D          White --C-- West --E-- Pad A
|       |       |             |         |    --C-- Pad D
5       3       2             B         D
|       |       |             |         |
C --5-- E       C           East --D-- Pad B
                             |
                             B
                             |
                           Pad C
```

The hydraulic and walking edges form separate nets. Start reaches West along C and East via the D transfer. Pad A needs an E span. Pad B uses D after transfer to East. Pad C uses B. Pad D can be reached along C. The answer is BD. Directly taking the nearest approach to East would miss B.

Image 1 shows the basin rims and the six covered links, with marker plaques at both visible ends. An inclined channel inlet locates S. Images 2 and 3 show square-on views along separate inspection recesses, revealing the keyed sills against a shared ladder. Image 4 is a plan of the dry state with the walkways and landing labels, blue-green railing identity swatches, and the same material keys as the basin rim insets. Image 5 shows the black target line and the fixed ladder with a narrow cap above zero. The released full set can also include a side photograph of a disconnected display access stair. Its black-and-yellow temporary fence marks that it cannot connect two mounted spans.

A hidden high version of the circle-marked S–B sill disconnects S and makes every pad accessible. A high version of the B–E sill lets A be reached alongside B and D. Seeing the first rank of inspection cuts alone does not determine either result. A visible late inspection shelf changes the interpretation of fill height without changing the walkway dry scene. The four option proofs enumerate reachability in the exact layout and for the finite edge state implied by the source. The separate source certificate checks that every sill stays at least one pitch to one side of the upper held line before classifying edges.

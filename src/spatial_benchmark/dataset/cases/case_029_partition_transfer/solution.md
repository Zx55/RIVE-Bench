# Survey marker across the partition

**Answer B, Blue.** Images 1 and 2 photograph opposite faces of one straight partition. The piers are equal-width through members. Both views include the same three consecutive piers, but the camera looking at the reverse face sees their order from the other direction.

1. In Image 1, find the widest fully visible gap and the shorter gap immediately to its right. The broad front pier faces stand around x = 340, 846 and 1175 pixels across that run. In Image 2, beginning at the right-hand pier and reading to the left, the corresponding piers stand around x = 1219, 833 and 583 pixels. In each photograph, the widest gap in this matched triple is the span between the first and second pier when traveling in the direction of Image 1's screen-right. On the reverse face that span is the rightmost complete bay.
2. The orange center sits about one third of the way across its span from the pier on its left in Image 1. When you transfer it to the other face, that same pier is on the right of the corresponding span. The wall normal leaves the along-wall position unchanged. The transferred point therefore lies about one third of the way leftward from the rightmost pier in Image 2.
3. The Blue plate is close to the right side of this bay, near x = 1141 px. The Green center is near x = 919 px. The transferred point is around x = 1090 px, farther to the right than the midpoint of the Green and Blue centers. Red and Yellow lie outside this bay and farther away.

The alternate survey image places the marker closer to the other end of the very same span. The receiver original is byte-identical. Transferring the new position puts the exit closer to **D, Green**.

## Original-grounded bounds

The checker uses the four original edge crossings around each gap. Their projective cross-ratio gives the squared spacing in units of the common pier width. Only one reversed triple passes the interval agreement test. After registering the triple, the checker switches to a coordinate from the matching physical edge of the first pier to the corresponding edge of the second pier. It measures all along-wall positions in thousandths of this same span. The measured pier widths bound the 1D perspective correction. The hardware centers include a separate allowance for their small depth offset from the exposed pier faces.

| Read | Base interval in thousandths of the shared bay |
| --- | ---: |
| Marker projection | 344–444 |
| Red center | 1160–1311 |
| Blue center | 208–322 |
| Yellow center | 1383–1731 |
| Green center | 785–880 |

Even the largest admissible separation from Blue is 236 thousandths of the bay. The nearest possible Green position is 341 thousandths away. The worst-case lead is 105 thousandths, or about 284 mm in the authored world. In that world, the normal preserves x = 2000 mm and the respective Red, Blue, Yellow and Green distances are 2230, 380, 3040 and 1180 mm. The ground-truth lead is 800 mm. The twin's original-derived lead is 200 thousandths of the bay. Lean establishes each accepted and rejected option over the declared intervals with an explicit consistent world witness.

## Original count and difficulty

The authored packet uses two images. Image 1 supplies the marker and its adjacent pier pair. Image 2 supplies the corresponding frame in reverse order and the plate intervals. One compatible physical alternative with a different answer is rendered for each omission, holding the retained view fixed. The layout score is 2 for one required interface joining two room-side zones. The query score is 2 for transferring the within-bay longitudinal coordinate and comparing four local distances. The preliminary sum is 4.

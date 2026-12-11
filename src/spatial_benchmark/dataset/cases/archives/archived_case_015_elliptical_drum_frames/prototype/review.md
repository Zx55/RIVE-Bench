# Prototype and source review

The production render shows the whole projected drum section and the badge at each source station. The hull is an opaque 192-sided cylinder with the appropriate ellipse matrix. The source verification independently estimates widths from raw silhouette pixels, recovers the matrix, and propagates the uncertainty of the measured angles into both support constraints. Frame margins were widened to remain stable after that propagation.

## Smallest sufficient source set

- Without Image 1, an alternative locked drum and swapped station correspondence produce the same individual silhouette widths but change which keyed frames clear.
- Without Image 2, a buttoned drum with a smaller axial width and compensating ellipse shear keeps the other two widths fixed and admits A.
- Without Image 3, increasing only the orthogonal width while preserving the other two width surveys removes B.
- Without Image 4, reversing the ellipse shear preserves horizontal and vertical silhouettes and removes D.
- Without Image 5, replacing only collar A with a larger manufactured opening lets it clear without changing the keyed directions or the drum.
- Without Image 6, installing D with the opposite diagonal instead preserves its dimensions, but its first rail now cuts across the major width.

## Supplementary photograph

The stored spare profile uses an amber badge without a matching colored width rail. Its different shell does not measure the installed drum.

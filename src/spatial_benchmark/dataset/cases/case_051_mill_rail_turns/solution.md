# Mill rail turns solution

**A, C, and D** admit the turn. The rail tips lie 1.82 m and 2.58 m from the same bench index, giving a 4.40 m axis.

The end poses alone cannot decide the passage. The rail has to fit through an entire range of oblique orientations. In a square-nosed turn with arm widths `a,b`, the longest available chord at a normal turn angle is `a/cos θ+b/sin θ`. Cutting the inner nose back by `c` along both arms gives an additional `c/max(cos θ,sin θ)`. The rail must clear the smallest of these spans through the turn. A motion in the opposite direction must meet a positive-slope diagonal, which cannot span the two distant arms.

The angular bottlenecks of A, B, C, and D are about 4.72 m, 4.14 m, 5.27 m, and 5.19 m. A, C, and D retain clearance with the finite-width rail. B and C have the same arm widths. C can turn because its clipped nose makes room in the elbow. B can even fit at 45 degrees, but it fails at about 63 degrees. D's larger diagonal clip provides enough turning room despite its narrow arm.

Proof scope. Lean checks the signed angular cell inequalities and the all-senses obstruction for B. The reduction from continuous pose paths to those cells is an independently reviewed geometric premise.

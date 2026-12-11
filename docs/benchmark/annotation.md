# Annotating the shortest spatial argument

Annotate the shortest supported argument from the reviewed originals. Name the physical state that each operation recovers, the evidence that fixes it, and the final predicate. Use the six structural-v2 components and caps in the [difficulty rubric](README.md#difficulty-scores-and-tiers).

## One transition per recovered state

Write the input state and a named output before assigning serial depth D. Group calculations that map the same object or arrangement into the frame used by the downstream reasoning. A chain of rotations, sign changes, origin shifts, and unit conversions contributes one transition when only its composed mapping is used. An intermediate frame earns a separate transition when an independent observation has to be interpreted there or an answer-bearing physical state must be recovered and used there. Repeating a computation for A–D earns one transition at most. Directly reading a marked position or matching an explicit identifier is an observation. The longest dependency chain between recovered states supplies D.

Mark where the final predicate starts. If the observed or recovered states already specify everything needed to evaluate it, projection roots, intersections with fixed boundaries, distances, clipping, and comparisons used only to return the choices belong to Q. The same calculation may be written as a formula, an interval test, or a sequence of numerical steps. Its component assignments follow its role in the argument.

## Independent evidence joins and competing bindings

Count one J for a pre-query state only if at least two evidentiary branches independently constrain it. Name the branches and the shared state. Remove one branch at a time while retaining the others. For each branch, record a feasible completion or a verified option flip through that state. Split coordinates or transform factors can qualify when the branches constrain their components independently. Two computed results copied or derived from one observation share that branch. Group all witnesses for the same recovered state under one J. A joint test of already known constraints belongs to Q. If a witness is missing, record the uncertainty and give the proposed join zero provisionally.

Count A for a genuine choice between plausible correspondences or installed configurations that fit the same still-available positive evidence. Name the competing match, the option it changes, and the visible selector. Treat different values of a missing parameter in an already fixed correspondence as omission witnesses for J where applicable. A candidate must have positive support from the remaining evidence to count as a competing binding. Repeating the same binding decision across options counts once.

## Task-relevant physical interfaces

Give each counted L interface a physical identity and a role on the shortest argument. Count traversed or encountered apertures, separating faces, turns, active junctions and reflecting surfaces when the relevant object, ray or flow must cross, turn at, reflect at, or be blocked by them. Count the same interface once across different candidates and directions. Count entry and exit separately when two distinct physical openings or separating faces are visible and necessary. Treat a single marked operating span as one region. Its endpoints are separate interfaces only if separate physical structures cause distinct crossings. A ruler, coordinate origin, projected equality line, choice label, zone endpoint, or facing test adds zero by itself. A geometry boundary used only as a static comparison limit or support-plane test contributes to Q.

## Worked examples

| Item | D and A | J | Q and L | Score |
| --- | --- | --- | --- | --- |
| 236 · Bearing screens | Image 3 fixes the seated quarter-turn and Image 4 fixes the back-face X reversal. Compose them once to express a head in the screen frame. Only the composed mapping is used, so D=1. Missing one factor permits another value of the same mapping; A=0. | The two independent observations constrain that same effective mapping. The straight-key completion yields A with the survey held fixed. The front-face completion yields D with the seat held fixed. The measured combination yields BC, so J=1. | Apply both signed half-plane tests in Q=2. The heads are tested for direction at their seats, so they do not travel through either screen and L=0. | V=2, total 61 |
| 198 · Perspective order during a walk | The camera aim, walks and marker centers are given in the same marked frame. The two projected equality lines can be derived separately or evaluated directly as signed order changes along each walk. Both are internal calculations of the final path predicate. D=0 and A=0. | The marker positions supply known inputs to the final test. No common hidden state is recovered before the test, so J=0. | The answer depends on an interior excursion: checking endpoints alone yields ABCD instead of ACD. Q=3. The equality lines lie in a projection calculation and no physical aperture is crossed, so L=0. | V=1, total 33 |

Geometric judgment levels and view counts continue to follow the structural-v2 rubric. Keep exact packet versions, annotation judgments and same-format model outcomes distinct in reports.

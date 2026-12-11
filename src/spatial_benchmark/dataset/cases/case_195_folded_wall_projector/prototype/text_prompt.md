# 290 · Folded Wall Projector

**Proposed package** `case_195_folded_wall_projector`. Intended hard, multi choice.

**Question** Which marked tape runs are lit along their entire length by the point projector after the test card is removed? Select all that apply.

- A. Tape A
- B. Tape B
- C. Tape C
- D. Tape D

## Geometry and paired control

Point emitter at X=0 public or X=−1 alternate, lateral 0. Gobo X=2, open across Y from −1 to 1. Calibration card X=4 lights width 4 or 10/3. Post faces 4.97/5.03, Y=[1,1.6]. Tape bodies have ±0.03 transverse width in the section, on X=8 and X=12 wall planes plus connecting return faces. A runs (8,−3.4)→(12,−4.8), B (8,−1)→(12,−.3), C (8,.8)→(8,3.1)→(12,4.6), D (8,2.68)→(12,3.72). Public AB, alt BD. Checking only tape endpoints yields ABC; never applying cast shadow yields ABCD. Each ray ratio along any affine face is monotone, so signed envelope endpoints or shadow-interval intersection provide finite witnesses.

## Camera roles

1. A calibration-stage close photo shows gobo width 2 and a focused footprint width 4 on the registered test card; its two fixture rails show which distances have to be paired.
2. Receiving gallery corner views show four tape courses crossing both actual white surfaces, including C's transverse course between two clear ends.
3. An oblique projector booth side photo locates the fixed gobo depth and separately constrains the black post's finite width, both faces, and position.

Supplementary view. Wall switch and separate unused bulb clipped out of alignment with the gobo, with the same backdrop finish. The prerelease control and private review rays remain outside the solver package.

**Private authoring records** The initial numeric checks and draft cameras are archived under `work_dirs/runs/benchmark-300/authoring/b/290/checks.json` and `work_dirs/runs/benchmark-300/authoring/b/290/visual-prototype.png`. The final reviewed originals and checked scene are recorded in that same run directory.

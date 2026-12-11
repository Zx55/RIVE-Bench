# 287 · Thin Lens Stencil Focus

**Proposed package** `case_192_thin_lens_stencil_focus`. Intended medium, multi choice.

**Question** Which screens can catch the entire stencil image in sharp focus when slid along their own rails? The centered lens is thin, and the stencil and screens are perpendicular to its axis. Select all that apply.

- A. Screen A
- B. Screen B
- C. Screen C
- D. Screen D

## Geometry and paired control

Calibration conjugates are 12 and 6, or 12 and 4 in the alternate. This gives f=4 and 3. The actual stencil is 9 in front and 3 high, giving focus distance 7.2 and 4.5, respectively, and image heights 2.4 and 1.5. A rail [4,5] height 2.0, B [6.5,8] height 3.2, C [6.5,8.5] height 1.9, D [8.4,9.4] height 3.5. Public B, alternate A. Focus-only shortcut BC. Public and control valid inequalities have spare clearance at least 0.5.

## Camera roles

1. A working calibration record shows distance between the lit calibration plate and the lens, and a genuine sharp pattern at the registered focus position.
2. A second side crop shows the evaluation stencil height and its lens spacing without the corresponding projected image.
3. A wide screen rack crop shows paired stops and usable vertical apertures for all screens.

Supplementary view. Spare tilted packaging frame propped beside the rail rack with different finish and no option tag. The prerelease control and private review rays remain outside the solver package.

**Private authoring records** The initial numeric checks and draft cameras are archived under `work_dirs/runs/benchmark-300/authoring/b/287/checks.json` and `work_dirs/runs/benchmark-300/authoring/b/287/visual-prototype.png`. The final reviewed originals and checked scene are recorded in that same run directory.

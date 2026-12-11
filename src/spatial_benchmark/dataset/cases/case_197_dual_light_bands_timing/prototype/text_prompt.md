# 292 · Dual Light Bands Timing

**Proposed package** `case_197_dual_light_bands_timing`. Intended hard, multi choice.

**Question** Which marked strips are completely lit by both lamps at the same time before the shared stop? Each shutter moves steadily. Select all that apply.

- A. Strip A
- B. Strip B
- C. Strip C
- D. Strip D

## Geometry and paired control

Wall lamp centers L=−2+2t and R=5−1.5t with half-widths 2 and 1.7. Control uses R=1−1.5t. The rail stops at t=3.2 in both. A=[1,2], B=[−.9,.3], C=[3.1,4.2], D=[.1,3.9]. Public A, alternate B. Center-only ACD. Test intersects independent affine eligibility windows with travel. D's 3.8 span exceeds the narrow lamp's 3.4 maximum illuminated length; choosing an individually valid but non-overlapping time would admit C. Distinct lamp heights and isolated shutters project both bands onto a common receiver; calibrate their heights/ranges at both wall-edge points for each candidate.

## Camera roles

1. An optics-rack side photo shows two baffled point lamps and their individually driven gates at distance 4, then common wall at 8. Both slots span receiver height in their separate ray planes.
2. A mechanical shutter-drive close photo shows installed stops, signed direction and paired timing ticks, with given common one-second interval.
3. A wall square-on image shows all four marked strips against a shared horizontal reference without either working lamp turned on.

Supplementary view. One parked warm test light in a capped and visibly separate holder, near the same control cabinet. The prerelease control and private review rays remain outside the solver package.

**Private authoring records** The initial numeric checks and draft cameras are archived under `work_dirs/runs/benchmark-300/authoring/b/292/checks.json` and `work_dirs/runs/benchmark-300/authoring/b/292/visual-prototype.png`. The final reviewed originals and checked scene are recorded in that same run directory.

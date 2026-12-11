# 286 · Parallel Glass Receiver

**Proposed package** `archives.archived_case_116_parallel_glass_receiver`. Intended medium.

**Question** Which test beams pass the guard and hit the green strip? Test each socket separately. The beams start parallel and cross the same plane-parallel glass cell as the pilot beam. Select all that apply.

- A. Beam A
- B. Beam B
- C. Beam C
- D. Beam D

## Geometry and control

The tested cell's outgoing beam is parallel to its incoming beam with unknown lateral displacement. The pilot follows slope 3/4 in air, 2/5 in the fitted glass and exits X=6 at Y=3.1 after entering at (2,1.5). Thus normal displacement is −1.4 tick relative to pure air. The alternate glass calibration exit occurs at Y=3.7, giving −.8 tick. Corresponding indices n≈1.62 and 1.245 are plausible for a denser glass and clear optical fluid cell. The prototype's calibration trace endpoints alone determine displacement.

At guard X=8, actual crossings Y=(4.6,5.4,6.3,7.4). Receiver X=12 adds +3. The lane must fit in guard (4.9,8.8) and green band (6.7,9.6), equivalent to gate interval (4.9,6.6). Public BC, alternate AB. Minimum signed margin .3 tick. No-refraction shortcut gives A, no guard ABC, no receiver BCD.

## Camera roles

1. Color-coded pilot trace records incident/exit points on glass and confirms outgoing direction. All bracket depths share one registered grid.
2. Photo of emitter tray shows four sockets against the same Y datum and facing direction.
3. Independent view of both guard opening endpoints and registered receiver green strip. Record slab thickness for each finite edge, if used.

Supplementary view. A parallel empty carrier recently removed from the optical bench; matching thickness and tint, but no fitted silver frame or active pilot trace.

Preferred physical implementation has four live source apertures in one x=0 plane, parallel cell normal +X, and witness plates at different points along the pilot line. Do not draw outcome rays in public gate views. Use actual air/glass Snell propagation or measured offset witness from a calibrated light guide.

**Private authoring records** The initial numeric checks and draft cameras are archived under `work_dirs/runs/benchmark-300/authoring/b/286/checks.json` and `work_dirs/runs/benchmark-300/authoring/b/286/visual-prototype.png`. The final reviewed originals and checked scene are recorded in that same run directory.

# Resin section production review

The five production originals show a 240 by 240 by 320 mm three-piece resin assembly in a machined steel jacket. The originals are 01–05 in the frozen release. The CPU Cycles scene uses procedural meshes and materials. The three port faces show a continuous ruler blade and opaque circular bores. The saw face shows the brass tip and the same height scale. The top face shows the four scribed rectangles, a square graduated perimeter, and the registered round, square and diamond brass keys. Recesses, hardwood worktop, rubber mat, steel setup blocks and fixture screws occupy the same physical world across the captures. The five originals are both the sufficient subset and the full proposed packet.

The four face cameras are orthographic at 1230 × 1450 and the plan camera is orthographic at 1600 × 1390. The final palette has matte jacket and bore surfaces with contrasting blue, clay and ivory, a slate template with light engravings, and broad off-axis fill. Received side images show all four color cores and brass keys with room around the witness strip. Reviewed model-size previews preserve the color groups, principal ruled numbers, and all outline and key identities. The closed bridge shoulders close the initial narrow visible gap between each bore collar and its insert.

## Measured source and kernel check

A separate RGB decoder reads seven numbered reference ticks per side, each material core and its footprint, the pointer tip, the plan's four bright border lines, its three brass keys, and the centers of the four rectangle outlines. Its inputs consist of the final PNGs and manually identified native-pixel search windows. The decoded height is 8.79995 local units. The rows fix the three clay–blue brackets to roughly 2.26–2.82, 5.26–5.82 and 8.47–9.03 units including the metrology allowance. The blue–ivory brackets are 5.30–5.86, 8.30–8.86 and 11.97–12.53. The independent plan/ruler decoder uses a 3 px allowance with additional extraction and fit allowances before rounding out. Comparison against evaluated geometry verifies that every source-height interval encloses the actual CNC location. The outline centers are within 0.022 local units of their evaluated coordinates.

The source chart propagates outward exact rational barycentric bounds with positive frame determinant. The determinant is multiaffine in individual raw coordinates, so positive extrema at all corners fix its sign throughout the input box. Conditional on this sign, each coefficient is a linear-fractional function in any single coordinate when the others stay fixed. Its numerator and denominator are affine in that coordinate. Such a ratio is monotone or constant on the entire coordinate range, so repeated coordinate extrema give the exact enclosing corner search. Its outward coefficient bands preserve all actual endpoints and also allow extra independent weights. Lean 4.19 checks signed products and their extrema, two seam margins per witnessed endpoint, and missing-side exclusions over every admissible rational scene in those bands. Convexity extends the witnesses to a continuous blue segment. The two negative endpoint bounds exclude every continuous interpolation on the missed edge. The base minimum production interval margin is 0.13027 local units, about 2.61 mm after uncertainty. The world and source answers are **B, D**. The corresponding fully observed alternate casting is **A, B, D**.

Each authored wedge is a solid bounded by two flat four-vertex surfaces and its side faces. All evaluated mesh vertices agree with the rational world geometry to 1 micrometre. The signed affine seam distance exceeds the maximum change over each complete circular port footprint, and a center ray and 24 near-perimeter rays hit the recorded wedge on each port in each production control. Lean checks the four outer corners of every solid for seam order, feasibility and exact four-option truth.

## Production omission controls

All five cameras were rendered in all six physical worlds, for thirty CPU Blender renders. The alternate round face also has a shifted matched pair of upper ports so the alternate is fully determinate from its own originals. The square and diamond controls move the specified lower seam while fixing the other two seam heights. The datum control moves only the index. The plan control uses a second scribed layout turned by 180 degrees under the original fixed keys, with upright letters. No additional originals are in release.

| Omitted original | Alternate answer | Sole visible changed feature |
| --- | --- | --- |
| 01 | A, B, D | Shifted upper seam and its two bracket ports on the round face |
| 02 | B, C, D | Changed material through lower ports on the square face |
| 03 | B, C, D | Changed material through lower ports on the diamond face |
| 04 | C | Pointer at height 10 |
| 05 | A, B, D | Rotated scribed plan under the fixed keys |

The production audit measures all twenty-five baseline-to-control RGB comparisons. Only the omitted role in each control changes by more than one channel level. The retained views have identical decoded feature values. Twelve are pixel-identical and the remaining eight differ by at most one channel level. The proof independently checks each feasible alternate exactly against all retained source intervals and derives its answer-changing verdicts. The separate original-only reviewer bound the five source PNGs and read B and D.

## Reproduction

Run from the repository root with embedded Blender available via the pinned `bpy` package and the benchmark's Lean 4.19 toolchain under `work_dirs/verification-tools`. The authoring runner registers the recipe locally for replay. All outputs below belong to this candidate work directory.

```bash
candidate=work_dirs/runs/benchmark-100/hard-expansion/candidate-004
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$PWD" uv run --offline --no-project --python 3.11 --with bpy==4.5.3 python "$candidate/render_case.py" --all-controls
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$PWD" .venv/bin/python "$candidate/audit_production.py"
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$PWD" .venv/bin/python "$candidate/verify_case.py" --run checked-reproduce
```

# Pavilion survey frame production review

The production packet has five neutral RGB originals at 1500 × 1120. Each image also has a private 768-pixel review copy. CNC-style survey rods, their fixed sphere targets, the two shaft-key patterns, fitted rubber boots, a limestone plinth and four oak stands are rendered in a locally modeled pavilion restoration site. Dressing and camera framing preserve the shape and attachment of the approved prototype. The production mount retracts its steel post behind the target assembly so the shafts, silver groups, gold rings and foreground cap disks can be read together. The preserved rod shrouds conceal the target colors from the assembled view.

The upper uncovered bar has one broad silver collar in each half and gold indexing next to green. Its ivory partner is at the other end. The lower uncovered bar has two narrow silver collars in each half and its gold indexing next to coral, opposite blue. The mounted files place gold left on the upper and lower bars. The nearer boot is right for the upper bar and left for the lower bar, identified by its pale closed outward face. Looking across the assembled fixture, this fixes coral to blue as rightward and away. It fixes green to ivory as rightward and toward. The upper pair is above the lower pair. Each frame comparison uses the three balls seated in cups and the sole unsupported apex. These cues remain visible at 768 pixels.

## Measured source and world checks

The source reader uses only the final RGB arrays and visually selected native-pixel windows. It classifies both exposed color pairs; checks the index rings and the one-band or two-band identity groups; and distinguishes two pale outer boot regions from two dark inboard regions. The mounted upper and lower gold groups yielded 1,276 and 1,097 colored samples on the indexed side, with no gold samples on their opposite search strips. The two outward cap samples were about 217 and 223 out of 255, while the dark inboard samples remained below 110. The original colors and geometry occupy the same confirmed local poses in every retained shot.

The three level balls in each frame have visible cup mounts. Their projected center boxes allow a counterclockwise perimeter to be read without any world yaw. A pivot at one lateral extreme has one partner higher and one lower in the visible triangle. The four strict separations after ±7 native pixels are at least 26, 8, 35 and 40 pixels for A, B, C and D in the base. The accepted frames are **A and D**. The two legs in front of the farther base points in C and D partially occlude those balls, and their exposed colored regions and rims still locate their centers. The measured C coral and D green patches had 793 and 781 matching color pixels in the same 37 × 37 search-window format. Nine independent evaluated rays per target check these witnesses, and the official private geometry receipt checks that the lower points are truly level and the other point is above them.

The proof uses a right, away and up chart for the covered bars. The color-ordered mount determinant reduces to the positive rise times the difference of cross-products of the two reported horizontal directions. Each term's strict sign comes from the photographed terminal order and visible cap faces. In the frame images the camera looks down onto the cups. After changing image rows to positive up, an upright orthographic projection of a level plane has a positive area scale. The positively wound observed triangle and positive physical rise therefore give a positive determinant for its support-first color order. The kernel checks the permutation back to the common color order separately for each frame. It checks both determinant reduction identities over arbitrary integer charts. Positive scales cover differences between photo-chart units and the physical Euclidean chart. The photo intervals are conditional on visually read support, camera handedness, carrier identity and front-cap cues. An arbitrary hidden position is permitted within those declared constraints.

The public six-distance premise fixes the Gram matrix of the three vectors from any corresponding center by the polarization identity. Lean checks the six-distance to Gram identity and that coincident Gram matrices preserve dot products for every combination of the basis vectors. For four noncoplanar points the affine map that sends one set of basis vectors to the other is unique. Translating the chosen centers to each other and mapping those three independent vectors gives a Euclidean isometry. Its determinant is the ratio of the two signed determinants. Positive sign gives a proper rotation; opposite sign requires reflection. This establishes both directions of the alignment criterion. Exact canonical integer tetrahedra certify the measured world class, and evaluated geometry checks all six actual rendered distances and the four actual orientations independently. Each full source theorem quantifies over arbitrary admissible orientation and metric constraints rather than any fixed fixture or camera yaw.

## Omission and freeze audit

All thirty CPU captures were evaluated. The five alternate full packets decode independently and are individually checked in Lean.

| Missing original | Compound physical comparison | Alternate answer |
| --- | --- | --- |
| 1 | Green and ivory exchange on the bar. Covered mount retains its same visible key. | B, C |
| 2 | Coral and blue exchange on the other bar. | B, C |
| 3 | Turn the lower keyed bar end for end at the centered bracket. | B, C |
| 4 | Exchange two bottom targets on A. | D |
| 5 | Exchange two bottom targets on D. | A |

Only the omitted image in each alternate state differs by more than one RGB level. All twenty retained captures preserve their decoded cue values. Four are pixel-identical, and the other sixteen differ by at most one RGB level. An independent review records all thirty original hashes and all twenty-five image comparisons. The neutralization receipt preserves compressed image data and exact decoded RGB while removing Blender text chunks. The release uses the five neutral originals and the reviewed question, options and answer format.

## Replay

Run the following from the repository root. CPU Cycles uses its embedded Blender Python module. Lean 4.19 is pinned by the shared benchmark verification runner.

```bash
candidate=work_dirs/runs/benchmark-100/hard-expansion/candidate-007
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$PWD" uv run --offline --no-project --python 3.11 --with bpy==4.5.3 python "$candidate/render_case.py"
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$PWD" .venv/bin/python "$candidate/neutralize_png.py"
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$PWD" .venv/bin/python "$candidate/audit_production.py"
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$PWD" .venv/bin/python "$candidate/verify_case.py" --run checked-reproduce
```

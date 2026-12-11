# Answer-changing spatial evidence study

This study pairs 30 frozen release items with alternate authored worlds whose correct answer sets differ. The primary evaluation keeps its 200 original items. The diagnostic uses their exact published images and selects twin captures from the same reviewed render pool at the same cameras and display positions. The study manifest records the intervention, the image that witnesses it, and the geometric decision that still needs to be made. [Study cohort](../../src/spatial_benchmark/ablation/answer_change/cohort.json) · [Evaluation protocol](../benchmark/evaluation.md#optional-diagnostics)

## Selection and controls

Selection used archive availability, proof coverage, visibly distinguishable interventions, and reasoning coverage. The cohort has 6 easy, 10 medium, and 14 hard items, with 144 images per arm. It covers 13 of the benchmark's 14 question types and all seven reasoning tags. Each arm retains the released view sequence, including any supplementary views. Every pair uses the same question, ordered options, answer format, image count, and camera records. The paired image audit checked the intervention cues against the source solutions. The audit was a paired visual review with access to the authored setup.

Twenty pairs change an upstream state cue while preserving the downstream comparison. For example, the tether changes which post carries a reflected pennant in item 076. The solver still has to recover the tip height and compare the fixed sign edges. Ten pairs change a downstream geometric parameter while retaining an earlier required inference. For example, item 045 retains the optical port identification and changes the signed stop used for collar clearance. Report these groups separately when interpreting evidence use.

Both worlds have separately checked answers, conditional source sufficiency, and a Lean verdict for each of the four options. The preparation command checks the exact scene, image hashes, and evaluated render receipts, then replays all archived Lean sources at the pinned toolchain version with `--trust=0`. The source theorems depend on the admitted observations. The original and alternate labels belong to the private scoring manifests.

## Reproduction

The [frozen paired release](https://huggingface.co/datasets/zx55/RIVE-Bench/tree/v1.1/diagnostics/answer-change) provides the edited images and checked pair index. To repeat the original preparation workflow, run from the repository root with the finalized board and the local authoring archive listed in `work_dirs/archive-location.json`.

```bash
python -m spatial_benchmark.ablation.answer_change.prepare \
    work_dirs/runs/final-200/board.json "$ARCHIVE_TAR" "$OUTPUT" \
    --lean "$LEAN" --jobs 6
```

The two solver inputs are `public/base/` and `public/twin/`. Pass `private/base-board.json` and `private/twin-board.json` to the existing evaluator as separate runs with the same settings. Run each arm in fresh sessions. Score each arm to lock predictions, then join the paired outcomes by primary case number. Report base accuracy, twin accuracy, and joint accuracy with 30 as the denominator. Join against the checked manifest hashes and retain invalid answers as failures. Require 30 terminal receipts in each arm for the complete comparison. Frozen pair receipts (`work_dirs/runs/answer-change-30-20261203/study/private/pairs.json`) · Visual review sheets (`work_dirs/runs/answer-change-30-20261203/preview`)

```bash
python -m spatial_benchmark.ablation.answer_change.report \
    "$OUTPUT/private/pairs.json" "$BASE_RUN" "$TWIN_RUN" "$PAIRED_JSON"
```

## Harness evaluation

Both systems use fresh sessions for each picture set, boxed exact-set scoring, and the same optional Python, VGGT, and SAM 2 tools as the primary evaluation. The exploration window is 900 seconds, with one answer-only turn in the same session if it expires. Codex used six concurrent slots per arm. OpenCode used seven for base and eight for twin, sharing the established 15-slot Ark concurrency.

| System | Base | Twin | Both correct | Base only | Twin only | Neither correct |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| GPT-5.6 Sol High · Codex | 18/30 | 21/30 | 14/30 | 4 | 7 | 5 |
| Doubao Seed 2.1 Pro High · OpenCode | 20/30 | 16/30 | 15/30 | 5 | 1 | 9 |

Both systems changed their answers in 26/30 pairs. They each passed both worlds on 10/20 state-recovery interventions. On the 10 downstream geometry interventions, Codex passed four and Doubao passed five. Joint accuracy by difficulty was 3/6 easy, 5/10 medium, and 6/14 hard for Codex, and 4/6 easy, 5/10 medium, and 6/14 hard for Doubao. Both systems passed 13 of the same pairs and neither system passed 14. The 95% paired item-bootstrap interval for Doubao minus Codex joint accuracy is −6.7 to +16.7 percentage points. This interval describes the 30 selected scenes with one run per arm. Paired outcomes for Codex (`work_dirs/runs/answer-change-30-20261203/evaluations/codex/paired.json`) · Paired outcomes for Doubao (`work_dirs/runs/answer-change-30-20261203/evaluations/doubao/paired.json`) · Combined summary (`work_dirs/runs/answer-change-30-20261203/evaluation-summary.json`)

Both systems correctly switched from CD to BD in item 154 after the pause setting changed the sled occupancy windows. In item 076 Codex kept A after the tether moved to the alternate post, while Doubao chose B in both worlds. In item 179 Doubao retained BCD after the drive belt changed from crossed to uncrossed. On the published images alone, the fresh predictions agree with the earlier exact-image main run on 17/30 cases for Codex and 16/30 for Doubao. This historical repeat is descriptive and shows why a changed answer alone is an unreliable measure of following the evidence.

All 120 answers satisfied the boxed parser. Codex finished its 60 attempts within exploration and took 11 minutes 48 seconds across both concurrent arms. Doubao used the answer-only follow-up in 31/60 attempts and took 1 hour 24 minutes 34 seconds. Its reported receipts contain 1,163 model calls and 1.57 million reasoning tokens across both stages. The combined summary records the input and output token counts separately.

## Planned intermediate-state comparison

Use the 20 frozen upstream-intervention pairs. For each world, identify the state needed by the original solution and freeze one short statement giving that state in the visible reference frame with the justified precision. Keep the question, options, ordered images, model, harness, and tools fixed. In item 076, give the recovered height of the pennant tip in the common band frame. The solver still has to compare the sign edges in the original images. Check that the statement is supported by the source certificate and that the downstream judgment still distinguishes options using the released evidence.

Start with six pairs spanning different mechanisms. In fresh sessions, compare the published images alone, the same images with the checked state, and the same images with a comparably short true fact that does not resolve the target state. Randomize condition order across jobs. Use the pilot to check state wording, units, image references, and the control's relevance. Freeze the remaining state statements before inspecting their model outcomes. Expand the original and supplied-state conditions to all 20 pairs once the input checks pass. The earlier original runs provide a descriptive repeat reference.

Report exact-set accuracy over 40 worlds, both-world accuracy over 20 pairs, and wrong-to-right and right-to-wrong transitions within each comparison. Give paired uncertainty using scene pairs as the sampling unit. In a small trace audit, record whether a solver that missed despite the hint correctly used the supplied state, used a different entity or frame, or reached the wrong geometric judgment. A gain measures sensitivity to supplying the state. Residual errors may involve interpreting or using the hint as well as solving the remaining geometry.

Use the existing paired image review to locate the visual cue for each intervention. Check every state statement against the source certificate and inspect the original image at native resolution when the entity binding, scale, or measurement margin is uncertain. Record these checks with the state statements as authoring evidence.

The follow-up evidence-deprivation study is optional. Admit a reduced or replacement packet only when two admissible worlds can produce different answers under the remaining observations, and use the same explicit abstention response in every matched condition. The existing whole-harness comparison covers runtime and interface variation. A matched tool-availability intervention would support a separate claim about tool gains.

# Thirty-item difficulty expansion

This wave adds items 101–130 to the source-audited 100-item board. Three parallel author groups explored indirect optical observations, mechanisms and swept motion, and infrastructure layouts and gauges. The review retains one final primary packet per scene. Alternative states, authoring diagrams, source-read measurements, difficulty profiles, and Lean proofs stay private.

## Admission and difficulty

Each new item passed the idea, text and visual prototype review before final Blender capture. Final review checked the complete image packet, including task-relevant alternatives, background props, and at least one supplementary photograph. Reviewers examined whether the intended source views support the geometric conclusion, whether the supplementary view could change it, and whether the question names all necessary premises. All four option verdicts were independently rechecked from the frozen scene and originals. Lean certifies the verdicts over the checked evidence contract. Visual role assignment and correspondence remain author-reviewed premises where a proof relies on them.

The public item contains a concise question, four options, answer format, and ordered original images. Every new difficulty profile binds to the exact item manifest. The profile counts the shortest reviewed dependency graph and uses the sufficient subset for its view count. Supplementary distractions, routine arithmetic, and answer cardinality are excluded from the structural score. The 130 items are ranked together under structural-v1. The full board has 39 easy, 52 medium, and 39 hard items. The new slice has 9 easy, 10 medium, and 11 hard items. The medium/easy cutoff ties at 140 and uses the standard tie-break order. Only the 30 additions receive new model requests in this experiment. The 80% easy, 60% medium, and 40% hard figures are empirical calibration references.

The 30 public packets contain 153 ordered originals. The reviewed sufficient subsets contain 123 images and every full packet adds one supplementary image. Packet sizes range from three to seven images. Admission includes 120 primary option verdicts and 534 archived Lean declarations across primary states, controls, and source checks. A render smoke test on items 110 and 121 reproduced all nine primary RGB frames after moving reusable rendering and evidence code into shared modules.

## Direct evaluation

The two conditions use Qwen3.8-27B with thinking and a separate 32,768-token context per item, and GPT-5.6 Sol Medium via the Responses API. Both receive the same frozen item with the evaluator's standard boxed-answer instruction and no tools. Scoring uses the exact option set in a well-formed box at the end of the answer. Each item was frozen before its request, and final ranks were fixed before scoring. Fresh completions were submitted in two waves so authoring review could continue during inference. The run binds both waves by exact packet and prompt hashes.

| Structural tier | Qwen3.8-27B | GPT-5.6 Sol Medium |
| --- | ---: | ---: |
| Easy | 5/9 (55.6%) | 7/9 (77.8%) |
| Medium | 1/10 (10.0%) | 2/10 (20.0%) |
| Hard | 3/11 (27.3%) | 5/11 (45.5%) |
| **New items** | **9/30 (30.0%)** | **14/30 (46.7%)** |

All 60 requests returned parseable boxed answers. Both models solved 6 items, Qwen alone solved 3, Sol alone solved 8, and both missed 13. The 100 retained items were outside the new evaluation. The table describes the new items at their ranks in the 130-item board. Frozen board (`work_dirs/runs/benchmark-130/candidate-board.json`) · Structural ranks (`work_dirs/runs/benchmark-130/ranked.json`) · Paired scores (`work_dirs/runs/benchmark-130/boxed-101-130/scores.json`) · Per-item comparison (`work_dirs/runs/benchmark-130/boxed-101-130/paired.tsv`)

## Calibration observations

Sol was close to the 80% reference on easy items. It solved fewer medium items than hard items, and the hard point estimate was above 40%. Sol solved 1/10 optical and indirect-observation items, 4/10 mechanism items, and 9/10 infrastructure and gauge items. Five medium optical cases accounted for five of its eight medium misses. This wave shows that the current structural score and the reasoning family convey different information about observed difficulty.

The responses expose failures at different stages. On 108 Qwen assigned the lamp to a wrong part before doing the aperture-time comparison. On 119 it treated the lateral grip coordinate as changing across the partition during longitudinal motion. On 122 it assumed the rigid gangway had to sit level, which selected the equal-height decoy. These explanations come from the recorded Qwen responses. Sol's boxed choices alone leave the cause of its misses unresolved. [Case 108](../../src/spatial_benchmark/dataset/cases/case_089_oblique_timed_shutters/solution.md) · [Case 119](../../src/spatial_benchmark/dataset/cases/archives/archived_case_045_offset_guide_tray/solution.md) · [Case 122](../../src/spatial_benchmark/dataset/cases/archives/archived_case_047_gangway_spans/solution.md)

Nine of the eleven hard items have exactly two correct choices, and some supplementary images clearly identify a spare or service fixture. These remaining cues limit what this wave establishes about option-balance and distractor difficulty. The items and ranks were frozen before scoring and retain their original verdicts.


## Source and option revision

A source review found two situations in which the released geometry did not pin down the public answer. Item 107 now includes an edge-on view of the very same exit. The authored source and Lean certificate check that the exit is ahead of the ray after the third reflection, as well as checking the middle mirror span and final opening. B alone reaches the new exit. A depth-only control with the identical YZ profile still admits B and D.

Item 122 now measures the pin span and the half-unit underside offset in the same longitudinal stock survey. The Lean verdict transforms that normal offset into an elevation drop at both crossbar edges. The nominal clearances in A and D are 1.75 and 1.5 grid units. A depth-only control keeps pin seating and invalidates both lanes. The released answer remains AD.

| Item | Previous answer | Revised answer | Changed evidence |
| --- | --- | --- | --- |
| 101 | AC | ABC | B’s physical socket moves inside the comparison radius. Both shadow positions stay in the packet. |
| 107 | BD | B | The new side view locates the exit ahead of B's outgoing ray. |
| 112 | BD | B | D moves beyond the shoe’s radial sweep. The cap-height comparison still distinguishes B and C. |
| 116 | AD | ACD | C contacts the transverse tube segment. D still contacts the final longitudinal leg. |
| 122 | AD | AD | The underside is independently imaged and included in the clearance test. |

The 11 new hard items now have two singleton keys, five two-option keys, and four three-option keys. Their structural tier assignments stay the same. The five revised packets have fresh per-option Lean receipts and byte-identical exports from independent source-proof replay. The reported model scores above describe the prior frozen packets. The revised board and changed-only evaluator inputs are frozen separately. Revised board (`work_dirs/runs/benchmark-130/source-revision/candidate-board.json`) · Revision and checks (`work_dirs/runs/benchmark-130/source-revision/revision.json`) · Five revised inputs (`work_dirs/runs/benchmark-130/source-revision/boxed-revision-packets/run.json`)

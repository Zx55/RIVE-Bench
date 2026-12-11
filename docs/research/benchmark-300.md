# 300-item source review and calibration

The first 300-item board combines 268 reviewed existing items with 32 new items in slots 271–302. Slots 039 and 211 remain in the development archive. The release board has 300 distinct case IDs and manifests and 1,407 distinct public RGB images. The order of each public image list is frozen and checked against its original hashes. [Existing-item source and Lean audit](benchmark-300-quality.md) · First 300-item board (`work_dirs/runs/benchmark-300/candidate-board.json`) · Integrity check (`work_dirs/runs/benchmark-300/first-board-integrity.json`)

## New item admission

Three author groups drafted text and visual prototypes for mechanical, optical, and connectivity mechanisms. Review checked the scope of each answer, the role of each required view, and a physically plausible alternative that changes a verdict. Blender production added separate context views and background clutter. The final source review caught an overhead shortcut in the cord case, redundant gauge and clearance views in the tide case, and unreadable reflected or cast-shadow ruler labels in two optical cases. Retakes addressed those concrete issues before the final evaluation snapshots. Authoring plan (`work_dirs/runs/benchmark-300/authoring-plan.md`) · Exact admissions (`work_dirs/runs/benchmark-300/admission.json`)

Each new item has four checked option theorems for the released world and four for a private counterfactual world. The independent pass rebuilt the proofs and re-exported the public packets byte for byte. The solver sees the stem, four options, and ordered RGB originals. Scene data, omission witnesses, private alternatives, Lean receipts, and labels stay in the authoring output.

## First 300-item checkpoint

Structural-v2 ranks the actual board into 90 easy, 120 medium, and 90 hard items. The new items fall into those tiers in counts of 20, 9, and 3. The authoring mix describes design intent and the ranking uses the shortest supported source argument. Evaluations use the existing no-tool boxed protocol with Qwen3.8-27B and GPT-5.6 Sol Medium. The exact ledger joins model receipts by frozen manifest, prompt, and settings. Initial ranking (`work_dirs/runs/benchmark-300/initial-ranked.json`) · [Evaluation protocol](../benchmark/evaluation.md)

| Structural-v2 tier | GPT-5.6 Sol Medium | Qwen3.8-27B |
| --- | ---: | ---: |
| Easy | 66/90 (73.3%) | 28/90 (31.1%) |
| Medium | 65/120 (54.2%) | 26/120 (21.7%) |
| Hard | 37/90 (41.1%) | 14/90 (15.6%) |
| Overall | 168/300 (56.0%) | 68/300 (22.7%) |

Sol answers 20 of the 32 additions correctly and Qwen answers 13. Sol's three misses among the new hard items involve lighting an entire run around a folded wall, keeping at least one gallery route at every shutter position, and distinguishing true links from apparent crossings in a side projection. The conditional proofs support the published key on each. Per-item Sol and Qwen receipts (`work_dirs/runs/benchmark-300/initial-exact-scores.json`)

## Source-profile corrections

Four annotations changed after the first ranking. The corridor’s throat and lift connections require signed spatial registration in 005. The receiving plane in 035 requires a metric frame transfer. Plan and elevation independently constrain the same initial three-dimensional pin state in 145. The opposed-face mapping in 156 is a signed geometric transfer. The updated profiles keep the structural-v2 weights and all public input bytes. Items 005 and 145 move from easy to medium, while 146 and 199 move the other way. Source review and omission witnesses (`work_dirs/runs/benchmark-300/calibration-a/review.md`) · Reviewed-profile ranking (`work_dirs/runs/benchmark-300/profile-reviewed-ranked.json`)

With the reviewed profiles, the same Sol receipts give 67/90 (74.4%) easy, 64/120 (53.3%) medium, and 37/90 (41.1%) hard. Subsequent changes use separate manifests and targeted two-model retests. Under the 90-item hard tier, the strictly-below-40% target allows at most 35 correct answers. Exact reviewed-profile ledger (`work_dirs/runs/benchmark-300/profile-reviewed-exact-scores.json`)

## Calibration and source review

The next profile review brought the treatment of candidate-specific ray tracing, clipping, and physical comparison into line with the existing annotation rules. Those operations stay inside the final decision. An independent join is recorded when two separately necessary observations constrain the same hidden fixture or geometry. The profiles for 131, 134, 138, 143, 185, 190, 213, and 246 were checked on this basis. The weights, rank order rules, and 30/40/30 allocation stay fixed. [Structural-v2 annotation rules](../benchmark/annotation.md)

| Slots | Admitted change |
| --- | --- |
| 079, 091, 109, 152 | The images show the actual support surfaces, release slots, passage faces, or registered cover. The source intervals leave larger decision margins than the earlier packets. |
| 120, 274 | The stems identify the photographed hinge marks and state the fitted plug's role. The ordered RGB bytes and all four option verdicts match the earlier versions. |
| 143 | The fitted sleeve determines the stripe's actual arc, and a separately mounted wing can hide its interior while leaving both ends visible. A's central ray lies at least 229 mm inside the wing and B's full fan clears it by at least 211 mm. |
| 174 | A finite shield cuts the physical return leg of the mirror ray over part of a walk. Each walk requires the full span and both specular legs. |
| 215 | The keyed far screen has a through-slot. At station A both strip endpoints are hidden, and a ray to an interior point still passes through the slot. |
| 229 | The fitted rear spline and loose trial indexes independently constrain the actual rear marks. The two lockouts, tray window and terminal catch all affect the finite strike count. |
| 288 | Independent elevated bearings fix the ring's position. Each one-bearing completion preserves the plan and context image byte for byte and the retained bearing interval exactly. The retained original differs by only six or seven antialiasing pixels on the support seam. Each completion changes C to D. |

The revised and replacement proofs are bound to the exact scene and recorded original-image intervals. The replacement cases include a separate private world with a changed key. At 288 both single-bearing completions have their own A–D Lean verdicts. The first checkpoint remains available for exact comparisons. Frozen calibration provenance (`work_dirs/runs/benchmark-300/calibration-installed.json`) · [Archived case mapping](../../src/spatial_benchmark/dataset/cases/archives/README.md)

The final board has 300 public case configurations, 1,404 distinct ordered RGB originals, and 1,200 individually checked public option verdicts. The reviewed sufficient subsets contain 1,163 distinct RGB originals. Calibration replaces nine physical cases and revises the stems of two more. The previous development-only wildlife scene is retained in the archive alongside its proof recipe. Final board (`work_dirs/runs/benchmark-300/final-board.json`) · Final structural ranking (`work_dirs/runs/benchmark-300/final-ranked.json`)

## Final exact-version results

Both models have a receipt for every final item under the same tool-free boxed protocol. Each of the eleven changed manifests was evaluated directly. The other 289 input packets reuse receipts matched on the frozen manifest, prompt, and generation settings. The one format error per model and four incomplete Qwen generations count in the denominators. Final per-item ledger (`work_dirs/runs/benchmark-300/final-exact-scores.json`) · Board integrity (`work_dirs/runs/benchmark-300/final-integrity.json`)

| Structural-v2 tier | GPT-5.6 Sol Medium | Qwen3.8-27B |
| --- | ---: | ---: |
| Easy | 72/90 (80.0%) | 31/90 (34.4%) |
| Medium | 65/120 (54.2%) | 25/120 (20.8%) |
| Hard | 34/90 (37.8%) | 14/90 (15.6%) |
| Overall | 171/300 (57.0%) | 70/300 (23.3%) |

The easy and hard Sol tiers meet the calibration targets. The medium tier remains 5.8 percentage points below 60%. The first-to-final comparison includes both packet changes and structural tier moves. Sol gains six correct answers and loses three on the changed packets. Qwen gains three and loses one. The final versions of the 32 added slots score 22/32 on Sol and 14/32 on Qwen. At 143, both models return AB, the independently verified endpoint-only shortcut, and the full-stripe key is B. Paired manifest, answer, and tier comparison (`work_dirs/runs/benchmark-300/calibration-comparison.json`)

# Observed failures on the refined 40-item cohort

The audit joins archived boxed responses to the latest public 001–040 board by the exact public manifest SHA-256. It uses 35 responses per model from the 40-item checkpoint, two from the linkage and terrace shortcut retest, and three from the existing-item refinement. This is a digest-matched reconstruction from archived runs. The difficulty and model comparisons are descriptive for this cohort. [Revised inputs and numbering](existing-item-refinement.md) · [Structural rubric](../benchmark/README.md#difficulty-scores-and-tiers)

## Method and counts

Compare each incorrect result's public explanation with the source solution and checked option set. Assign the first clearly visible discrepancy to correspondence, constraint bypass, or geometric grounding. Geometric grounding covers reading measurements, recovering a hidden position from the right kind of evidence, and applying a spatial predicate to the recovered geometry. Record only the failed choice when the response gives no explanation. These labels concern the response's demonstrated reasoning. A correct choice can coexist with an ungrounded explanation.

| Visible explanation category | GPT-5.6 Sol Medium | Qwen3.8-27B |
| --- | ---: | ---: |
| Wrong object, reference, sign, or phase correspondence | 2 | 3 |
| Necessary geometric constraint bypassed | 0 | 6 |
| Incorrect geometric grounding, measurement, or final spatial test | 3 | 15 |
| Unlocalized from the public explanation | 6 | 0 |
| Total incorrect | 11 | 24 |

Sol scores 29/40 and Qwen scores 16/40. Both miss six items, both solve eleven, and the other 23 differ. Sol's easy, medium, and hard counts are 8/12, 13/16, and 8/12. Thirty-one latest public manifests also match their earlier 45-item cohort packet byte for byte. Sol misses 001, 005, 018, 019, and 040 in both observations. It also misses 009, 015, 029, 030, and 034 only in the later observation. The latter group shows why one response cannot establish persistent failure.

## Evidence for particular bottlenecks

| Case | What is observed |
| --- | --- |
| 008 · Arts-center terrace | Both models bind the return to the wrong upper landing. The longer edge tile corrects the match and changes the sill set from D to BC. This is a concrete answer-changing correspondence failure. |
| 001 · Gallery sightline | Both models fail twice on identical packets. Qwen's explanation treats the floor plan as a simplified centered-passage problem and omits the rear clip and the multi-aperture chain. Sol's latest reply contains only C. |
| 019 · Courtyard ring shadow | Both models fail twice on identical packets. Sol states the appropriate 2.5 m shadow correction and still misses the actual drain crossings. Qwen's earlier and later explanations also fail to ground the corrected point and crossing positions. |
| 040 · Workbench fit | Both models choose insufficient depth in both observations despite the short two-view input. The original-derived upper bound for bin depth is 1.989 tile widths and the lower bound for usable depth is 2.082. Qwen judges depth by appearance. Sol gives only the choice. |
| 023 and 025 · Gantry and workshop screen | Qwen correctly identifies the diamond carriage in 023 and the two-run cord rule in 025. It fails to carry those facts into the registered connector-to-socket or keeper-aperture geometry. |
| 011 · Instrument test wing | Qwen obtains AD but infers the case identity from destination key orientation. Swapping the fork while preserving the key orientations changes the checked set to B. Sol describes the relevant dollies and pin. |
| 021 and 027 · Sorter and canopy survey | Qwen explicitly distinguishes empty visible witness plates before solving 021. Sol gets the same answer and provides an abbreviated account of those negative observations. Both explanations actually check the four sightlines for 027. The two examples make different controls for evidence applicability and whole-footprint judgment. |
| 022 · Rainwater court | Both models explicitly use the eighth image to route the two sources before comparing water heights. The added binding step is grounded in both explanations. |

## What the structural scores show here

| Structural comparison | GPT-5.6 Sol Medium | Qwen3.8-27B |
| --- | ---: | ---: |
| With an answer-changing alias binding | 8/10 | 3/10 |
| Without an alias binding | 21/30 | 13/30 |
| Effective depth at least three | 12/16 | 5/16 |
| Effective depth below three | 17/24 | 11/24 |
| At least one independent join | 9/11 | 4/11 |
| No independent join | 20/29 | 12/29 |
| Query level two or higher | 11/18 | 6/18 |
| Query level zero or one | 18/22 | 10/22 |

Sol's aggregate performance on the present binding and depth bands is similar or higher in the denser group. Its errors on 008 and 015 still show specific correspondence and signed-axis failures. The query-level difference is strongest among multiple-select items, where Sol scores 7/12 at levels two and above and 7/7 at levels zero and one. In single choice the corresponding counts are 4/6 and 11/15. These small cells differ in scene family, query, and answer format. They identify hypotheses for matched tests.

## Implications for case types

Keep evidence mechanism, dependency, query, and layout tags for coverage. Add an authored bottleneck tag to distinguish four kinds of challenge within those families. A case can have more than one.

| Bottleneck | Design contract | Matched diagnostic |
| --- | --- | --- |
| Evidence applicability | A plausible photo refers to the wrong object, stage, frame, or coverage window. An explicit visible feature determines applicability. | Compare the same core with a neutral view and a trap view at matched count and order. |
| Answer-changing correspondence | Two plausible mappings survive a local view and imply different checked answers. A later cue has to resolve them. | Supply the recovered mapping without supplying the answer. Compare with a circulation, mirror, or temporal variant that makes the shortcut fail. |
| Source measurement and reconstruction | The measurement error expected from RGB can be propagated and the certified margin is visible at normal evaluation scale. | Provide signed coordinates, scale, or an intermediate region, and leave the final geometric predicate intact. A second version can improve the reference visibility while preserving the world and query. |
| Geometric readout | The verified state is followed by a predicate with independently necessary dimensions, alternatives, or feasible regions. | Provide the correct state and keep the whole-footprint, ordered reach, connected-route, or clearance judgment to test whether the readout remains hard. |

Two useful extensions are geometry with visible margin after a short chain and a late answer-changing fork after an otherwise transparent geometry stage. These complement existing long exact-tag chains. New candidate designs should state a concrete wrong heuristic, its counterfactual option set, and the visible observation needed to rule it out. Use paired diagnostics to test the mechanism before changing difficulty weights. Cases 008, 019, and 040 offer distinct correspondence, intermediate-position, and source-measurement controls using existing source geometry.

The full per-case annotations, receipt references, and reproducible manifest join are local under `work_dirs/runs/benchmark-100/authoring-refinement/failure-audit/`.

## Concise wording retest

Both models made one fresh no-tool boxed response per item on the same 40 ordered image and option sets, with the revised question text from `7235a16`. Qwen scored 9/40, with two recovered answers and nine regressions against the digest-matched archive's 16/40. Sol scored 23/40, with six recovered answers and twelve regressions against 29/40. All responses parsed. Qwen's easy, medium, and hard counts moved from 5/12, 8/16, and 3/12 to 3/12, 4/16, and 2/12. Sol moved from 8/12, 13/16, and 8/12 to 10/12, 8/16, and 5/12. The same archived settings were used, and single generations per wording leave inference variance in the comparison. Paired results and exact inputs (`work_dirs/runs/benchmark-100/eval-boxed-wording40-20261124/wording-comparison.md`)

Qwen generated a median of 9,048 tokens per response and used a median of 15,252 total context tokens. Its maximum total was 25,739 of the available 32,768 tokens. The captures and proof obligations for the additional-view pilot are separate from this wording-only run.

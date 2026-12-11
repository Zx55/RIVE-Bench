# Optical, mechanical and physical reasoning expansion

Items 211–240 extend the frozen 210-item board. Three authoring groups each designed ten cases. Parent review checked each text and visual prototype before native Blender production. The final admission review checked the exact original images, wording, options, order and source assumptions before scoring.

| Items | Focus | Examples of answer-changing evidence |
| --- | --- | --- |
| 211–220 | Optical inverse geometry, finite rays and projection | Recover a hidden tag from ambiguous sight channels and a placement outline, test both legs of a finite reflection, or combine the clipping intervals of two independent shadow masks. |
| 221–230 | Continuous mechanical motion and discrete events | Recover drive timing from a fitted mechanism, intersect finite-body occupancy on orthogonal guides, or apply a phase-dependent lockout to repeated strikes. |
| 231–240 | Registered supports, coupled fluid sections and indexed assemblies | Resolve opposite key origins before selecting distinct support anchors, calculate spill capacity with a raised connected section, or check latch index, destination and lintel clearance together. |

## Source review

The packets contain 109 sufficient source images and 30 supplemental images, with three to six images per packet. Each item includes one supplemental image at a varied display position. Within the working scenes, installed parts and distractor objects have separate geometric roles. The supplemental images depict spare, disconnected, or separately mounted fixtures. No new supplemental image is a near-pixel duplicate under the local audit. Several fixtures use the same survey-board visual grammar. This cohort tests reasoning over calibrated exhibits with legible marks, and future batches will need additional visual styles for broader scene coverage.

Each item has four verified options. Five items are single choice and 25 are multiple select. The new keys contain 14 singletons, 14 pairs and two triples. The five single-choice keys use B or C, a small-cohort letter imbalance. The private answer-changing controls vary visible geometry or fitted settings and preserve the question and options. They stay outside evaluation.

The independent Lean replay checked four options for each of the 30 formal scenes and each of their private controls, for 240 option verdicts. All proof receipts and public packets reproduced byte-for-byte. The source theorems are conditional on the declared source observations and projection, motion or physical assumptions. The source review compared those assumptions with the RGB evidence and checked marker and tick uncertainty. It addressed the order of a reflective path, explicit scene sections and datums, and the distinction between installed parts and plausible spares. Stem-only fixes clarified the placement outline in 218, the survey frame in 236 and total pad overhang in 239. A retake in 222 resolved an ambiguous guide-direction label. Admission and replay receipts (`work_dirs/runs/benchmark-240/admission.json`) · Final RGB review (`work_dirs/runs/benchmark-240/parent-visual-review.json`) · Supplemental-image similarity audit (`work_dirs/runs/benchmark-240/supplement-similarity.json`)

## Cross-review and targeted revisions

After the initial run started, reviewers from the other authoring groups independently solved six packets from the public RGB and question alone. They reproduced the checked answers for 214 and 220 and identified a shortcut or a potentially answer-changing presentation defect in four others. The initial packets and responses are retained. Only the corrected packets receive a second run. Cross-review notes (`work_dirs/runs/benchmark-240/pre-revision/blind-rgb-review.md`)

| Item | Initial finding | Revision and checked effect |
| --- | --- | --- |
| 226 | The initial Qwen answer selected every lug before the hard stop and obtained the original key without checking final travel. | D's final stroke is one tick, less than the recovered two ticks of slack. D remains at position 2 with the lug at 3 and the stop at 12. The checked set is AC, while the shortcut still gives ACD. |
| 229 | A usable strike for C occurred exactly at collection opening, and the cutoff followed all tray closures. | C opens one tick before its first usable strike. Endpoint convention is explicit. The independent cutoff now excludes a third D strike, which would otherwise change the answer. The checked set is AD. |
| 231 | The footprint inset had different horizontal and vertical image scales. | The recaptured footprint shows equal plan-unit scales with four horizontal and three vertical steps. The checked option is B. |
| 239 | The two key pins and their ruler readings indicated opposite installed indices. | The first and second pins now point to the same indices as the marked rulers. The checked set is D. |

The four revised base and private-control packages again passed every option check and independent re-export. The input fingerprints for the other 26 new items and the earlier 210 items are identical.

## Structural ranking

Authoring targeted three easy, six medium and 21 hard items. The structural-v2 ordering of the full 240-item board has 72 easy, 96 medium and 72 hard items. The additions occupy six easy, four medium and 20 hard positions. Ranking was frozen before model inference. The hard cutoff falls in a tie at score 113 under the existing release-number tiebreak. The 80%, 60% and 40% GPT-5.6 Sol Medium accuracy targets remain calibration references. Frozen 240-item ranking (`work_dirs/runs/benchmark-240/240-ranked.json`) · New-item board (`work_dirs/runs/benchmark-240/evaluated-board.json`)

## Evaluation

Both conditions received the ordered originals, public question and four options. The evaluator appended the boxed-answer instruction, used exact letter-set scoring and supplied no tools. Qwen3.8-27B used thinking with a 32,768-token context. The initial run used eight single-GPU vLLM replicas. The four retests used the same model, context, generation settings and per-worker sequence limit on four replicas. GPT-5.6 Sol used medium reasoning effort through the Responses API.

| Cohort | Tier | Tier size | Qwen3.8-27B | GPT-5.6 Sol Medium |
| --- | --- | ---: | ---: | ---: |
| 30 additions | Easy | 6 | 2/6 (33.3%) | 5/6 (83.3%) |
| 30 additions | Medium | 4 | 2/4 (50.0%) | 2/4 (50.0%) |
| 30 additions | Hard | 20 | 4/20 (20.0%) | 16/20 (80.0%) |
| 30 additions | Total | 30 | 8/30 (26.7%) | 23/30 (76.7%) |
| Expanded board | Easy | 72 | 15/46 (32.6%) | 36/46 (78.3%) |
| Expanded board | Medium | 96 | 17/74 (23.0%) | 42/74 (56.8%) |
| Expanded board | Hard | 72 | 11/52 (21.2%) | 32/52 (61.5%) |
| Expanded board | Total | 240 | 43/172 (25.0%) | 110/172 (64.0%) |

The final 30-item result combines the original receipts for 26 items with the four exact revised receipts. Both models solved six cases. Qwen alone solved two, Sol alone solved 17 and neither solved five. Revised 229 exhausted Qwen's 32,768-token context without an accepted final answer. It remains in the accuracy denominator. Sol completed all final items. The original 30 packets scored 9/30 on Qwen and 20/30 on Sol.

| Item | Checked key, initial → final | Qwen3.8-27B, initial → final | GPT-5.6 Sol Medium, initial → final |
| --- | --- | --- | --- |
| 226 | ACD → AC | ACD → ACD | AD → AC |
| 229 | AD → AD | C → context limit | B → AD |
| 231 | B → B | C → C | A → A |
| 239 | D → D | ABD → CD | B → D |

Sol's 80.0% hard accuracy exceeds the 40% calibration target. It solves three of seven optical hard items and all 13 mechanical and registered physical hard items. The hard tier includes lengthy calculations with explicitly marked conventions and candidate bindings. These are easier for Sol in this sample than recovering finite optical boundaries and composing their constraints. The medium tier has four items, which limits interpretation of its accuracy.

The expanded-board accuracy uses the 30 fresh evaluations plus archival results for the 142 earlier items with matching packet, prompt, label and model settings. The remaining 68 earlier packets have no matching selected receipt. Final per-item evaluation (`work_dirs/runs/benchmark-240/new-30-paired.tsv`) · Exact-version full-board rollup (`work_dirs/runs/benchmark-240/240-v2-accuracy.json`) · Question and reasoning tag results (`work_dirs/runs/benchmark-240/240-type-coverage.json`) · Initial prediction lock (`work_dirs/runs/benchmark-240/boxed/prediction-lock.json`) · Retest prediction lock (`work_dirs/runs/benchmark-240/revision-boxed/prediction-lock.json`)

## Response audit

The optical packets retain their initial versions. Their Sol responses include wrong source values and geometry composed from incomplete evidence. In 213 it recovers the target at (9, 3) and correctly projects the four station rays to the wall, then reads the lower edge of the aperture as −5. The marked lower edge is 0, so A is blocked. In 214 it rejects B using a horizontal mirror lower bound of 3. The installed mirror starts at 2 and B's hit at 26/9 is inside. This wrong answer coincides with both the fixed-first-bounce shortcut and the private intervention, but its visible answer explicitly cites the endpoint read. In 220 it takes the receiver scale endpoints as the marked strip limits. The strip has its own endpoint marks at −5 and 6.

The initial responses for revised items also reveal geometric shortcuts and presentation effects. In 231 Sol translates the loose tripod to the shelf without applying the installed quarter turn. In 226 it applies full backlash at each advance and omits C, whose lug at 10 lies between the first reachable position 9 and the hard stop 12. In 229 it introduces a sequential update of the two wheels. The keyed shaft and common clock provide a simultaneous phase at each actual strike. In 239 it treats the key indices as additive distances in the clearance calculation. The original image also gave contradictory index readings, so the initial error has a source defect as well. Sol responses (`work_dirs/runs/benchmark-240/boxed/responses/sol`)

Correct answers on 224, 228 and 230 show that Sol can propagate a reversal or piecewise lift law through multiple independently marked windows. The survey format makes those windows easy to associate across panels. The hard tier can therefore have long calculations with readily identified observations. This wave does not establish which errors would persist in an equivalent natural scene.

The 229 retest explicitly applies the indexed strike times and the companion lockout on the same clock. Sol's 239 retest selects D and gives the correct anchor pair for D. Its explanation also substitutes a larger span expression for the specified pad plus total overhang and applies that expression to the wrong keyed pair for C. The matching final choice therefore gives limited evidence of its clearance reasoning. Qwen's 231 retest uses a ruler endpoint of 14 rather than the marked shelf bound of 11 and treats the placement arrows as orientation changes. The stem and seating image give one installed orientation shared by all four placements.

Qwen again picks ACD on the revised 226. Its explanation treats the cam stroke readings as first and final carriage extents. The corrected scene makes the distinction decisive: D's last input motion is shorter than the slack left by reversal, so the carriage stays still and D must be excluded.

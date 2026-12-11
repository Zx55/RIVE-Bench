# Failure-led expansion and two-axis difficulty pilot

Items 241–270 extend the previous 240-item board. The cohort starts from 30 templates developed after auditing exact-version medium and hard misses. Three groups produced 10 numeric prototypes each. A cross-group review required an explicit changed answer when a physical cue or geometric condition was removed. Only then did cases advance to simplified captures, dressed Blender originals, and Lean. [Failure audit and rubric](failure-led-authoring.md) · Prototype decisions (`work_dirs/runs/benchmark-270/prototype-approvals/`) · Final admissions (`work_dirs/runs/benchmark-270/admission.json`)

Each item carries two prospective private annotations on separate 0–2 scales. Hidden-state discrimination counts necessary choices among plausible physical states supported by the same partial observations. Final geometric discrimination records a verified answer-changing finite condition, or an interior, path, or topology check that defeats a simpler test. These trial values depend on explicit witnesses. They do not change the structural rubric, its weights, the earlier 240-item ranking, or the released answer format. The 12 medium and 18 hard labels used here are design targets.

| Item | Witness | Checked effect |
| --- | --- | --- |
| 244 | Replace the actual near detent or reverse the far mounting independently. | Base AD becomes AC or BD. |
| 256 | Extend travel past the fitted stop. | A second station gains two positive-length recording intervals. The key changes from D to BD. |
| 265 | Insert the apparent connection between two projected landings. | Both upper stops gain closed walks without reusing a stair. CD becomes ABCD. |
| 269 | Move the near screen or far screen alone, keeping the retained slot observations. | AB becomes B or AD. C's two endpoints are lit in the base world but lie in separate intervals. |
| 270 | Check only the two end poses of a centered quarter-turn. | The result changes from AD to ABD. B's interior support exceeds the brace offset. |

## Source verification

The frozen packets contain 101 sufficient originals and 31 supplementary photographs. Packets contain three to seven images. Each includes physical clutter and at least one extra view. Two items are single choice and 28 are multiple select. Correct keys comprise 13 singletons, 16 pairs and one triple.

Every case uses the frozen scene JSON, the selected source images, and a private answer-changing control. The pinned Lean 4.19.0 replay independently checked four option theorems for each of the 30 public worlds and each of the 30 controls. This gives 120 primary option verdicts and 120 private option verdicts. The independently generated receipts and re-exported RGB packets matched byte-for-byte. The source theorem holds under the recorded interpretation and metrology assumptions. Parent review checked their visible support in each frozen packet. An additional reviewer solved a sample from public inputs and found issues with axis or datum cues that went back to rendering. Several scenes use calibrated fixture views and should be interpreted in that visual domain. Source review and replay (`work_dirs/runs/benchmark-270/admission.json`) · Sample blind review (`work_dirs/runs/benchmark-270/authoring/wave-b/cross-blind.md`)

The review caught an unintended physical bridge between two tray supports in 263 and a sight gauge whose blue liquid surface disagreed with its marker in 268. The final packets show a freestanding screen in the first and the aligned liquid surface in the second. In 269 additional private controls uncovered a leak where one close camera showed part of the neighboring screen. Both slot views were cropped to the relevant active face, and signed rulers maintain their common datum.

## Direct evaluation protocol

Both conditions receive the same exact public question, ordered options and original PNGs. The current direct evaluator appends the boxed-answer instruction and uses exact letter-set scoring. The Qwen3.8-27B condition uses thinking, the archived sampling parameters and a 32,768-token context. GPT-5.6 Sol uses medium reasoning effort through the Responses API. Both conditions have empty tool lists. The historical 240-item inputs are outside this run.

The recaptured version of 269 is the only version sent to either model. The initial run had queued the earlier packet, which was suspended before either request was created. The final run accepts earlier receipts only after verifying each original request's image manifest, prompt, proof, model settings and protocol against the final freeze. Four unsubmitted Qwen requests were assigned to the idle GPU with the same model and request settings. Each model received each case once.

## Sol response findings

Sol correctly answered 15 of 30 items, including 8 of 12 medium-intended and 7 of 18 hard-intended items. It selected a registered alternate key on seven of its 15 misses. A matching key alone has limited explanatory value. In 245 Sol identifies both admissible cable branches and their corresponding trays, then fails to use the pictured empty outer stops. In 255 it counts the nine-unit floor plan for the C guide and omits its five-unit rise. In 257 it counts the first angular coincidence as a strike even though the vane is beyond reach. In 264 it names the brown spare frame and returns the exact key for that frame. Visible-response audit (`work_dirs/runs/benchmark-270/sol-failure-audit.json`)

The sign convention in 260 warrants particular care. The mounted belt crosses, and the phase register reports a signed drive. The proof applies the reported direction in each indexed scale. The visible reply instead interprets the two wheels as having opposite signs, and reversing white while leaving green forward reproduces its answer in the numeric trace. This miss includes an interpretation issue in the fixture notation. It remains in the frozen denominator. Without it, Sol's descriptive hard-intended score is 7 of 17.

Sol accuracy across hidden-state levels 0, 1 and 2 is 3/3, 9/19 and 3/8. Across final geometric levels 0, 1 and 2 it is 1/3, 9/15 and 5/12. The hidden-state axis shows a directional association in this small selected cohort. The final-geometric axis is uneven. Both categories share answer formats and case families in unequal proportions, so these values serve as a prospective check on the annotations and do not fix a scoring weight.

## Paired scores

| Design target | Questions | Qwen3.8-27B | GPT-5.6 Sol Medium |
| --- | ---: | ---: | ---: |
| Medium | 12 | 5/12 (41.7%) | 8/12 (66.7%) |
| Hard | 18 | 4/18 (22.2%) | 7/18 (38.9%) |
| All additions | 30 | 9/30 (30.0%) | 15/30 (50.0%) |

Both models answered seven items correctly and missed thirteen. Sol alone answered eight correctly, and Qwen alone answered two correctly. All 60 scored responses produced a valid final box. The continuous-event family was the least solved by both models in this cohort, with Qwen 0/5 and Sol 1/5. On 269 Qwen read the strips as objects at different depths despite their shared receiver and did not use the two screen apertures. Sol returned the verified AB. Paired case results (`work_dirs/runs/benchmark-270/30-case-paired.tsv`) · Axes and family rollup (`work_dirs/runs/benchmark-270/30-case-boxed-summary.json`) · Final prediction lock (`work_dirs/runs/benchmark-270/boxed-final/prediction-lock.json`)

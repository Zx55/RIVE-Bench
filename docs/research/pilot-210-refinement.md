# Evidence and image-order refinement at 210 items

The corpus audit selected seven geometry upgrades. Each targets an exact shortcut that reproduced the earlier answer. The new scenes preserve readable comparisons and require the intended observations to affect the result. Corpus audit (`work_dirs/runs/benchmark-210/corpus-audit/review.md`)

| Item | Earlier → revised key | Verified change |
| --- | --- | --- |
| 016 | B → D | The keyed pockets and post require a clockwise quarter turn. Extending the detached arrow in screen coordinates would still select B. |
| 132 | ABD → BD | The near jamb rejects A and the latched screen rejects C. Omitting either obstacle admits a different incorrect candidate. |
| 181 | BC → BC | Two laterally separated lamps cast nonnested shadows behind the finite screen. The individual full-shadow sets are BCD and ABC. |
| 193 | ABD → ABD | Walk A hands off between mirrors. Walk C has two visible endpoints and an interior gap of 7/3 survey units. Checking only the endpoints gives ABCD. |
| 194 | ACD → CD | The near portal alone gives ACD and the far portal alone gives BCD. The combined visible fractions are 3/10, 0, 2/3 and 1. |
| 204 | ACD → ACD | B has degree two on the bridge joining two cycles. A closed route through B would need to reuse a segment, while A, C and D lie on cycles. |
| 210 | ABC → AB | The allowed flow across the interbank lip is K to J. Treating the lip as bidirectional admits C, and an independent right-bank sill determines whether D is reached. |

The primary and answer-changing control for each revised case have four Lean option verdicts and source sufficiency receipts. The parent replay checks the receipts and re-exports the reviewed public bytes. The source claims are conditional on the recorded scene and image observations. Revised proof and packet index (`work_dirs/runs/benchmark-210-refinement/upgrade-lock.json`)

## Supplemental view order

Items 101–180 previously put supplementary views at the end. Seed 211 spreads their positions across packets of the same length, preserving the relative order of proved originals. Positions change in 64 of the 80 items. The end remains one possible position. The frozen question in 109 still identifies the same photographs as Image 1 and Image 5. The order audit checks the image bytes, question, choices, source scope and answer for every reordered packet, and the private profiles and numbered solution references use the resulting display positions. Order lock (`work_dirs/runs/benchmark-210-refinement/order-lock.json`)

The refinement keeps 210 case identities. Existing accuracy tables describe the earlier frozen packet versions. Earlier board (`work_dirs/runs/benchmark-210-refinement/candidate-board.json`) · Manifest and key changes (`work_dirs/runs/benchmark-210-refinement/changes.json`)

## Follow-up on projected order, finite mirrors, and hinge axes

| Item | Earlier → revised key | Required original views in display order | Shortcut check |
| --- | --- | --- | --- |
| 154 | AC → AC | 1, 2, 3, 5 | Looking through only the blue cover yields ACD. Looking through only the ochre cover yields ABC. Without the installed frame in Image 3, the swapped hinges give B with identical pixels in the four remaining images. |
| 198 | ACD → ACD | 2, 3, 4 | Checking only the ends gives ABCD. Both projected crossings for B precede its start. The question places endpoints and centers at whole grid ticks, and every measured coordinate interval contains one such tick. |
| 199 | ABC → C | 1, 3, 4 | Checking only the finite silver face gives ABC. Checking only the finite brass face gives CD. With a ±3 px reading tolerance, the smallest remaining bounce-to-edge margin is 0.148 plan units. |

The three final Blender packets passed source review, four Lean option checks per state, and independent byte-for-byte reproduction of the proof receipts and public exports. Each packet retains its supplemental observation in its previous display position. Board after these three changes (`work_dirs/runs/benchmark-210-followup/candidate-board.json`) · Independent verification and visual review (`work_dirs/runs/benchmark-210-followup/upgrade-lock.json`) · Manifest and key changes (`work_dirs/runs/benchmark-210-followup/changes.json`)

## Follow-up on slot clearance and one-way reachability

| Item | Earlier → revised key | Required original views in display order | Shortcut check |
| --- | --- | --- | --- |
| 144 | C → C | 1, 2, 4 | The far slot previously identified C by itself. It now admits B and C, while the near slot admits C and D. C passes both, with a minimum residual margin above 0.38 plan units across the decisive comparisons after ±3 px reading error and wall depth are included. |
| 201 | AC → A | 1, 2, 3 | Following only entry S still gives AC. Entry T reaches ABD, so the directed intersection is A. Treating the installed ramp as bidirectional yields ABD. The private reversed-ramp control yields BD. |

Each revised packet retains its supplemental image in the same position. Independent Lean verification covers all four options in the released state and the private answer-changing state for each case. The checked receipts and re-exports match byte for byte. This batch changes two manifests. Model results are matched from archived receipts by exact packet version. Current 210-item board (`work_dirs/runs/benchmark-210-final-refinement/candidate-board.json`) · Independent verification and visual review (`work_dirs/runs/benchmark-210-final-refinement/upgrade-lock.json`) · Manifest and key changes (`work_dirs/runs/benchmark-210-final-refinement/changes.json`)

## Changed-only boxed retest

The 12 revised packets each received one direct, no-tool generation from Qwen3.8-27B with thinking and 32,768-token context, and one from GPT-5.6 Sol with medium reasoning effort. All 24 new responses parsed with the same boxed protocol as the archived old responses. The comparisons use the exact old and revised manifest, prompt, and checked answer for each version. Items 132, 144, and 154 also move a supplemental image, and a single generation per version leaves sampling variation unresolved. Run configuration (`work_dirs/runs/benchmark-210-final-refinement/12-boxed/run.json`) · Prediction lock (`work_dirs/runs/benchmark-210-final-refinement/12-boxed/prediction-lock.json`)

| Model | Old | Revised | Wrong to correct | Correct to wrong |
| --- | ---: | ---: | --- | --- |
| Qwen3.8-27B | 6/12 | 6/12 | 144, 154 | 198, 199 |
| GPT-5.6 Sol Medium | 10/12 | 11/12 | 199 | None |

Two revised responses show the originally targeted shortcut returning a wrong answer. Sol checks the screen alone in 132 and keeps A in ABD. Qwen checks the silver mirror's span alone in 199 and keeps A and B in ABC. Sol's revised 199 identifies the rejection at each finite mirror and returns C. On 198, Qwen checks intermediate order but misregisters the blue marker's depth. Sol correctly rejects B for staying between the other markers throughout.

The recovered Qwen score in 144 still conceals a shortcut. Its local generation follows the gold slot-end markers to the same-colored cap C. The revised far-only geometry admits both B and C, while the color still selects C on its own. Sol gives only C, leaving its method unobservable. In 210, ignoring the interbank lip altogether also yields the revised key AB. Sol's visible explanation includes the correct inlet overflow threshold but leaves the lip direction unstated. Qwen reads the direction and keeps C dry but incorrectly includes D beyond that threshold. Paired results and per-item review (`work_dirs/runs/benchmark-210-final-refinement/12-boxed/paired-old-new.md`) · Residual shortcut checks (`work_dirs/runs/benchmark-210-final-refinement/12-boxed/residual-shortcuts.json`)

# Undercovered spatial reasoning expansion

Items 181–210 extend the 180-item board in three parallel author groups. The group assignments followed the [question-type audit](question-type-coverage.md), prioritizing light and shadow, optical visibility, projected appearance, timed events, and connectivity. The structural-v2 rubric ranks the expanded board independently of model results. The 80% / 60% / 40% easy / medium / hard accuracies are calibration references for GPT-5.6 Sol Medium.

## Authoring and review

| Items | Focus | Examples of answer-changing geometry |
| --- | --- | --- |
| 181–190 | Illumination, reflection, refraction, and apparent geometry | Intersect two cast-shadow footprints, propagate displaced rays through a parallel plate, and measure the surviving projected segments after clipping. |
| 191–200 | Direct and indirect visibility, perspective, and visible motion intervals | Check both legs of a mirror path, join two mirror visibility intervals, and clip the sightline of a sloped walk through finite openings. |
| 201–210 | Directed connectivity, projection, continuous mechanical events, and water paths | Separate levels at a projected crossing, account for dead travel, test continuous coverage of a finite hole, and propagate directed sill constraints before overflow. |

Each case progressed from a text and visual prototype to dressed Blender originals and a private answer-changing control. The review first checked how the visible evidence excludes a competing interpretation. It then checked the exact public renders, including the extra image and the cues that separate its hardware or setting from the working geometry. The images use calibrated exhibits and physical scale marks. The expansion tests reasoning over distributed geometric observations in that visual style.

The certified world and source conditions use the same frozen scene JSON. Reviews compare the source constraints with visible cues. The Lean audit checks four option verdicts per scene and four more for its private intervention, for 240 option verdicts across both variants. The source statements are conditional on the declared observations and their geometric model. The metrology checks that the image uncertainty interval isolates one marked tick cell. In 208 one center reading comes within 0.010 tick of the cell boundary after the marker perturbation, while its rejected coverage predicate retains four ticks of geometric clearance from the decision boundary.

The 30 packets include 99 sufficient originals and 30 supplemental views. The supplemental image shows spare hardware, a different fixture or a disconnected setting. Its published position is balanced within each four- or five-image packet group using seed 210, preserving the sufficient subset's relative order and its RGB bytes. All scene proof receipts and final public packets reproduce byte-for-byte. Every item is multiple-select. Eight keys contain one answer, ten contain two and twelve contain three.

Public evaluation receives the question, four options and the complete frozen RGB packet. Private geometry, proofs, controls, view roles and case tags stay outside the input. Frozen review and proof index (`work_dirs/runs/benchmark-210/admission.json`) · Supplemental positions (`work_dirs/runs/benchmark-210/packet-order.json`)

## Structural ranking

The final profiles trace the actual required branches and joins. Layout entries name supporting interfaces such as the two shutter planes or the light path through a mask. Independently rendered charts and purely projected comparisons add no layout load by themselves. The full 210-item board ranks to 63 easy, 84 medium and 63 hard. The 30 additions occupy 5 easy, 17 medium and 8 hard positions. The medium–hard boundary falls within a tie at score 108 under the existing release-number tiebreak. Ranked board (`work_dirs/runs/benchmark-210/210-ranked.json`)

## Evaluation

Both direct conditions use the same four options, original images and boxed-answer parser as the earlier wave. They run without tools. Qwen3.8-27B uses thinking and a 32,768-token context, with eight single-GPU workers and at most two active sequences per worker. GPT-5.6 Sol uses medium reasoning effort. The 180 earlier packets take their results from matching archived receipts.

| Cohort | Tier | Tier size | Qwen3.8-27B | GPT-5.6 Sol Medium |
| --- | --- | ---: | ---: | ---: |
| 30 additions | Easy | 5 | 3/5 (60.0%) | 3/5 (60.0%) |
| 30 additions | Medium | 17 | 4/17 (23.5%) | 10/17 (58.8%) |
| 30 additions | Hard | 8 | 4/8 (50.0%) | 6/8 (75.0%) |
| 30 additions | Total | 30 | 11/30 (36.7%) | 19/30 (63.3%) |
| Expanded board | Easy | 63 | 22/57 (38.6%) | 40/57 (70.2%) |
| Expanded board | Medium | 84 | 16/83 (19.3%) | 46/83 (55.4%) |
| Expanded board | Hard | 63 | 14/60 (23.3%) | 32/60 (53.3%) |
| Expanded board | Total | 210 | 52/200 (26.0%) | 118/200 (59.0%) |

Ten older items lack a matching current-version receipt. Both models have results for all 30 additions. Qwen hit the context limit on 183. Sol's empty set on 195 failed the boxed parser and also disagreed with the checked answer. Both results count as errors. The initial packet set scored 10/30 for Qwen and 18/30 for Sol. The final version uses the two new receipts for the unit-label correction on 205. Among the final 30, both models solve eight, Qwen alone solves three, Sol alone solves eleven and neither solves eight. Final new-item results (`work_dirs/runs/benchmark-210/new-30-accuracy.json`) · Exact-version cohort results (`work_dirs/runs/benchmark-210/210-v2-accuracy.json`) · Initial prediction lock (`work_dirs/runs/benchmark-210/boxed/prediction-lock.json`) · 205 prediction lock (`work_dirs/runs/benchmark-210/205-boxed/prediction-lock.json`)

### Coverage

| Tag | 180 items | 210 items | Qwen3.8-27B on additions | GPT-5.6 Sol Medium on additions |
| --- | ---: | ---: | ---: | ---: |
| Illumination | 6 | 13 | 1/7 | 4/7 |
| Projected appearance | 4 | 11 | 3/7 | 4/7 |
| Event timing | 9 | 17 | 2/8 | 6/8 |
| Connectivity | 7 | 11 | 2/4 | 4/4 |
| Reflection | 9 | 16 | 3/7 | 3/7 |
| Refraction | 1 | 4 | 0/3 | 2/3 |

These tags overlap. The new reflection cases are harder than the new timing and connectivity cases for Sol in this set, with small denominators and different tier mixes. Question and reasoning type results (`work_dirs/runs/benchmark-210/210-type-coverage.json`) · New-item tag results (`work_dirs/runs/benchmark-210/new-30-type-coverage.json`)

### Reasoning audit

Sol's hard accuracy on the additions is 6/8. This wave increases coverage of rare mechanisms but misses the desired hard calibration. Some difficult geometry is directly recoverable from the keyed layouts. On 194 Sol recovers the three-dimensional portal projections and the four correct visible fractions. On 206 it correctly composes the two duct routings and applies the capped port.

Two hard exact matches have incorrect intermediate geometry. On 181 Sol reports a common shadow ending at 30.67 instead of 28. Both intervals give the same full-mat answer. On 210 it treats the interbank lip as bidirectional yet selects the correct downstream basins. For 197 the predicted set also matches an independently constructed longer-stop control. Its response describes both moving apertures but gives no numeric stop value, so the cause of its extra C remains uncertain.

The first pass of 205 exposed a scale-label ambiguity. The revised flag plate explicitly identifies full pitches for the red rows and half pitches for the blue and amber rows. The geometry and four Lean option verdicts reproduced from the revised scene. Both models went from CD to BCD. Sol applies the scale ratio, gear ratio and take-up in its revised response. Qwen uses the scale labels and gets the right set with approximate coordinates and without incorporating the full drive relation. Verified revision (`work_dirs/runs/benchmark-210/author-c/205-units/final-handoff.json`) · Retest scores (`work_dirs/runs/benchmark-210/205-boxed/scores.json`)

Other Qwen misses have distinct causes. On 191 it treats different positions in a level floor plan as different elevations. On 197 it translates both shutters toward the target instead of following their indicated opposite in-plane directions. On 200 it uses a range of angles under the critical angle even though the two hoods fix the incident directions. 191 response (`work_dirs/runs/benchmark-210/boxed/responses/qwen/191/result.json`) · 197 response (`work_dirs/runs/benchmark-210/boxed/responses/qwen/197/result.json`) · 200 response (`work_dirs/runs/benchmark-210/boxed/responses/qwen/200/result.json`)

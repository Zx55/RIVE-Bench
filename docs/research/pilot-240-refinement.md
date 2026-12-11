# Shortcut refinements and difficulty annotation pilot

Four revised items replace the corresponding versions on the 240-item board. Prototype review preceded Blender rendering. Original-image review and independent Lean replay covered each admitted release and its private control. The new board preserves every other packet. Acceptance receipts (`work_dirs/runs/benchmark-240-refinement/admission.json`) · Frozen board (`work_dirs/runs/benchmark-240-refinement/candidate-board.json`)

| Item | Checked base, earlier → revised | Private control | Old shortcut on the revised release |
| --- | --- | --- | --- |
| 144 | C → C | D | Matching the brass sleeves to a target finish selects B. The near sleeve rejects its ray. The near and far sleeves individually admit CD and BC. |
| 210 | AB → ABC | ABCD | Omitting both mounted sills gives AB. Treating their directions as reversible gives ABCD. The installed J→K sill carries water to C. The low D→J check sill keeps D dry from J. |
| 225 | D → CD | D | Matching the left bench cassette to the first cam and the right cassette to the second yields D. The installed linkage instead gives square to the first cam and fork to the second. The first five images are byte-identical between base and control. |
| 239 | D → C | AB | The archived brace-index calculation would exclude C because its estimated width is 12 and the span is 10. The actual width is 7. D reaches distinct rated anchors but its width of 10 exceeds span 8. |

All eight public and control worlds have a conditional source theorem and four individual Lean option verdicts. Separate re-export reproduces all four public packets byte-for-byte. The closest measured source margins after the specified perturbations are 0.378 geometry units for 144 in base, 0.170 crest units for 210, 0.270 tick for a positive 225 base decision and 0.106 tick for its weakest negative control decision. The 239 C clearance exceeds 2.427 units and D overruns its stops by at least 1.397 units. Final image review (`work_dirs/runs/benchmark-240-refinement/parent-visual/`)

## Difficulty annotation pilot

Two reviewers independently annotate the same sixteen unchanged, exact-manifest cases across five easy, five medium and six hard positions on the prior ranking. They use reviewed source derivations and the listed originals. The packet fixes the sufficient-view count and provides the checked key. Previous scores, model answers and each other's annotations are outside the review bundle. The score keeps the six structural-v2 weights and the 30/40/30 board split. Frozen protocol (`work_dirs/runs/benchmark-240-refinement/annotation/protocol.md`) · Sample (`work_dirs/runs/benchmark-240-refinement/annotation/sample.json`)

The annotations use the shortest graph of semantic pre-query transitions. Unit conversions and repeated option arithmetic are grouped within a transition. A counted join uses independent branches to recover a common hidden state. Final gates contribute under the judgment component. For a motion judgment, an answer-changing missed interior event or time-window condition is recorded with the relevant shortcut. Layout counts physical interfaces and sufficient-view count uses the fixed reviewed subset.

| Comparison | Result |
| --- | ---: |
| Independent exact total and six-component agreement | 5/16 |
| Independent mean absolute total difference | 16.25 points |
| Independent median absolute total difference | 15 points |
| Independent largest absolute total difference | 45 points |
| Independent agreement on D / A / J / Q / L / V | 11 / 14 / 14 / 12 / 10 / 16 of 16 |
| Equivalent compact and expanded graphs, after semantic contraction | 28/28 |
| The same expanded graphs if each arithmetic substep accrues depth | 28/28 changed totals |

The equivalence test expands reviewer-supplied computations within their declared semantic steps and contracts the resulting graph. It checks decomposition invariance given agreed state identities. Independent review still disagrees about those identities and layout boundaries. In 236 one reviewer models seating and back-face re-expression as two hidden-state steps, admits a competing binding, and counts two screen interfaces. The other composes the two known transforms and applies two final direction predicates. The scores are 106 and 61. In 198 one reviewer puts the crossover equations entirely in the whole-walk judgment and the other records an extra hidden state and join. The scores are 33 and 68. Adjudication groups the known transform in 236 and the final crossover calculation in 198. Independent comparison and graph scores (`work_dirs/runs/benchmark-240-refinement/annotation/comparison.json`) · Adjudication (`work_dirs/runs/benchmark-240-refinement/annotation/consensus.json`)

## Trial ordering

The reference ordering uses the current profiles on the four revised releases and preserves the other 236 profiles. The three trial orderings each replace the same sixteen profiles with the annotations from reviewer A, reviewer B, or the adjudication. The other 224 profiles keep their reference scores. Each ordering contains 72 easy, 96 medium and 72 hard items. The independent A and B orderings disagree on eight tier assignments. The adjudicated trial changes 21 tier assignments relative to the four-revision reference, including ten directly reannotated cases and eleven shifted by the cutoffs.

The hard boundary in the adjudicated trial falls within a score tie at 108. Cases such as 214, 228 and 140 move from hard to easy under the mixed-profile trial. A case-family-wide migration would also change the reference distribution, so these movements quantify ranking sensitivity to reannotation. Four-revision reference ranking (`work_dirs/runs/benchmark-240-refinement/240-ranked.json`) · Adjudicated trial ranking (`work_dirs/runs/benchmark-240-refinement/annotation/240-trial-consensus.json`)

## Changed-only evaluation

Only the four revised packets received fresh model calls. Both conditions used the public question, options and frozen originals with the same no-tool boxed protocol. Qwen3.8-27B used thinking with a 32,768-token context and four single-GPU replicas. GPT-5.6 Sol used medium reasoning effort. All eight responses parsed. The other archived results are joined only when their packet, prompt and key match. Prediction lock (`work_dirs/runs/benchmark-240-refinement/boxed/prediction-lock.json`) · Paired result file (`work_dirs/runs/benchmark-240-refinement/paired-old-new.tsv`)

| Item | Checked key, earlier → revised | Qwen3.8-27B, earlier → revised | GPT-5.6 Sol Medium, earlier → revised |
| --- | --- | --- | --- |
| 144 | C → C | C → B | C → C |
| 210 | AB → ABC | ABD → ABCD | AB → ABC |
| 225 | D → CD | D → D | D → CD |
| 239 | D → C | CD → AD | D → C |
| Correct |  | 2/4 → 0/4 | 4/4 → 4/4 |

On 144 Qwen cites the highlighted B cap. Its described descending ray misses the near opening. Sol explicitly computes both of C's crossings. On 210 both models include C using the new J→K edge. Qwen recognizes the low D→J direction and incorrectly puts the separate incoming paths to D below overflow. Its prediction coincides with the undirected diagnostic for a different stated reason. Sol misreads S→J as 7 instead of 2, which leaves the path below overflow in either case.

On 225 Sol binds the installed rates (3, 2) and computes C and D's two valid dwell intervals. Qwen returns the same key as the old positional shortcut. Its response gives different timer settings and does not expose an installed-rate comparison. On 239 Sol selects the right set but still adds local brace indices to the occupied width. This second incorrect formula gives 8 for C, which also passes a span of 10. The older index expression gave 12 and would now reject C. One generation per model and packet provides a diagnostic observation for each revision.

The offline trial includes exact receipts for 172 of 240 items. Sol scores 36/46 easy, 45/76 medium and 29/50 hard under the adjudicated trial. The equivalent reference counts are 36/46, 42/74 and 32/52. These figures regroup the same matched outcomes across partially migrated ranks. Both models preserve overall denominators and successes across the two orderings. Reference rollup (`work_dirs/runs/benchmark-240-refinement/240-v2-accuracy.json`) · Trial rollup (`work_dirs/runs/benchmark-240-refinement/240-trial-accuracy.json`)

## Second annotation pass and tier composition

The same two reviewers independently reannotated the same sixteen packets with the tightened [annotation rules](../benchmark/annotation.md). They did not open earlier scores, prior annotations, each other's output, or model answers in this pass. Both had previously annotated the packets. Cases 198 and 236 are shared worked examples and are excluded from the primary comparison. The packet hashes, six weights and score caps remain fixed. Protocol and sealed comparisons (`work_dirs/runs/benchmark-240-refinement/annotation-round-2/comparison.json`)

| Agreement metric | First pass | Second pass |
| --- | ---: | ---: |
| Exact total, all 16 | 5/16 | 6/16 |
| Exact total, excluding worked examples | 5/14 | 4/14 |
| Exact six-component profile, excluding worked examples | 5/14 | 4/14 |
| Mean absolute difference, excluding worked examples | 12.86 | 11.79 |
| Median absolute difference, excluding worked examples | 7.5 | 10.0 |
| Depth D agreement, excluding worked examples | 11/14 | 12/14 |
| Independent join J agreement, excluding worked examples | 13/14 | 12/14 |
| Physical layout L agreement, excluding worked examples | 9/14 | 9/14 |

The worked scores agree at 33 for 198 and 61 for 236. After semantic identities are fixed, all 22 expanded derivations recover the compact score upon contraction. Across blind-to-output annotations, the new guide mainly improves the depth boundary. Case 037 has the largest remaining difference, 94 versus 44, when projected pipe overlap is treated as positive evidence for a plausible installed connection by one reviewer. Case 228 gives 76 versus 41 depending on whether the visually specified stop, dwell and return rate form a pre-query state or remain part of the final interval evaluation. Adjudication uses the visible pipe fittings in 037 and the already fixed motion parameters in 228. Case-level adjudication (`work_dirs/runs/benchmark-240-refinement/annotation-round-2/consensus.json`)

The composition test replaces only the sixteen adjudicated profiles and orders all 240 items with the existing weights and tie-breakers. The other 224 profiles retain their reference values. Each split uses the same order. The archive supplies exact-version model outcomes for 172 items. No predictions were collected for this analysis.

| Easy / medium / hard split | Tier | Items | Qwen3.8-27B | Sol 5.6 Medium |
| --- | --- | ---: | ---: | ---: |
| 30 / 40 / 30 | Easy | 72 | 14/47 (29.8%) | 37/47 (78.7%) |
| 30 / 40 / 30 | Medium | 96 | 15/75 (20.0%) | 44/75 (58.7%) |
| 30 / 40 / 30 | Hard | 72 | 12/50 (24.0%) | 29/50 (58.0%) |
| 40 / 40 / 20 | Easy | 96 | 19/68 (27.9%) | 50/68 (73.5%) |
| 40 / 40 / 20 | Medium | 96 | 14/71 (19.7%) | 41/71 (57.7%) |
| 40 / 40 / 20 | Hard | 48 | 8/33 (24.2%) | 19/33 (57.6%) |

Relative to each split's reference ordering, the new profiles move 23 cases between tiers in either split. Independently ranking with reviewer A or B gives four different tier assignments under either split. Both hard cutoffs land in ties on total, core and depth. Under 40/40/20, the moved hard-to-medium ranks 49–72 have 10/17 Sol correct among matched receipts. The retained top 48 score 19/33 on Sol. The narrower hard tier offers little empirical separation on this ranking and expands easy with a lower-scoring slice. Keep 30/40/30 as the working allocation and retain 40/40/20 as a composition sensitivity report. 30/40/30 trial (`work_dirs/runs/benchmark-240-refinement/annotation-round-2/240-consensus-30-40-30.json`) · 40/40/20 trial (`work_dirs/runs/benchmark-240-refinement/annotation-round-2/240-consensus-40-40-20.json`) · Split comparison and cutoffs (`work_dirs/runs/benchmark-240-refinement/annotation-round-2/split-comparison.json`)

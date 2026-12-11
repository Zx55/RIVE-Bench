# Failure-led authoring and structural difficulty

This review starts from the same exact 240-packet board and the adjudicated 30/40/30 trial ordering. The trial reannotates 16 items and preserves the other 224 profile values. Archived no-tool boxed results match 172 packets by digest. The 125 matched medium and hard items contain 52 Sol Medium misses. Qwen also answers 42 of those incorrectly, correctly answers nine, and has one incomplete response. Exact-version rollup (`work_dirs/runs/benchmark-240-refinement/240-v2-accuracy.json`) · Trial ordering (`work_dirs/runs/benchmark-240-refinement/annotation-round-2/240-consensus-30-40-30.json`)

## What the visible answers show

| Primary finding in Sol's visible answer | Items | Examples and design implications |
| --- | ---: | --- |
| Object, reference frame or active mechanism | 13 | 064 treats the crossed belt as same-sense. 167 reads the movement direction but accepts the wrong tread. Put two initially plausible correspondences in the same world and give the solver a visible selector. |
| Finite geometric constraint or physical path | 12 | In 132 the model checks the screen and admits A, whose ray hits the near jamb. In 163 straight distances omit an obstacle and the rise in a valid guide. Give separate constraints different answer-changing roles. |
| Hidden-state reconstruction | 5 | 053 puts the viewpoint under the height notch at the horizontal origin. The two visible sight planes establish a different viewpoint. Make the hidden state matter independently of the final test. |
| Readout of the physical reference | 5 | 213 recovers the tag correctly and substitutes the wrong lower edge of the aperture. 220 uses the ruler ends for the compared strip. Use visible physical endpoints and well-separated decisions while keeping this error type separate from reasoning difficulty. |
| An interior event, recurrence or time window | 5 | 197 admits a second episode for C that begins after the actual stop. Its predicted set matches the longer-stroke control. The visible explanation omits the stop value, leaving the exact cause open. |
| Detailed cause unlocalized | 11 | Includes boxed-only responses and explanations that omit the measurements or operations needed to locate a causal divergence. |
| Source premise warrants review | 1 | The prior audit flags the simplicity premise in 014. Its current response also differs on the crossing count. Exclude it as a template for clean higher difficulty until the source interpretation is resolved. |

The labels describe visible output and the earliest defensible discrepancy. A trace can contain additional errors. A box can match a wrong heuristic by chance. The ledger binds every annotation to the exact manifest, response receipt and source derivation. The source discrimination claim is strongest where a wrong method has a separately checked key, such as the near-jamb omission in 132. 52-case ledger (`work_dirs/runs/benchmark-270-design/52-case-audit.json`) · Earlier source-quality audit (`work_dirs/runs/benchmark-210/corpus-audit/review.md`)

## Inspecting the current difficulty score

AUC here is the probability that an archived incorrect response ranks above an archived correct one on the measured scalar, with ties worth half. The medium/hard subset partly conditions on the score itself. Its results concern prioritization within the relevant authoring pool and do not calibrate the whole benchmark. Model formats, families and archival coverage affect the comparisons.

| Subset | Matched items per model | Sol structural-v2 total | Qwen structural-v2 total |
| --- | ---: | ---: | ---: |
| All items | 172 | 0.604 | 0.535 |
| All multiple-select items | 124 | 0.557 | 0.420 |
| Medium and hard | 125 | 0.516 | 0.490 |
| Medium and hard multiple-select | 106 | 0.485 | 0.408 |

On the medium and hard items, the Sol discrimination values for dependency depth, binding, joins and final judgment are 0.499, 0.515, 0.500 and 0.490 respectively. The normalized pilot helps annotators agree on how to count a composed transform. These archived outcomes give little evidence that changing the existing component weights would separate the middle and upper difficulty ranks. The AUC reflects observed outcomes from one selected receipt per packet and model. Reproducible component screen (`work_dirs/runs/benchmark-270-design/score-screen.json`)

### Difficulty witnesses to pilot

Keep the existing functional profile for describing the argument. In a separate trial, annotate two ordinal axes using observable counterexamples. Publish the axis values and supporting worlds or checked shortcuts before seeing trial model answers.

| Axis | Level 0 | Level 1 | Level 2 |
| --- | --- | --- | --- |
| Hidden-state discrimination | The required state is given by readable labels, signed marks or a direct observation. | Two physically feasible states have different option keys and agree with a named observation subset. A further original observation rules out one. | Two distinct evidence decisions remain necessary along the shortest solution, and each eliminates a surviving answer-changing state. |
| Final geometric discrimination | A local readout or a direct comparison of known quantities. | A finite boundary, a whole object, or a separately necessary gate invalidates a concrete simpler answer. | A certified interval, path or topology criterion invalidates a local or endpoint shortcut despite matching all of that shortcut's tested features. |

Require a physical reason the alternate world fits the same partial observations. A later measured fact may constrain an independent parameter without creating a second distinct decision. Require a computed option flip for every claimed final shortcut. One accepted example is a walk with the same order at both endpoints and a different interior order. Use one witness per distinct state or terminal failure, even when it takes several arithmetic steps to demonstrate it. Keep image readability and perturbation margins as admission evidence and record their failures separately.

Validate this two-axis scheme first on matched designs with a common layout and answer format. A useful pair holds the geometry of the final query fixed and changes whether the installed identification is directly given or recovered from competing observations. Another holds the recovered state fixed and changes whether a competing candidate passes all endpoint checks. Measure reviewer agreement without shared worked examples, then compare the two axes on scene families outside the examples. Freeze the production rubric after this trial.

## Thirty authoring candidates

The candidates cover six failure families with five designs each. Planned difficulty is 18 hard-intended and 12 medium-intended. The counterfactuals test answer-changing evidence selection, a genuine hidden state, finite geometry, continuous events, connectivity and physical datum applicability. Six representative text prototypes have exact arithmetic or graph witnesses. Examples include a reversal-versus-identity alignment giving D versus AB and a directed service cut giving D versus CD when a parallel connection is omitted. The remaining designs enter numeric prototype review with explicit target failure modes. Final public images, option checks and keys follow the source-review workflow. Thirty text prototypes (`work_dirs/runs/benchmark-270-design/30-text-prototypes.md`) · Exact pilot witnesses (`work_dirs/runs/benchmark-270-design/prototype-witnesses.json`)

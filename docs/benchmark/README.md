# Benchmark research design

## Motivation

Frontier vision models and tool-augmented systems such as GCA and SpatialClaw have improved results on established spatial benchmarks. Scores on those benchmarks provide limited evidence about how the same systems handle more complex observation conditions that occur in physical scenes. The 200-item benchmark extends that evaluation coverage to questions whose answer depends on spatial state that must be inferred from indirect or distributed visual evidence. [GCA](https://arxiv.org/abs/2511.22659) · [SpatialClaw](https://arxiv.org/abs/2606.13673)

The scenes use physical constraints that occur in real tasks. A reflection and a cast shadow can jointly localize an unseen target before testing a sightline. Separate views of partially occluded plumbing can reveal which feed is connected before testing where water reaches. The complexity comes from integrating the evidence and resolving plausible spatial alternatives that lead to different answers. [Reflection and shadow case](../../src/spatial_benchmark/dataset/cases/case_196_pool_reflection_shadow_lintel/solution.md) · [Connected feed case](../../src/spatial_benchmark/dataset/cases/case_108_folded_tank_connected_mats/solution.md)

## Research question

Can models recover a task-relevant hidden spatial state from indirect or distributed visual evidence, then use that state to make a separate geometric judgment? The state might be a target position, an attachment, usable clearance, or a connection between endpoints. The final query might ask about visibility from another position, clearance along a path, or what remains connected after a change. For example, the model may use a mirror to localize an umbrella, combine views to establish the doorway geometry, and then decide whether the umbrella is directly visible from the mat outside.

The answer must follow from the smallest validated set of admissible original views and the public setup. Several reconstructions can remain consistent with the inputs if all yield the same answer. The images carry the geometric evidence. The question identifies the target, the requested judgment, and any assumptions needed to interpret it.

## Contributions

1. **A 200-item benchmark for indirect spatial reasoning.** Each item requires recovering an answer-bearing state and using it in a separate geometric judgment. The frozen board covers 14 question types and seven reasoning tags. The main evaluation reports overall and tier-level accuracy for six model–harness systems on this board. [Case catalog](cases.md) · [Main results](../research/benchmark-200-curation.md#main-results)
2. **Machine-readable scenes, computable queries, and verified answer keys.** Each executable world carries a formal query with checkable option predicates. Lean checks the option verdicts and, for determinate items, proves agreement across worlds admitted by the declared source constraints. Image and language review checks that the frozen inputs support those constraints and the intended query. [Formal verification](../architecture/formal-verification.md) · [Release protocol](evaluation.md#primary-release-inputs)

The same scene and query definitions support matched diagnostic variants. Change an answer-bearing world parameter, render the resulting observations from the same cameras, and recheck the option verdicts. The 30-pair study demonstrates this reuse. The planned intermediate-state comparison probes which errors are reduced when the state is supplied. [Research progress](../research/README.md) · [Answer-changing study](../research/answer-change.md)

## Relationship to existing benchmarks

| Related benchmark | Comparison relevant to this benchmark |
| --- | --- |
| MMSI-Bench, VIEW2SPACE, and MindCube | MMSI-Bench covers multi-image spatial relationships, includes multi-step reasoning, and analyzes errors from annotated solutions. VIEW2SPACE tests sparse multi-view reasoning and builds graded multi-hop tasks. MindCube evaluates spatial mental models from limited views and studies intermediate views and maps as scaffolding. The 200-item board focuses on indirect evidence for an answer-bearing state, followed by a distinct geometric judgment checked against that evidence. [MMSI-Bench](https://arxiv.org/abs/2505.23764) · [VIEW2SPACE](https://arxiv.org/abs/2603.16506) · [MindCube](https://arxiv.org/abs/2506.21458) |
| Frame Evidence, CausalSpatial, and CST-Bench | Frame Evidence uses joint scoring for matched reference frames and image-evidence changes. CausalSpatial and CST-Bench test consequences of object motion or hypothetical scene changes. In the rendered answer-changing pairs here, both scenes are observable through their matched image packets, and wording and camera settings are shared. [Frame Evidence](https://arxiv.org/abs/2610.19564) · [CausalSpatial](https://arxiv.org/abs/2601.13304) · [CST-Bench](https://arxiv.org/abs/2611.07541) |
| VeriWorld | VeriWorld checks executable actions in interactive 3D environments and compares visual, structured, and combined inputs where those conditions are well defined. The planned state-supply diagnostic applies this comparison to fixed-view question answering with a preserved downstream judgment. The benchmark uses Lean to check option verdicts under declared observations. [VeriWorld](https://arxiv.org/abs/2611.30226) |
| MIRA-Bench and SpatialCast | The two benchmarks study reflected observations and cast shadows in depth. Those mechanisms are two families in the present benchmark, alongside mechanisms such as attachment, registration, and continuous motion. [MIRA-Bench](https://arxiv.org/abs/2610.41651) · [SpatialCast](https://arxiv.org/abs/2611.22657) |

## Difficulty and coverage

Use **evidence mechanism × dependency structure × queried quantity × layout complexity** to track coverage. The [case catalog](cases.md) starts with 30 candidate mechanism–dependency pairs. Pair those with compatible queries and layout families after screening for natural settings and source-only shortcuts. Use the four axes to track coverage and choose informative comparisons across the design space.

Use multi-label question types for the final geometric judgments and separate reasoning tags for operations such as reflection or continuous motion. The annotations join to frozen packets for coverage reports. [Question type catalog and usage](question-types.md)

Record the shortest validated source-only solution as a dependency graph from visible clues through recovered state to the answer. Describe its depth and required cross-view bindings. Reclassify the case if review finds a simpler supported solution. Record the query and evidence load using the following fields.

| Field | What to record |
| --- | --- |
| Queried quantity | The final geometric quantity or predicate explicitly asked for, such as clearance, relative direction, or visibility. Record its type and count the distinct final quantities explicitly requested. |
| Intermediate quantities | The geometric facts the solution has to recover on the way to the answer, such as an umbrella location, an observer frame, or a doorway width. |
| Required clue count | Count independently necessary visual constraints in the smallest reviewed sufficient solution. Count repeated observations once when they support the same constraint. Count observations separately when each contributes a distinct constraint needed for the answer, such as opposite bounds. Record required public premises separately. |
| Minimal image count | Count the images in the frozen smallest sufficient original packet validated within the eligible camera pool. One image can carry several clues, and one clue can require matching several images. |
| Other difficulty descriptors | Record geometric decision margin, background clutter, and the length of the longest inference path. |

### Layout complexity

Represent an indoor layout as a region graph in the text prototype. Nodes identify rooms and distinct connecting zones. Edges identify relevant interfaces such as doorways, hall junctions, or stairs, with their geometric relation. Record total rooms and the task-relevant rooms and zones separately. The task-relevant subgraph includes cue locations, the query endpoints, and plausible branches that the solver must rule out. Count the distinct interfaces required by the reviewed solution. Classify a single task-relevant zone as local. For connected multi-zone layouts, record whether the task-relevant graph is a chain, has branches, or contains a loop. Extra rooms outside the inference stay in the total count.

Plan the images around the clues the solver needs. Record the full solver-visible count separately from the sufficient subset size used by structural-v1. The latter contributes up to 20 of the 400 available score points. A text prototype with six or seven rooms can test how candidate views distribute the clues across a branched or cyclic layout. The MMSI-Bench paper reports a mean of 2.55 images and a maximum of 10 per question, providing a reference for multi-view scale. [MMSI-Bench, Table 2](https://openreview.net/pdf?id=gHRoX4vXm3)

For layout comparisons, hold the evidence mechanism, dependency structure, and queried quantity fixed where practical. Record changes in clue count, registration links, and minimal image count introduced by the layout. For example, a visibility question based on a mirror observation can use a short entryway chain or a branched home layout where a repeated doorway must be identified before transferring the target into the observer frame. A larger layout contributes to reasoning difficulty when the shortest reviewed solution depends on its additional interfaces or alternatives. [Reporting and calibration](evaluation.md#outcomes)

Keep a small number of cases whose verdict depends on fine measurement, including near-limit clearance. For the broader benchmark, let difficulty come from identifying the hidden state, combining visual clues, and applying the downstream geometry. Design decisive comparisons with visible margins. For a route-wide passability item, bound the full swept space on a feasible route and use a mandatory bottleneck to rule out a blocked route. A world proof establishes the simulated outcome. A source review must separately establish that the original images support the comparisons at the required precision. [Case 004, Two Carts to the Freight Lift](../research/service-corridor-proposal.md)

### Intended and observed difficulty

Assign an intended difficulty during authoring based on the shortest source-supported solution. The tiers describe how items are designed. Image count, room count, and motion can increase interpretation effort when they affect the solution. Keep readability, visual margins, and wording under source review at every level.

| Intended difficulty | Typical design |
| --- | --- |
| Easy | A readable cue fixes the object, reference, or correspondence. The solver transfers that cue and makes a local direction, position, or extent judgment. Case 029 uses a unique reversed pier pattern to transfer a position across a partition. |
| Medium | The solver combines observations to recover an installed state, orientation, or finite constraint, then uses it for a separate geometric decision. Case 016 has two plausible seated orientations until the post and hole settle the pose. The selected pose then determines the arrow ray. |
| Hard | Multiple plausible states survive a partial reading and independent cues must resolve them. A decisive geometric judgment can also require testing a full sweep, the interaction of finite barriers, or topology in three dimensions. Case 196 combines a reflection and a shadow to locate a hidden target before testing visibility. Case 200 needs the cord's depth and signed ring crossings to distinguish linking from an apparent pass. |

Report model accuracy by intended tier. Report observed agreement and disagreements on the exact same packets as a separate empirical view. If later work defines empirical difficulty groups, freeze the calibration model pool and report accuracy from separate systems. Track incomplete calls separately when characterizing agreement. [Retained-200 design and outcomes](../research/benchmark-200-curation.md#intended-difficulty-and-observed-outcomes)

<a id="difficulty-scores-and-tiers"></a>

### Structural profiling

Use the private `structural-v2` rubric to audit the shortest defensible argument from the reviewed images and reproduce structural ranking reports. Count each answer-changing operation once, and group routine arithmetic and repeated option checks. The private proof and visual review should identify a shortcut and an answer-changing witness when a final judgment depends on motion. [Annotation rules and worked examples](annotation.md) · [Authoring workflow](../architecture/authoring.md) · [Earlier structural difficulty study](../research/structural-difficulty-pilot.md)

| Component | Weight | Scoring rule |
| --- | ---: | --- |
| D, serial depth | 20 | Along the longest path before the final query, count signed bindings, witnessed aliases, derived states and independent joins. An explicit label match has zero depth. Cap at six steps. |
| A, competing associations | 15 | Count independently evidenced alternative bindings that change at least one answer. Preserve the losing association, its effect and the visible cue that rejects it. Cap at three. |
| J, independent joins | 15 | Count joins between independently necessary constraints. Preserve the competing result left by each separate branch. Cap at three. |
| Q, final geometric judgment | 10 | Use level 0 for lookup, 1 for a local comparison or fit, and 2 for multi-constraint feasibility or a complete motion that reduces to a simple envelope or fixed cross-sections. Use level 3 for a decisive interior extremum, signed event order, or interval overlap or connectivity. |
| L, task-relevant layout | 5 | Count physical interfaces required by the shortest solution. Cap at three. |
| V, sufficient originals | 3 | Count the number of required images beyond two. Cap at three. |

The raw score is `20 D + 15 A + 15 J + 10 Q + 5 L + 3 V`. Retain the core and layout/view subtotals. Keep legibility, boundary uncertainty, supplemental clutter, and answer-format effects as separate review fields. A motion seen in the stem or images receives its level from the requested judgment. For example, aligning a disk after it stops is a local judgment. Certifying clearance throughout a swing can require an interior extremum even when both stop poses clear. The profile can identify a checked derived step as part of the final query so it contributes to Q once.

New profiles set `judgment` explicitly. Older profiles keep their 0–4 `query_level` for v1 reproduction. The v2 migration maps an older unlabeled query to a maximum of 2 until it has an explicit scene-checked classification. A ranking report records its rubric and which rows use an explicit final judgment. Use the archived board, matching case profiles and `--rubric structural-v1` to reproduce the earlier contract.

A structural ranking report orders a frozen cohort by descending total, core and depth, followed by ascending release number. Its legacy 30/40/30 split assigns the first 30% to hard, the middle 40% to medium, and the last 30% to easy. Round each outer group to the nearest integer with half values rounded up. Record ties near the cutoffs. Compute model accuracy separately by joining exact public manifests, prompts and checked answers. Each tier reports the number of items and the number with matching evaluation receipts. [Reporting](evaluation.md#outcomes)

# Structural difficulty pilot

The release target is roughly 300–400 scored questions. The research question is how to grade intrinsic evidence demands independently of a particular model's score. Keep the model accuracy targets as external calibration observations. Existing tier labels and scores stay attached to their frozen checkpoint. [Checkpoint results](pilot-100.md)

## Ranked 40-item cohort

The cohort uses the 40-case checkpoint with the verified replacements for 024 and 030. Case 044 and archived cases are outside it. Every profile is bound to the final `item.json` digest. The scorer checked the manifest and every original's hash, view count, and graph reachability. Three parallel authoring passes and a final cross-case review applied the same rubric. The review used the source solutions and existing checks and was a retrospective annotation of frozen cases.

The ranked cohort contains 12 hard, 16 medium, and 12 easy items. Fifteen items change group relative to the archived evaluation. The 180-point hard cutoff separates 037 from 017 using effective dependency depth. The 120-point easy cutoff separates 012 from 016 and 026 by release number after the reasoning tie-breakers agree. The nearest-cutoff items should be interpreted as tied or close in difficulty.

The top five cases are 003 (295), 024 (270), 021 (240), 035 (240), and 004 (235). Cases 021 and 035 have equal raw totals and 021 has the higher reasoning subtotal. The seven-view rainwater case 033 scores 90 because explicit tags and a shared datum establish the links before the same local height test is applied to all options. The archived camera survey, casing, and spillway solutions assemble separately recovered quantities. The cross-case review scores those as derived relations. It reserves a join for independent constraints on the same state, as in the intersection of two optical bearings or a circle pair with an independent selector.

| Ranked tier | Items | Qwen3.8-27B | GPT-5.6 Sol Medium | Single choice | Multiple select |
| --- | ---: | ---: | ---: | ---: | ---: |
| Easy | 12 | 5 | 9 | 10 | 2 |
| Medium | 16 | 8 | 12 | 11 | 5 |
| Hard | 12 | 2 | 8 | 0 | 12 |

These counts regroup the archived boxed answers, including the new answers for the two replaced packets. They played no role in the calculation. Sol is correct on 75%, 75%, and 67% respectively. The current grouping has weak separation for this model, and the format mix also differs by tier. Specialized physical models, measurement precision, and visual search remain useful diagnostic fields outside the structural score. For example, 034 has a local final containment test and also requires Snell refraction.

Reproduce this checkpoint's private per-case report from the repository root at commit `efbbc9f`. Later case revisions carry new packet digests. The public checkpoint items and archived evaluation labels are preserved. [Existing-item refinement](existing-item-refinement.md)

```bash
BENCHMARK_RUNS=work_dirs/runs/benchmark-100
python -m spatial_benchmark.dataset.difficulty \
  "$BENCHMARK_RUNS/eval-boxed-revision40-20261124" \
  "$BENCHMARK_RUNS/structural-difficulty-40/ranking.json" \
  --replace-run "$BENCHMARK_RUNS/shortcut-revision-026-033/024/eval" \
  --replace-run "$BENCHMARK_RUNS/shortcut-revision-026-033/030/eval"
```

The local `ranking.md` presents the full sorted report with component scores and the archived answer breakdown. [Current rubric](../benchmark/README.md#difficulty-scores-and-tiers)

## Proposed measurement

Start from the shortest reviewed argument from the released originals. Annotate a directed acyclic graph whose source nodes denote visual evidence roles. The internal nodes denote a new answer-relevant association, frame, hidden state, or geometric judgment. Bundle routine coordinate arithmetic and repeated option tests. Look for a shorter supported argument. If the argument can bypass a planned node while still determining the checked answer, profile the shorter argument.

| Field | How to measure it |
| --- | --- |
| Explicit binding, B0 | A shared mark, identifier, or unit fixes the association directly. Record what states or coordinates it joins. Count distinct associations, with repeated observations of the same association represented once. |
| Signed binding, B1 | A reversal, rotation, handed correspondence, or ordered time relation changes the downstream state. Record the orientation or order that must be preserved. |
| Alias resolution, B2 | At least two associations fit local cues and can give different answers. Record the competing association, its conflicting downstream outcome, and the independent visible cue that rejects it. |
| Dependency depth | Count answer-relevant internal nodes on the longest path from evidence to judgment, using the same annotation granularity throughout a comparison. Photograph count is separate. |
| Constraint joins | Count nodes at which independent branches jointly constrain the same unknown. Verify that either branch alone leaves a decision-relevant alternative. A sum over already identified quantities and a repeated calculation across answer choices are counted under propagation or judgment. |
| Shortcut discrimination | Replace one recovered fact with a documented plausible heuristic and keep the query fixed. Record whether this substitution changes the checked option set. Where the behavior depends on measurement, check the result under widened original-image uncertainty. |
| Source readability and uncertainty | Record whether the disambiguating clue is visible at evaluation scale and the comparison stays resolved across the documented bounds. Use resolution stress and the source proof to flag metrology-sensitive items separately. |

A private matched completion gives a concrete way to validate an ambiguity claim. Consider the set of option outcomes compatible with the public premises and a stated subset of observations. Two checked worlds within that subset that give different choices establish a surviving ambiguity. Adding the decisive cue and checking a unique option outcome demonstrates resolution. Count only witnessed, answer-distinct alternatives. Continuous geometric possibilities that all imply the same option set are equivalent for this check. The pilot uses existing controls and does not enumerate all subsets or claim exhaustive counts.

## Ten-case scoring pilot

This smaller pilot applied the same component weights on a 100-point scale and tried fixed thresholds. The later 40-case ranking uses integer sums and cohort quantiles. [Current scoring and ranking contract](../benchmark/README.md#difficulty-scores-and-tiers)

```text
core = (25 B + 20 D + 20 J + 20 Q) / 4
load = (10 L + 5 V) / 4
total = core + load
```

| Component | Weight | Levels from 0 to 4 |
| --- | ---: | --- |
| B, binding | 25 | 0 shared frame and no distinct association, 1 explicit correspondences only, 2 one required signed correspondence, 3 at least two signed correspondences or one witnessed answer-changing alias, 4 coupled aliases or a nonlocal closure needed to distinguish one. Record alternatives and the rejecting cue for aliases. |
| D, serial dependency | 20 | Along the longest answer-relevant path count each binding that recovers orientation or resolves an alias, each derived relation, and each constraint join once. Include only internal inference before the final query. An explicit label match has zero cost here and is recorded under B. Cap at 4. Keep raw depth and component counts for diagnosis. |
| J, independent joins | 20 | Map 0, 1, 2, or 3+ joins to 0, 2, 3, or 4 points on this axis. Each join must combine constraints that jointly determine an answer-relevant state. Combining already known width and length into a box record is propagation. |
| Q, final geometric judgment | 20 | 0 direct readout, 1 one local relation or rank, 2 multiple distinct constraints in one local test, 3 coupled spatial checks such as multiple aperture banks, graph reachability, or interior sweep contact, 4 continuous or route-wide feasibility with segment coverage and bottleneck or counterexample checks where applicable. Treat multiple options that repeat the same predicate as one query. |
| L, relevant layout | 10 | Count required spatial interfaces such as a door, stair flight, or turn connecting task-relevant regions. Add one when an alternate spatial branch or a loop must be evaluated. Cap at 4. Count disjoint openings as separate interfaces where the proof uses both. Record the total room count separately for coverage. |
| V, minimal original packet | 5 | Award 0 for 1–2 originals, 1 for 3, 2 for 4–6, 3 for 7–8, and 4 for 9+. Count only originals in the reviewed frozen packet. |

The load contributes at most 15 points. A long explicit hand-off can have shallow effective serial dependence while keeping its packet load. A longer layout raises the score when its interfaces belong to the reviewed solution. The dependent hypotheses needed to align a repeated doorway are recorded under B and D. L captures the remaining spatial bookkeeping with a small budget. Visibility, geometric decision margin, option shortcuts, and within-family redundancy are reported separately. Use them to review the item before admitting it.

The pilot used provisional fixed bands below 30 for easy and at least 55 with a core of at least 45 for hard. The table retains those labels to make the pilot reproducible.

### What can be fixed at each build stage

| Stage | What to score and check |
| --- | --- |
| Question and text prototype | Author the hidden state, source roles, shortest intended dependency graph, decisive alternatives, relevant region graph, and final predicate. Estimate B, D, J, Q, and L from that graph. Record V as a planned range and report a provisional score range. Evaluate matched worlds or heuristic substitutions against the designed geometry. |
| Visual prototype | Check that each decisive feature is visible, that registration can be recovered, and that other cues still allow the designed alternative when the decisive cue is removed. Look for a shorter supported solution and update the graph. Refine the estimated camera count. |
| Final Blender render and private review | Review the exact originals at evaluation scale and find the smallest justified sufficient packet within the eligible camera pool. Document the scope of the minimality review. Check Lean option verdicts and source bounds and review any alternative completions needed to show relevant ambiguity. Recompute the score on the reviewed graph and exact view count. Freeze the profile, selected view order, and packet digest. |

For an intentionally insufficient item, verify that two completions remain compatible with the full original packet and disagree on the underlying geometric outcome. Score the reasoning needed to identify that ambiguity. The scored verdict is the explicit insufficiency choice. Review that the released originals convey the constraints needed for that finding.

### Scoring check

The offline scorer applies these rules to 10 previously annotated cases, spanning 12 packet versions. It uses newly reviewed Q and L labels and the existing graph for B, D and J. For 004 it counts assembling known cart dimensions as propagation. The sample was reviewed retrospectively and these are provisional design bands.

| Case | Original views | Core | Load | Total | Band |
| --- | ---: | ---: | ---: | ---: | --- |
| 001 Workbench | 2 | 16.25 | 0 | 16.25 | Easy |
| 005 Greenhouse bypass | 5 | 21.25 | 2.5 | 23.75 | Easy |
| 038 Potting stand | 2 | 27.5 | 0 | 27.5 | Easy |
| 002 Entryway mirror | 3 | 38.75 | 3.75 | 42.5 | Medium |
| 009 Scenery rack | 3 | 42.5 | 1.25 | 43.75 | Medium |
| 011 Stage lighting | 6 | 42.5 | 2.5 | 45 | Medium |
| 030 Arts center | 6 | 38.75 | 12.5 | 51.25 | Medium |
| 004 Service corridor | 12 | 43.75 | 15 | 58.75 | Medium, review boundary |
| 024 Service linkage | 7 | 63.75 | 3.75 | 67.5 | Hard |
| 003 Gallery sightline | 8 | 60 | 13.75 | 73.75 | Hard |

The 12-view corridor has high layout and query burden and falls 1.25 core points short of the candidate hard gate. Review it as a boundary example and track its fine measurement demand. The revised linkage and terrace packets retain their original component scores in this trial. The documented shortcuts now change their verdicts. Record shortcut discrimination separately and revise the scored graph whenever review establishes a shorter source-supported argument. The score is reproducible from the pilot profiles with `.venv/bin/python work_dirs/runs/benchmark-100/structural-difficulty-pilot/score.py`. The resulting `scores.json` preserves the component scores, packet digests, and rationales.

Holding the core and tier boundaries fixed, varying the load cap from 0 through 10, 15, and 20 points changes no tier among the 10 checkpoint cases. It changes some rankings within tiers. Layout moves 030 from the same core score as 002 to above 009 and 011 on total score. The small selected sample provides a sanity check and leaves the useful range of adjustment weights open.

## Retrospective trial

Annotate one graph for each of 14 selected items from the frozen 40-item checkpoint, plus the two later replacements for 024 and 030. The selection spans short items, long explicit chains, and intentional ambiguity cases. The graphs are manually read from the reviewed source solutions. The evaluator computes structural descriptors before joining archived model results. The selection and annotation were retrospective and prior results were known. The trial supports comparisons between the audited items and does not estimate a population accuracy or an inter-reviewer agreement rate.

| Current ID | Diagnostic | Binding counts B0/B1/B2 | Depth | Joins | Observed result |
| --- | --- | --- | ---: | ---: | --- |
| 038 | Recover an old placement from a uniquely shaped footprint triangle. | 0/1/0 | 3 | 0 | Sol correct in the 40-item checkpoint. |
| 005 | Register a five-image pipe path with visible tags. | 4/0/0 | 5 | 0 | Sol correct with four explicit bindings. |
| 014 | Transfer instrument identity and align its final orientation. | 4/1/0 | 6 | 0 | Sol correct despite a serial chain. |
| 003 | Register the return route and identify one of two similar discs. | 0/6/1 | 5 | 0 | Sol wrong. The final response alone does not localize the error. |
| 009 | Join two occlusion orders, then recover the signed direction. | 0/1/0 | 4 | 1 | Sol recovers the magnitude but picks the reverse strip. |
| 011 | Intersect mirror and shadow constraints before the cart test. | 1/1/0 | 3 | 1 | Sol solves the joint inference. Qwen omits the optical constraint and gets a different answer. |
| 024 | Intersect two link circles, select the signed pivot, and move the sweep into the tray frame. | 0/2/0 | 4 | 2 | Identical profile counts across revisions. The midpoint substitution moves from the correct BC to the incorrect ABC. Qwen includes Blue in the new packet. |
| 030 | Match a return plaque to an upper landing and map the total rise to the exterior terrace. | 3/0/1 | 5 | 0 | Identical profile counts across revisions. Selecting the lower terrace moves from the correct AD to the incorrect D. Both models select D on the new packet. |

Five of the six original packets with depth at least five were correct for Sol. Four of the eight shallower packets were correct. This group was selected for contrast. Its counts show that depth alone is an inadequate tiering rule for the trial. Cases 024 and 030 show a different failure of any count-only rule. The visible chain has the same shape across paired revisions while the answer consequences of the shortcut change.

The working profiles, exact packet digests, structural descriptors and archived outcomes are local under `work_dirs/runs/benchmark-100/structural-difficulty-pilot/`. Run `.venv/bin/python work_dirs/runs/benchmark-100/structural-difficulty-pilot/measure.py` from the repository root to reproduce the table. That script checks the earlier linkage and terrace shortcut outcomes from the saved exact geometry and reads the two newer verified shortcut outcomes.

## Adoption check

Use a graph profile as a provisional design tier. A short, distinctly keyed solution can anchor easy even with several views. A necessary signed correspondence or genuine join with a clear downstream readout can anchor medium. Hard items warrant a witnessed binding bottleneck, coupled ambiguity or a nonlocal comparison that remains necessary after searching for a simpler valid solution. Require a clear discriminating cue and an answer-changing alternative in the intended hard examples. Keep fine measurement as a recorded property.

Have two independent annotators describe the same cases before viewing the labels or scores. Compare agreement on the critical bindings, joins, and defended shorter solutions. Test the profiles on held-out scene families and record whether independent original-only readers succeed after the marked binding or intermediate state is provided in a private diagnostic. Preserve the public packet. Use model and human outcomes to challenge the rubric, and keep anchor-model group targets separate from the structural profile.

Each profiled case has a typed `profile.py` referenced by `case.py`. Store the ordered cue descriptions, critical bindings and joins, and reviewed alternatives. The shared scorer computes the components and raw score from those inputs. Keep the rubric version, cohort rank, and packet digest in the private report. Attach human or model calibration outcomes by the frozen digest. Reviewers can refine the profile as they check graph granularity and find shorter sufficient arguments.

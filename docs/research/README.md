# Research progress

## Current benchmark and paper

The paper centers on the frozen 200-item benchmark. As frontier vision models and tool-augmented systems improve on established evaluations, scores from those evaluations provide limited evidence about performance under more complex observation conditions. The benchmark extends coverage to spatial judgments that depend on recovering hidden state from indirect or distributed observations, such as reflections, shadows, and partially visible connections. [Motivation and related benchmarks](../benchmark/README.md#motivation)

The benchmark pairs fixed image inputs with machine-readable worlds, computable geometric queries, and per-option Lean verification. The source theorems check verdicts under declared observation constraints. Image and language review checks the correspondence between those constraints, the rendered evidence, and the question. Model and harness accuracy on the 200-item board is the main empirical result. Human accuracy is outside the current experiment plan. [Contributions](../benchmark/README.md#contributions) · [Formal verification](../architecture/formal-verification.md) · [Evaluation protocol](../benchmark/evaluation.md)

The v1.1 records contain per-question selections for the six-system evaluation, the same-model harness comparison, and the 30 answer-changing pairs. The curation and diagnostic notes trace earlier checkpoints and identify the results that went into the frozen release. [Published evaluation records](https://huggingface.co/datasets/zx55/RIVE-Bench/tree/v1.1/results) · [Board curation](benchmark-200-curation.md) · [Answer-changing study](answer-change.md)

## Authoring and evaluation history

The reference items, the 100-item authoring pilot, and its expansions apply the same source review and proof protocol across more reasoning structures. These checkpoints record the development path to the frozen board.

Paths under `work_dirs/` refer to artifacts used in the original research checkout. The released data and results are listed in the [project README](../../README.md#reproduction-and-scoring).

| Work | Status | Evidence or next check |
| --- | --- | --- |
| Workbench clearance and entryway mirror | Frozen references | The original reference packets have two and three images, respectively. The study records per-option Lean verdicts and source assumptions. [Reference study](reference-pilots.md) |
| Two Carts to the Freight Lift | Frozen hard reference | Twelve originals support the continuous route checks in the reference study. [Case study](service-corridor-proposal.md) |
| 100-item authoring pilot | Frozen and audited | Qwen3.8-27B 23/100 (23.0%) and GPT-5.6 Sol Medium 60/100 (60.0%). [Final cohort](pilot-100.md#frozen-100-item-cohort) · [Retained-option audit](option-audit-45.md) |
| 30-item difficulty expansion | Items 101–130 frozen and evaluated | Qwen3.8-27B 9/30 (30.0%) and GPT-5.6 Sol Medium 14/30 (46.7%). [Source review and calibration](pilot-130.md) |
| 40-item difficulty expansion | Items 131–170 frozen and evaluated | Qwen3.8-27B 11/40 (27.5%) and GPT-5.6 Sol Medium 19/40 (47.5%). [Source review and calibration](pilot-170.md) |
| Continuous-motion expansion | Items 171–180 evaluated, with revised 133 and 140 | New items scored 2/10 on Qwen3.8-27B and 6/10 on GPT-5.6 Sol Medium. Source review covers interior extrema, event order, visibility windows, and coupled motion. [Authoring and exact-version rollup](pilot-180.md) |
| Undercovered spatial reasoning expansion | Items 181–210 frozen and evaluated | The additions score 11/30 on Qwen3.8-27B and 19/30 on GPT-5.6 Sol Medium. They extend optics, projected appearance, timing and connectivity. [Review and exact-version rollup](pilot-210.md) |
| 210-item evidence and order refinement | Twelve upgrades frozen | Removes concrete geometric shortcuts and distributes supplementary views across display positions for 101–180. The latest revisions require both slot clearances and both entries in a directed route graph. [Refinement and current board](pilot-210-refinement.md) |
| Optical, mechanical and physical reasoning expansion | Items 211–240 frozen and evaluated | Qwen3.8-27B 8/30 (26.7%) and GPT-5.6 Sol Medium 23/30 (76.7%). [Source review and final results](pilot-240.md) |
| Four shortcut refinements and annotation pilot | Four packets rescored and sixteen independently annotated | Qwen3.8-27B 0/4 and Sol Medium 4/4 on the revised packets. Both independent annotation sets and the adjudication have a 240-item trial ordering. [Source review, retests and ranking trial](pilot-240-refinement.md) |
| Structural difficulty | 240 items ranked with v2 | The 240-item checkpoint has 72 easy, 96 medium and 72 hard items. Checkpoint ranking (`work_dirs/runs/benchmark-240-refinement/240-ranked.json`) · [Earlier calibration](pilot-210.md#structural-ranking) |
| Question type coverage | All 240 packets annotated | Final-query and reasoning tags identify sparsely represented areas. [Baseline review](question-type-coverage.md) · [Earlier coverage](pilot-210.md#coverage) |
| Existing-item refinement | Three revised packets | Strengthened cross-image binding for two items and replaced a rail-pair shortcut on one item. [Evidence, numbering, and retest](existing-item-refinement.md) |
| Observed failure audit | 40-item cohort audited | Separates unstable errors, unsupported successful shortcuts, correspondence failures, and geometric grounding. [Audit and case design implications](observed-failure-audit.md) |
| Failure-led authoring and difficulty | 52 matched medium and hard Sol misses audited | Two-axis difficulty witnesses, thirty candidate designs and six exact text-prototype checks. [Audit and proposal](failure-led-authoring.md) |
| Failure-led 30-item expansion | Items 241–270 frozen and evaluated | Qwen3.8-27B 9/30 (30.0%) and GPT-5.6 Sol Medium 15/30 (50.0%). The two trial axes are recorded separately from structural-v2. [Source review and results](pilot-270.md) |
| Two-axis old-item trial | 24 existing packets independently annotated | Both axes agree on 22/24 items. The equal-sum trial is descriptive and leaves the production ranking in place. [Adjudication, ranking and two hardening prototypes](old-item-difficulty-trial.md) |
| Active-board curation | 268 packets | Promotes two verified hardening revisions and moves two lower-complexity calibration items to the development archive. [Revisions and curated board](pilot-268-curation.md) |
| Fixed hard-tier follow-up | Complete two-model receipts on 81 hard slots | Three revisions move Sol from 51/81 to 50/81. Two subsequent revisions move it to 49/81. Qwen stays at 15/81. [Paired outcomes and coverage review](hard-tier-followup.md) |
| Targeted hardening | Thirty-four revised packets across six rounds, plus one wording revision | The exact-version audit puts Sol at 32/81 (39.5%) on inherited hard slots and 60/108 (55.6%) on medium. [Rounds and final audit](hard-tier-followup.md#final-wording-pass-and-target-audit) |
| 268-item source and proof audit | Review, repairs, and paired scoring complete | All 1,072 option meanings were reviewed and 9,872 Lean declarations independently replayed. The board contains 28 verified updates. [Quality audit](benchmark-300-quality.md) |
| 300-item expansion and calibration | Final board frozen and scored by both models | Sol Medium scores 72/90 easy, 65/120 medium, and 34/90 hard. Qwen3.8-27B scores 70/300 overall. [Authoring, scoring, and calibration](benchmark-300.md) |
| 300-item source-validity repairs | 25 exact replacement packets verified | Fixes missing geometric premises and physical boundary mismatches, and hardens four items with explicit shortcut checks. [Repairs and corrected board](benchmark-300-corrections.md) |
| Shared case builder | Implemented and checked | The two reference packets and Lean outputs were reproduced, and the corridor uses the shared layout, capture, and review pipeline with case-specific scene hooks. [Build pipeline](../architecture/build-pipeline.md#regression-checks) |
| Five-mechanism and cable-routing studies | Completed exploratory studies | The reports record earlier authoring experiments, controls, and source-proof limits. [Five-mechanism study](five-mechanism-study.md) · [Cable routing archive](archive/cable-routing.md) |

## Earlier expansion milestones

1. Validated three reference items from their frozen originals, including option-level Lean checks, and tested where the authoring workflow and proof components carry across mechanisms. [Reference studies](reference-pilots.md) · [Hard reference](service-corridor-proposal.md)
2. Built a 100-item pilot across easy, medium, and hard authoring targets, then expanded the case catalog and trialed the structural difficulty profile. [100-item cohort](pilot-100.md) · [Structural difficulty pilot](structural-difficulty-pilot.md)
3. Reached 300 authored items, audited and repaired their source evidence and option verdicts, then curated and renumbered the 200-item main board. [300-item corrections](benchmark-300-corrections.md) · [Final curation](benchmark-200-curation.md)

## Repository history

In the original research checkout, `a432122` records experimental cases `004`–`009` and `b3277468fea01b76279c059d66d2eb587b69011d` records the archived GCA Verify project. [Historical reproduction requirements](../usage/README.md#reproduce-earlier-experiments)

# Evaluation protocol

## Experimental unit

Use a scene group as the unit of sampling and splitting. Report scored questions, independent scene groups, and unique source images separately. Keep questions and diagnostic variants from the same scene or near-duplicate layout family in the same split. Reserve selected layouts and mechanism compositions for testing.

## Primary release inputs

Publish one finalized item per authored question. Select one scene version and validate a smallest sufficient subset of admissible originals in its reviewed camera pool. The frozen release packet can include reviewed supplementary originals from the same world. Record the subset, full order, and roles privately. Freeze the question, options, image bytes, order, and hashes before evaluation. Primary evaluation loads the packet verbatim. Prefix each image with its one-based position, such as `Image 1`, in the request text and preserve the image bytes. The public item carries a neutral ID. Retain other versions, view roles, counterfactual worlds, and target-view oracles in the authoring archive. [Question and view review](../architecture/authoring.md#writing-the-public-question)

Admit items with a checked scene label, a source sufficiency certificate, and an independent review of the final packet. Reviewers solve with all released originals and the final wording before seeing the label, proof inputs, or view annotations. Record the visible evidence they relied on, disagreements, and any shorter valid solution. Use these findings to correct ambiguous questions, remove shortcuts, and calibrate difficulty. [Formal verification](../architecture/formal-verification.md) · [Authoring stages](../architecture/authoring.md)

The primary score is model and harness accuracy on validated items. Keep labels, proofs, scene parameters, and private diagnostic views in separate artifacts. Compare models under the declared input and tool protocols. Source review is a quality check for cue visibility, question interpretation, and option mapping. A human accuracy comparison is optional and requires a separate protocol that specifies the available tools, time, and scoring. Verify the option mapping before freezing each item. Check question-only and single-view shortcuts during development.

The [offline harness protocol](harness-evaluation.md) uses the same frozen inputs and scoring contract and defines tool access, isolation, the per-case wall-clock limit, and route admission.

## Answer formats

New primary items have four options. Use the answer format for the assigned difficulty tier.

| Difficulty | Answer format |
| --- | --- |
| Easy | Single choice with exactly one correct option. |
| Medium | A mix of single-choice and multiple-select items. |
| Hard | Multiple-select items. |

State whether to choose one or select all that apply. A multiple-select item has one or more correct choices. Its response instruction should say this explicitly. Give each geometric option a distinct, checkable outcome. Vary correct option positions across items and the number of correct choices across multiple-select items. Record the format with the item and keep the checked label private.

“Insufficient evidence” and “None of the listed outcomes” are allowed options. Either can be the sole correct option. For insufficient evidence, validate that the same originals and public setup admit at least two physically feasible worlds with different geometric outcomes. For none of the listed outcomes, verify that the originals rule out every listed geometric outcome. A whole-item option of either kind is exclusive of the other choices in multiple-select.

Score single-choice by the selected letter and multiple-select by exact set match, independent of letter order. A missed correct choice or an extra incorrect choice counts as an incorrect item. Report accuracy by format with denominators.

The workbench and entryway references use four-option single-choice prompts. The Case 004 reference uses four geometric statements with multiple selection. Exported multiple-select packets declare the answer format.

The current direct evaluator appends a boxed-answer instruction to the model request after the frozen question and options. The final standalone answer uses `\boxed{C}` for one letter or `\boxed{A, D}` for a set. Score only the final box in assistant output text. Allow preceding explanation and ordinary math delimiters around the box. Reject duplicate letters, invalid choices, and multiple letters on a single-choice item. Record malformed answers, missing answers, incomplete responses, and request errors separately. Historical letter-only runs retain their own protocol and scoring.

## Optional diagnostics

| Comparison | What it tests |
| --- | --- |
| **Answer-changing control** | Change one answer-bearing geometric fact under matched wording and cameras. Score whether both answers are correct in the separate diagnostic. |
| **Evidence removal or replacement** | Use a reduced input consistent with two feasible worlds with different answers. Offer an explicit abstention response in all matched diagnostic conditions and report correct abstention. For multiple-select, make abstention a separate response from selecting a set of spatial outcomes. A same-count replacement can test whether the model relies on the number of images. |
| **Additional background clutter** | Compare clean and dressed versions with the same task-relevant alternatives and query. Both must preserve the source evidence and label. |
| **Supplementary view selection** | Compare the sufficient subset, the subset plus a contextual view, and the subset plus a plausible misleading view. Match extra counts and positions across the two augmented packets, and use the same wording when possible. Keep any intended misleading interpretation and the cue that rejects it with the private review. |
| **Supplied intermediate state** | Add source-grounded measurements, bounds, or a depiction verified from the same originals. Compare with original-only answers to diagnose hidden-state recovery and use. |
| **Target-view oracle** | Add a held-out observation that reveals the result or makes the query directly readable. An exact simulator-state oracle can be evaluated separately when useful. |

Match question wording, options, model settings, and relevant rendering settings within each diagnostic where the comparison permits it. Freeze predictions before reading scoring labels. Save request and response receipts, input hashes, and model settings locally.

## Offline tier rollup

Rank the frozen board and join the selected boxed evaluation archives in priority order. The join requires the same case ID, manifest digest, prompt digest, checked answer, model settings and protocol. An incomplete or malformed final response counts as a miss when its evaluation receipt is present. Cases with missing receipts appear separately from the accuracy denominators.

```bash
python -m spatial_benchmark.dataset.difficulty --board board.json ranked.json
python -m spatial_benchmark.evaluation.cohort board.json ranked.json accuracy.json \
  --run revised-evaluation --run original-evaluation
```

## Outcomes

Report primary accuracy by queried quantity and difficulty, with scene-group counts. Report coverage marginals for evidence mechanism, dependency structure, queried quantity, and layout complexity. For layout, include task-relevant room and zone counts, connection topology, and total rooms. Report required clue count, sufficient subset size, and full released view count separately. Show comparisons across axes when there are enough scene groups to interpret them. Keep diagnostic outcomes separate, including flip consistency, correct abstention, clutter and supplementary view sensitivity, and the effects of supplying the state or target view. Review errors in reading indirect cues, matching instances and frames, recovering hidden state, applying geometry, and choosing the final answer.

Use the frozen structural ranks and tier assignments for each newly scored release cohort. Report the tier sizes, cutoff ties, and distributions of the six components. Historical run receipts preserve the tiers in force at the time. A private reranking of existing packets leaves their answer formats and prompts intact. Use independent human and model answers to assess whether the rubric tracks empirical difficulty. For layout comparisons, match the mechanism, dependency structure, queried quantity, clue count, minimal image count, and appearance where practical. Report differences in these fields when a larger layout also changes the inference chain. Check that humans can solve the items from the originals and that model errors on advanced cases reflect harder inferences. [Difficulty and coverage](README.md#difficulty-and-coverage)

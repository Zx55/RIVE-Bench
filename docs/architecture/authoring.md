# Case authoring workflow

Use this workflow for each new scene group. The question, world, camera roles, source annotations, and proof stay traceable through the same case. [Build pipeline and hooks](build-pipeline.md) · [Authoring commands](../usage/README.md)

## Stages

| Stage | Deliverable | Review before advancing |
| --- | --- | --- |
| Design the question | Record the hidden state, final geometric decision, observer or reference frame, answer format, options, and plan for what each view must show. Put task-relevant alternatives in the scene specification. Design an answer-changing control when it helps test what the intended evidence establishes. | State the shortest intended inference. Check that the public setup defines the target and the query. Identify which views provide evidence and which would disclose the answer directly. Tag the query, dependency structure, evidence mechanism, and planned layout. Plan the candidate packet from the necessary clues. Render extra candidate views as needed for review. |
| Build the text prototype | Generate a private diagram or top-down layout from the world configuration. Show the key entities, relations, candidate views, and intervention. For multi-room scenes, draw the room and zone graph, its connections, and the intended clues at each view. | Trace the argument through the candidate world and any controls. Check frames, units, possible competing interpretations, and whether the planned images can carry the evidence. |
| Build the visual prototype | Render simplified RGB views and a private target-view oracle when useful. | Check cue visibility, shared landmarks, and how solvers would distinguish instances. Try alternative angles and use the oracle to check the intended result. |
| Render the final camera pool | Render the realistic scene and export a world receipt. Add unrelated clutter after the evidence path works, then review those final renders. | Verify world geometry and camera roles against the renders. Check that the clutter preserves and exposes the intended evidence. Keep any view that reveals the answer directly in the private oracle. |
| Select and annotate the candidate | Record an ordered sufficient subset and the proposed release packet. Describe each view's role privately and attach pixel marks, bounds, and assumptions to the evidence views. | Consider smaller subsets of the eligible camera pool, including alternatives introduced by supplementary views. Check that the full packet preserves the task state and answer. Record the required clue count, minimum sufficient count, full view count, and task-relevant layout separately. |
| Verify and review from originals | Generate one scene JSON, run Lean, and independently review the exact selected images with the question and options. | Require checked world truth and source sufficiency for release. Check camera visibility contracts when the question depends on what a shot exposes. A review must agree with the checked answer and identify visible support. Keep incomplete or contradictory cases in development and revise the earliest affected stage. Finalize the private structural profile from the shortest reviewed solution. |
| Export the item | Save the chosen version under a neutral item ID with the question, options, and byte-exact images in the validated order. Store the world, label, proof, other versions, and reviews with the private records. | Check that the release came from the verified packet and that it is the only primary entry for this authored question. Evaluation consumes this frozen item verbatim. [Evaluation protocol](../benchmark/evaluation.md#primary-release-inputs) |

Choose the version that best expresses the intended reasoning at the target difficulty. A revision can add a necessary inference or a plausible alternative. Require clearly visible evidence and a stable answer within the stated uncertainty before selecting it. An answer-changing control can provide a developmental comparison, and either scene state can become the finalized item after review.

Draft a private `profile.py` during design and reference its `DifficultyProfile` from `case.py`. Assign an intended difficulty from the evidence and geometric judgment required. Describe each visual clue in the sufficient subset in displayed order, the shortest supported dependency graph, the final query level, and the required layout interfaces. For a competing association, document the alternative, its downstream effect, and the cue that rejects it. When the release includes supplementary views, map the profile's sources to their one-based positions in the full packet with `source_positions`. Bind the final profile to the SHA-256 of the released `item.json` after export. Use the structural score for optional diagnosis and report the observed model outcomes on the frozen packets. The public packet and model request contain no profile fields. [Intended difficulty](../benchmark/README.md#intended-and-observed-difficulty) · [Structural profiling](../benchmark/README.md#difficulty-scores-and-tiers)

For a continuous-motion case, identify the mechanism or registered path that fixes intermediate states from the original views. Put visible starts, stops, speed or coupling constraints in the evidence when the verdict needs them. Check a complete interval using an envelope, a proved sufficient critical set, or exact event windows. Keep critical poses and verdict overlays private. Record a wrong shortcut with an answer-changing witness and review its margin under source uncertainty. Put the final motion operation in `FinalJudgment`, with separate hidden-state nodes for recovering the mechanism or frame.

## Writing the public question

State the requested judgment, the minimum description needed to identify its entities or reference frame, and any premises the images cannot establish. These may include a hypothetical action, observer height, an unobservable change between photographs, or the exact acceptance criterion. Leave visible scene details, view-by-view narration, and the steps of the solution to the images and private records.

Use a visible referent such as the center of the striped doormat. Add `Image 2` when it resolves real ambiguity, for example between similar mats or different states of the same object. Use the frozen display order for any such reference. Read the question against the exact packet and check that the wording leaves the solver to select and combine the applicable evidence. [Primary release inputs](../benchmark/evaluation.md#primary-release-inputs)

## Designing the options

Draft four options in the format for the intended difficulty tier and check the format again when the tier is finalized. Choose plausible outcomes such as placements, routes, directions, or orientations. Give each wrong option a geometric reason it might seem plausible and identify the visible constraint that rules it out. Bind each substantive option to a separate Lean verdict before export. A “None of the listed outcomes” verdict can follow from the checked exclusions. Common sources are a mistaken instance match, an inverted frame, or missed clearance. During review, check whether the option text lets solvers bypass the intended visual inference. Include “Insufficient evidence” when it is meaningful for the question. If it is the intended answer, design two feasible scene completions with different geometric outcomes and check both against the same final images.

For a multiple-select item, use a shared condition across distinct candidates, such as which marked positions permit a clear line of sight after locating an occluded target. Check both accepted and rejected options independently. The checked set can contain just one option, including a whole-item answer. Keep the shortest solution and its necessary clues as the basis for difficulty. The response format alone adds no points. [Answer formats](../benchmark/evaluation.md#answer-formats)

## Multi-room prototype review

Draw the full floor plan and mark the task-relevant subgraph. For each required doorway, room correspondence, or competing branch, name the visible feature that makes it usable or rules it out. Check that shared landmarks and overlap establish a unique alignment, especially around repeated doors or similar corridors. Trace a competing alignment through to the final query. Record which view or constraint rejects it.

A plan can start with six or seven rooms and five or six candidate views. Advance it when the private blueprint and the solver's evidence chain explain why the extra spaces matter. Use the visual prototype to verify that the planned landmarks can actually be seen together. Keep plans, region IDs, and clue counts in private authoring records. [Coverage fields and layout complexity](../benchmark/README.md#difficulty-and-coverage)

## Distractors in the scene and packet

Design task-relevant alternatives together with the question and keep them in every stage. They can be similar candidate instances, competing cable paths, or furniture that actually blocks the query ray. Their geometry can determine or change the answer.

Add unrelated background clutter in the final pass to increase visual complexity. Examples include a toolbox off to the side and ordinary objects on a shelf. A prop that changes an obstruction, creates a plausible target, or supplies an answer-bearing clue becomes part of the task geometry and needs design review. Matched appearance variants share the same task-relevant layout.

A supplementary original can show natural context, repeat a clue, or invite a wrong inference about a plausible object, scene stage, reference frame, or sightline. Capture it in the same world and an applicable or distinguishable stage. Record what it can establish, the tempting error, and the visible cue that rejects the wrong interpretation. Independently review the full packet for sufficiency, answer consistency, and shorter unintended solutions. Keep the sufficient subset and view roles private. [View diagnostics](../benchmark/evaluation.md#optional-diagnostics)

Vary the position of supplementary views across the cohort. Keep the proved originals in relative order and confirm that each numbered reference still names its intended photograph. When changing the display order, re-export the packet, bind the difficulty profile to the new manifest and map its source positions to the displayed images. Archived predictions refer to the manifest evaluated at the time.

## Numbered case packages

Put each active case directly under `spatial_benchmark/dataset/cases/`. Use three-digit numbers with lowercase underscore-separated names, such as `case_039_workbench_fit`, `case_018_entryway_mirror`, and `case_005_service_corridor`. The frozen 200-item release uses the same display number in the package and the public board. Verification dispatches on the stable `case_id` recorded in the scene. Retired packages live under `cases/archives/`. Earlier calibrated prototypes and their dedicated commands are recoverable from commit `5ee9524`.

```text
spatial_benchmark/dataset/cases/case_018_entryway_mirror/
  case.py                   # Question, options, and camera roles
  profile.py                # Private source graph and structural difficulty inputs
  layout.py                 # Shared geometry and stable entity IDs
  render.py                 # Scene assembly with reusable Blender components
  assets.py                 # Shared asset references and placements, when used
  evidence/                 # Observations, source provenance, and image review
  solution.md               # Reviewed derivation from the final originals
  prototype/
    text_prompt.md          # Design intent, BEV sketch, and planned clues
    visual.py               # Simplified profile or camera overrides, when needed
    review.md               # Stage decisions and links to local evidence
  lean/
    Spec.lean               # Query and option propositions
    Proof.lean              # Case-specific world, source, and option certificates
```

Use the case layout as the source for metric geometry in the BEV, Blender, and Lean instance. The text prototype can contain a Markdown sketch, room graph, and expected inference chain. Store visual prototype overrides as configuration so the prototype and finished render can share the renderer and cameras. [Package boundaries](README.md#package-boundaries)

Move retired development cases into `spatial_benchmark/dataset/cases/archives/archived_case_NNN_name/`. Preserve the stable case ID and existing proof sources so historical verification records stay readable. The default authoring registry and new evaluation boards use the active case packages. Keep unregistered experiments under `cases/prototypes/` until source review admits them to the active set. [Archive mapping](../../src/spatial_benchmark/dataset/cases/archives/README.md)

## Required records for a new item

| Where | What to retain |
| --- | --- |
| Versioned case package | The final item specification, shared layout references, asset placements, evidence definitions, and case Lean sources. Keep the text and visual prototype specifications and record the decisions at each review stage. Record the selected view IDs in release order, the private difficulty profile, and a source-only solution tied to the displayed image numbers. |
| Private authoring output under `work_dirs/` | Reviewed prototype and final camera-pool renders, renderer and asset receipts, and the frozen scene JSON. Retain original image hashes, source annotations or bounds with provenance, the sufficient subset and its minimality review, Lean instance and check receipt, private label, and the independent review of the full packet. Retain any controls used to establish the checks. |
| Public item | The neutral item identifier, question, four options, answer format, and the exact bytes, order, and hashes of the frozen release packet. |

Before freezing an item, check that the text and visual prototypes support the intended inference and that the final images still expose every necessary clue. Review the smallest sufficient subset within the eligible camera pool and record the role of each released view. Check that any necessary image references resolve to the displayed order. Apply the answer format for the difficulty tier and check each substantive option with Lean. Record the scene truth, source sufficiency or demonstrated insufficiency, and an independent solution from the exact released originals. [Answer formats](../benchmark/evaluation.md#answer-formats) · [Verification obligations](formal-verification.md#verification-obligations)

The shared capture pipeline writes RGB PNGs with renderer metadata removed before hashing the images. Projection data and camera names stay in the private capture receipt. A rebuilt pool needs fresh scene, proof, and release receipts that bind its new image hashes.

Use the text prototype to draft the solution. Revise its steps against the final originals and checked evidence. Each step should point to visible features or public premises and identify what they establish. Keep expanded reasoning text with the private solution records. The public item follows the [primary release contract](../benchmark/evaluation.md#primary-release-inputs).

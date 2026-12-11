# Repository architecture

The code turns an authored scene into a checked benchmark item. A case owns its question, layout, observations, and geometric proof. Shared builders render the candidate camera pool, bind the selected originals, and validate the release packet.

| Area | Responsibility |
| --- | --- |
| [Case authoring](authoring.md) | Stage reviews, numbered case packages, and required records |
| [Build pipeline and hooks](build-pipeline.md) | Current call paths, proposed case interfaces, and migration checks |
| [Formal verification](formal-verification.md) | World truth, source sufficiency, camera contracts, and option verdicts |
| [Build commands](../usage/README.md) | Environment, supported CLI arguments, and output paths |

## Package boundaries

The Python package lives in `src/spatial_benchmark/`. The repository root also contains `tests/`, the shared `lean/` library, and `third-party/` for local tool checkouts. Keep runtime outputs under `work_dirs/` and model weights under `assets/models/`.

| Package | Owns |
| --- | --- |
| `dataset/cases/` | One authored case per numbered package, including its geometry, question, cameras, prototypes, source evidence, and Lean modules |
| `dataset/layouts/`, `dataset/rooms/`, `blender/`, `assets/` | Reusable layouts, room construction, Blender primitives, and asset definitions and receipts |
| `dataset/build.py`, `dataset/authoring/` | CLI, case registration, configuration snapshots, prototype generation, rendering, and camera-pool review |
| `dataset/packets/` | Ordered source selection, image hashes, public question binding, and release validation |
| `verification/`, `lean/` | Source measurement and binding, case proof recipes, Lean instance generation, proof checking, and shared lemmas |
| `evaluation/` | Model requests from frozen public items, with scoring isolated from those requests |
| `ablation/` | Diagnostic cohorts, case interventions, and comparisons using the shared evaluation code |

Case geometry uses metric coordinates and can be loaded without Blender. A proof binds the frozen scene and selected original image hashes. Evaluated render geometry is recorded in a private receipt, and source constraints cite observations in the exact images presented to the solver. The public packet carries the question, options, and frozen originals in order. [Verification obligations](formal-verification.md#verification-obligations) · [Primary release inputs](../benchmark/evaluation.md#primary-release-inputs)

## Ablation studies

Keep each study in its own package under `spatial_benchmark/ablation/`. A study can import the primary case's geometry, cameras, renderer, and proof recipe. It can also reuse the evaluation backends, prompts, and boxed scoring. The primary case registry and evaluator are independent of the study packages.

`ablation/answer_change/` owns the answer-changing study. Place study-specific case overrides under its `cases/` directory and freeze the selected primary IDs and matched views in the study's own cohort manifest. A case's existing `base` and `twin` worlds can supply a pair after source review. Primary scores use the frozen release board. Paired scores use the study manifest and its separately frozen inputs and proof receipts. Store rendered packets, private labels, and run artifacts under `work_dirs/`. [Diagnostic protocol](../benchmark/evaluation.md#optional-diagnostics)

## Rendering backend

The current backend uses Blender and Cycles for explicit cameras, geometry, shadows, and specular reflection. Review natural camera positions, useful overlap, and shared landmarks in the rendered RGB images.

Infinigen Indoors is a candidate source of varied rooms and assets. VDrop's Blender and Infinigen data pipeline can inform a scene and camera driver. Seedream can supply material references or prop appearance for asset development. Apply those assets in the shared 3D scene and rerender all views. Any image-space edit requires a fresh check of world-to-image correspondence, evidence visibility, and cross-view consistency before scoring. [Infinigen](https://infinigen.org/) · [VDrop data creation](https://github.com/MyLittleChange/VDrop#5-data-creation) · [Seedream editing capabilities](https://docs.byteplus.com/en/docs/modelark/seedream-5-0-pro)

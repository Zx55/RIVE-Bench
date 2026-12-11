# Authoring and reproduction

Run commands from the repository root after following the [installation instructions](../../README.md#installation). Source code lives in `src/spatial_benchmark/`. Set `PYTHONPATH` for Blender commands that use an isolated `uv run` environment. The shared entry point is `python -m spatial_benchmark.dataset.build`. The reference case IDs are `fit` (`case_039_workbench_fit`) and `entryway_mirror` (`case_018_entryway_mirror`). Use the [authoring workflow](../architecture/authoring.md) to decide when a case is ready to advance.

```bash
source .venv/bin/activate
export PYTHONPATH="$PWD/src${PYTHONPATH:+:$PYTHONPATH}"
```

## Prototype, render, and review

The Blender command below uses the Blender 4.5.3 wheel on Python 3.11. The authoring environment needs Pillow for text prototypes and NumPy, SciPy, and Pillow for image review and source measurements. Set `WORK` to a new directory for the case.

```bash
WORK=work_dirs/build/fit-study
ASSETS=work_dirs/assets/poly-haven
python -m spatial_benchmark.assets.poly_haven "$ASSETS"
python -m spatial_benchmark.dataset.build text "$WORK/text" --case fit
uv run --no-project --python 3.11 --with bpy==4.5.3 python -m spatial_benchmark.dataset.build render "$WORK" prototype fit
uv run --no-project --python 3.11 --with bpy==4.5.3 python -m spatial_benchmark.dataset.build render "$WORK" dressed fit --assets "$ASSETS" --extra-clutter
python -m spatial_benchmark.dataset.build review "$WORK" dressed --case fit
```

The render stages are `prototype`, `realistic`, and `dressed`. Furnished stages can use the local asset library. `--extra-clutter` adds the optional background prop layer on the dressed stage for the reference cases and service corridor. Review the final appearance used for selection and proof.

Workbench renders live at `WORK/STAGE/fit`. Entryway render and review take the case directory itself, for example `render ROOT dressed entryway_mirror --assets ASSETS --extra-clutter` and `review ROOT dressed --case entryway_mirror`. Entryway `--samples` can override the preset for a render. Review writes an `inputs.json` with the camera pool, an RGB preview, and a private audit. Render captures configuration and evaluated world receipts under `private/`. New renders also record camera IDs, geometry, and RGB hashes in `private/captures.json`. With `--assets`, the command checks the supplied catalogue files against their hashes and saves their manifests in `private/assets.json`. Selection carries this receipt into the checked scene.

Entryway `review --observations OBSERVATIONS.json` also supports existing annotated render packets. Use the plain review command to list all original candidate views before selection.

## Service corridor prototype

Case 004 is **Two Carts to the Freight Lift**. Its CLI key is `service_corridor`.

```bash
WORK=work_dirs/build/service-corridor-study
ASSETS=work_dirs/assets/poly-haven
python -m spatial_benchmark.dataset.build text "$WORK/text" --case service_corridor
uv run --no-project --python 3.11 --with bpy==4.5.3 python -m spatial_benchmark.dataset.build render "$WORK" prototype service_corridor
python -m spatial_benchmark.dataset.build review "$WORK" prototype --case service_corridor
uv run --no-project --python 3.11 --with bpy==4.5.3 python -m spatial_benchmark.dataset.build render "$WORK" realistic service_corridor --assets "$ASSETS"
python -m spatial_benchmark.dataset.build review "$WORK" realistic --case service_corridor
uv run --no-project --python 3.11 --with bpy==4.5.3 python -m spatial_benchmark.dataset.build render "$WORK" dressed service_corridor --assets "$ASSETS" --extra-clutter
python -m spatial_benchmark.dataset.build review "$WORK" dressed --case service_corridor
```

Each camera pool lives under `WORK/STAGE/service_corridor/`. View IDs 1–12 are candidate originals and ID 13 is private. The case hook writes the RGB control and route findings to `private/corridor-review.json`. The furnished stages also save `private/room.blend`. The route item uses multiple selection. The badge swap remains private, and public export requires a full source certificate. [Research status](../research/service-corridor-proposal.md#frozen-reference)

If changing the original packet, bind the corridor's digitized grille crossings, endpoints, and reviewed clear floor polygons to the affected original PNG hashes and rerun verification. Review the matching doorways across the selected views. The [corridor source audit](../../src/spatial_benchmark/dataset/cases/case_005_service_corridor/prototype/review.md) records the uncertainty model and the current coverage gaps.

## Select the originals and bind the evidence

```bash
WORK=work_dirs/build/fit-study
printf '%s\n' '{"base":[1,2,5],"twin":[1,2,5]}' > "$WORK/views.json"
python -m spatial_benchmark.dataset.build select "$WORK/dressed/fit" "$WORK/views.json" "$WORK/originals"
```

The selection is a JSON map from variant to ordered original view IDs. The command checks the pool hashes and makes a private candidate with the selected image bytes and renderer receipts. If the private case config supplies a `question_template`, `select` converts its named camera IDs to one-based positions in the selected packet. A referenced view must be present at the same position in both variants. Keep the authoring annotations in `ORIGINALS/observations.json`. Bind them to the candidate `inputs.json` or to its selected RGB hashes. Use `sha256sum ORIGINALS/inputs.json` when the recipe requires a manifest hash. Revisit the selection and annotations if a smaller packet carries the same evidence.

| Query | Source annotation |
| --- | --- |
| Workbench clearance | Mark the grout and box edges in view 1, the front feet and opening in view 2, and the bin depth, front lip and stop face in the horizontal side view 5. The adjacent leg sets the side scale. `python -m spatial_benchmark.dataset.cases.case_039_workbench_fit.evidence ORIGINALS ANNOTATIONS.json` derives the intervals. View 3 remains a private diagnostic. |
| Entryway visibility | Record selected RGB hashes, registered floor and furniture anchors, the relevant mirror points, doorway measurements, and the clear or blocked regions supported by the images. Include the visible support and tolerance for each claim. |

## Verify a frozen scene with Lean

Use Lean 4.19.0 from the [pinned toolchain](../../lean/lean-toolchain). Supply the path to the executable and use a new run directory for each check.

```bash
LEAN=work_dirs/verification-tools/lean-4.19.0-linux/bin/lean
python -m spatial_benchmark.dataset.build verify "$WORK/originals/private/case-config.json" "$WORK/originals" "$WORK/checked" --lean "$LEAN"
```

The run contains `config.json`, the bound `scene.json`, and `proofs/`. The verifier snapshots the case's `Spec.lean` and `Proof.lean` when present, checks them independently, and records their hashes with the generated instance and shared library. The receipt reports checked GT and source sufficiency separately. `conditional` means the checked source theorem determines an answer within the explicitly recorded premises. A partial or unresolved source result stays in development. Use `build freeze CASE CONFIG.json` for a private preset snapshot when the source archive has no renderer configuration. To replay a bound scene directly, use `python -m spatial_benchmark.verification.check check SCENE.json ORIGINALS NEW_PROOFS --lean LEAN`.

## Freeze the public item

Review the exact selected images independently before reading the labels. Save a private review JSON with `scene_sha256`, `variant`, `source_only_answer`, `smallest_in_reviewed_camera_pool`, and a `without_view` map. Each key is a selected view ID and each value explains the missing evidence when that image is removed. Keep alternative observations and unresolved comparisons in the authoring record. Export the one selected version under a neutral item ID. The `base` and `twin` arguments select private scene states in this workflow.

To release supplementary photographs, review the exact full sequence and include `full_packet` in the same review JSON. Set `view_ids` to the full ordered list, `pool_inputs_sha256` and `pool_captures_sha256` to the digests of the pool's `inputs.json` and `private/captures.json`, and `supplementary_views` to a map from extra view ID to its observed content and possible misleading interpretation. Pass `--release-pool` with that rendered pool while keeping the verified sufficient subset as the source argument. The exporter checks that the extras are nonprivate captures of the checked variant, that the pool binds the same world, and that numbered references defined through a question template retain their meaning. Check any literal numbered references during the full-packet review. The public item exposes only the question, options, answer format, and ordered images.

```bash
python -m spatial_benchmark.dataset.build export "$WORK/checked" "$WORK/originals" "$WORK/base-review.json" base "$WORK/items/workbench-clearance"
```

Export checks that the review and proof refer to the same scene, that a full source theorem exists, and that the original hashes still match. The item contains `item.json` and the original images. Evaluation uses `spatial_benchmark.evaluation.prompt.frozen_messages` to read that packet in order. [Release and scoring policy](../benchmark/evaluation.md)

## Run the direct benchmark

The direct evaluator takes a local board and its associated public packets and scoring receipts. Create a board from the [Hugging Face v1.1 release](../../README.md#prepare-an-evaluation-from-hugging-face) or supply the [original study's board](#retained-benchmark-artifacts). Set `BOARD` to its `board.json`. Preparation copies the public packet bytes, verifies their hashes and records the request protocol. Run each model condition from the same copy, then lock and score the responses.

```bash
RUN=work_dirs/runs/direct-boxed
BOARD=work_dirs/runs/final-200/board.json

.venv/bin/python -m spatial_benchmark.evaluation.direct.runner prepare "$BOARD" "$RUN"
.venv/bin/python -m spatial_benchmark.evaluation.direct.runner run "$RUN" qwen --qwen-url http://127.0.0.1:8896/v1
.venv/bin/python -m spatial_benchmark.evaluation.direct.runner run "$RUN" sol
.venv/bin/python -m spatial_benchmark.evaluation.direct.runner score "$RUN"
```

For Qwen, repeat the `--qwen-url` flag to distribute requests over compatible Qwen3.8-27B vLLM workers with a 32,768-token context. The `--jobs` argument is the number of concurrent requests per Qwen worker or concurrent Responses requests for Sol. Use repeated `--case` arguments to limit a run to selected IDs. Relaunching one condition resumes cases without a completed request receipt.

The Sol condition calls the OpenAI Responses API once per item at GPT-5.6 Sol medium reasoning effort, with no tools. It accepts `OPENAI_API_KEY` for API billing or `OPENAI_ACCESS_TOKEN` issued to this client through authorized ChatGPT plan usage. With `python-dotenv` installed, use the optional `--env-file` argument to load a local dotenv file. Model settings, output mode, and response receipts are kept with the run. [OpenAI subscription authorization](https://developers.openai.com/siwc/token-sharing-open-source/models-and-inference)

For harness runs with local tools, use the [Cursor evaluator](cursor-evaluation.md) or the [Codex and OpenCode evaluator](codex-opencode-evaluation.md).

## Retained benchmark artifacts

The original study used a local board at `work_dirs/runs/final-200/board.json` and restored missing public packets from an internal backup. Supply a board with its item manifests, ordered PNGs, and scoring receipts before running `prepare`. The evaluator verifies the manifests and image hashes during preparation.

The [Hugging Face v1.1 adapter](../../README.md#prepare-an-evaluation-from-hugging-face) builds a board for the same `prepare` commands from the released images, item manifests, and proof receipts. Keep the board and its private scoring receipts available when scoring the run.

The direct vLLM and Responses backends live under `spatial_benchmark/evaluation/direct/`. The Cursor, Codex, and OpenCode adapters live under `spatial_benchmark/evaluation/harness/` and share the offline Python sandbox and boxed scorer. All backends share public item loading and the question prompt. Optional offline perception lives under `spatial_benchmark/evaluation/tools/`.

## Reproduce earlier experiments

Historical study reports refer to revisions of the original research checkout. Those experiment commands require access to that checkout and its local artifacts. The [five-mechanism study](../research/five-mechanism-study.md) and [cable routing archive](../research/archive/cable-routing.md) describe the earlier setups. Use the [frozen reproduction release](../../README.md#reproduction-and-scoring) for the 200 public questions.

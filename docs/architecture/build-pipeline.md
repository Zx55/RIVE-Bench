# Case build pipeline and hooks

The shared builder owns camera iteration, artifact binding, and release checks. Each case supplies its layout, question and options, camera intent, and any hooks needed for scene assembly or evidence. Workbench and entryway use the same pipeline with case-specific hooks. Case 004 uses its floor plan and cart and doorway scene hooks. [CLI](../../src/spatial_benchmark/dataset/build.py) · [Case registry](../../src/spatial_benchmark/dataset/authoring/registry.py)

## Stage calls

The CLI retains its staged commands. Solid arrows show calls or generated artifacts. Dashed arrows show authoring decisions made after review.

```mermaid
flowchart TD
    CLI["dataset.build.main()"] -->|text| TEXT["authoring.pipeline.build_text(case, output)"]
    CLI -->|render| RENDER["authoring.pipeline.render_stage(case, request)"]
    CLI -->|review| REVIEW["authoring.pipeline.review_pool(case, root, stage)"]
    CLI -->|freeze| CONFIG["authoring.pipeline.snapshot_config(case)"]
    CLI -->|select| SELECT["packets.originals.select_originals(pool, view_ids, output)"]
    CLI -->|verify| VERIFY["verification.check.verify_run(config, originals, lean, output)"]
    CLI -->|export| EXPORT["packets.release.freeze_item(scene, proof, review, originals, variant, output)"]

    TEXT --> BEV["hooks.draw_text(case, layout, output)"]
    TEXT -. "Review layout and intended clues" .-> RENDER
    RENDER --> CAPTURE["authoring.render.capture_pool(case, request, preset, output, layout)"]
    CAPTURE -->|RGB and render receipts| REVIEW
    REVIEW --> AUDIT["hooks.review_pool(case, review)"]
    REVIEW -. "Choose the smallest reviewed sufficient packet" .-> SELECT
    SELECT -. "Bind source annotations to the chosen originals" .-> VERIFY
    VERIFY -->|1| FREEZE["verification.check.freeze_scene()"]
    FREEZE --> PREPARE["verification.evidence.prepare()"]
    PREPARE --> SOURCE["Recipe.source()"]
    VERIFY -->|2| CHECK["verification.check.check()"]
    CHECK -->|Revalidate bound evidence| PREPARE
    CHECK -->|Generate instance| EMIT["verification.lean.emit()"]
    CHECK -->|Check instance| LEAN["verification.lean.runner.run_lean()"]
    VERIFY -. "Check proofs and independently review the exact originals" .-> EXPORT
```

The [case workflow](authoring.md) specifies the reviews between stages. The [usage guide](../usage/README.md) gives the corresponding commands and output paths.

## Case inputs and layout

`CaseDefinition` is a Python dataclass with the layout snapshot, question and options, staged capture settings, ordered candidate views, optional private views, and `CaseHooks`. Register one definition per case ID. The CLI can inspect definitions and freeze configurations without importing Blender. The render command loads Blender and resolves the case's scene builder. [Case interface](../../src/spatial_benchmark/dataset/authoring/spec.py)

Give scene entities and cameras stable IDs. Put task-relevant bounds and transforms in the layout so the BEV, Blender placement, and authored scene geometry derive from the same values. Reuse the existing room, door, tile, and asset helpers. Keep appearance and optional background props in stage configuration. When a prop can change a clue or a query outcome, include it in the task layout from the first prototype. [Shared layout helpers](../../src/spatial_benchmark/dataset/layouts/indoor.py) · [Distractor policy](authoring.md#distractors-in-the-scene-and-packet)

Accept variable-length camera pools. Each capture has a scene variant, stage, and view ID. A view's role controls whether it belongs in the eligible camera pool or a private review or oracle output. Selection binds any necessary numbered references to stable view IDs. The reference cases keep their legacy view snapshot keys and output paths. The capture receipt records stable IDs and paths for every newly rendered pool. The verified export can use the sufficient subset or the reviewed full sequence from the same pool. It checks that the proved images retain their relative order and that the full sequence preserves the proved question and options. [Release contract](../benchmark/evaluation.md#primary-release-inputs) · [Export commands](../usage/README.md#freeze-the-public-item)

## Render calls and hook contract

The render diagram shows execution order. The case can open a `CaptureSession` with scene-specific functions. A session can reuse its scene for every capture or recreate it each time.

```mermaid
flowchart TD
    R["pipeline.render_stage(case, request)"] --> P["pipeline.snapshot_config(case)"]
    P --> A["render.capture_pool(case, request, preset, output, layout)"]
    A --> B["hooks.build_scene(layout, request, preset) → CaptureSession"]
    B --> C["Next variant and view in case.captures(stage)"]
    C --> D["session.prepare_capture(capture) → scene"]
    D --> E["blender.geometry.perspective(eye, look_at, lens)"]
    E --> F["session.inspect_capture(scene, camera, capture)"]
    F -->|Pass| G["blender.geometry.render(scene, camera, path)"]
    G --> X["Optional session.after_capture(scene, camera, capture, output)"]
    X --> H["Record evaluated camera, image hash, and findings"]
    H -->|More captures| C
    H -->|Complete| I["Optional session.finish_pool(output, captures)"]
    I --> J["render_stage() writes case config, assets, capture receipt, then world receipt"]
```

| Function | Default | When to override |
| --- | --- | --- |
| `CaseHooks.draw_text(case, layout, output)` | Draw the floor plan, relevant objects, and cameras as a private BEV. | Add a reflected ray, route alternatives, or other authoring annotations using the same layout. |
| `CaseHooks.build_scene(layout, request, preset)` | Build a Blender scene from the floor plan's metric boxes, using shared materials, lighting, and camera helpers. | Compose specialized geometry such as a mirror or case-specific furniture. |
| `CaptureSession.prepare_capture(capture)` | The default scene builder reuses the static layout. | Establish variant or view-specific state. Case 001 rebuilds the room for each capture and moves the bin for its private trial-placement view. |
| `CaptureSession.inspect_capture(scene, camera, capture)` | Omit case-specific findings. The shared loop records evaluated camera parameters and the rendered image hash. | Enforce a geometric or visibility contract. Case 002 checks the umbrella is visible only through the mirror in the designated original. A violated contract stops the stage. |
| `CaptureSession.after_capture(scene, camera, capture, output)` · `finish_pool(output, captures)` | Save the authored layout and shared capture receipts. | Save a Blender snapshot or build a case-specific world receipt. Case 002 saves a cutaway preview and a combined visibility receipt. |
| `CaseHooks.review_pool(case, review)` | The shared review checks original paths and hashes and writes a candidate manifest and RGB preview. | Add a paired image or multi-view check. Case 001 measures pixel changes in its intervention pair. |

To change one capture hook while retaining the default scene assembly, a case's `build_scene` can call `authoring.render.build_scene()` and use `dataclasses.replace()` on the returned session. Keep state-specific checks scoped to the capture or explicitly aggregate them when the pool finishes.

The shared render supplies output paths and records configuration, asset provenance, evaluated cameras, and RGB hashes. It publishes the world receipt after the other metadata, so a render interrupted during metadata publication cannot pass review. Fresh review verifies paths and hashes against `private/captures.json` before writing `inputs.json`. Selection checks candidate membership and original image integrity. Export checks the proof and blind review against the selected scene and image bytes. [Packet selection](../../src/spatial_benchmark/dataset/packets/originals.py) · [Release checks](../../src/spatial_benchmark/dataset/packets/release.py)

Render-time checks use the Blender world to validate the camera design. The source theorem uses constraints supported by the actual selected RGB observations and public premises. Each case implements the shared recipe interface and keeps its Lean modules for the geometric query, source sufficiency, and option verdicts. The registry binds a case ID to that recipe. [Recipe interface](../../src/spatial_benchmark/verification/recipe.py) · [Formal verification](formal-verification.md)

## Regression checks

- Recheck the reference cases using their frozen original packets. Compare the scene JSON, Lean instance, verified verdicts, and public item against the previous implementation. Keep source view IDs, oracle roles, the previous CLI paths, and the ability to review archived pools.
- Exercise new renders and review through the same CLI. The service corridor is the reuse fixture for variable-length source pools. A change to its door width must reach the BEV, Blender geometry, and the authored layout JSON. A private camera must stay outside source selection. [Service corridor reference](../research/service-corridor-proposal.md#frozen-reference)

"""Build stages shared by the authoring CLI and case integrations."""

from dataclasses import asdict, replace
from pathlib import Path

from spatial_benchmark.assets.receipts import snapshot as asset_snapshot
from spatial_benchmark.dataset.artifacts import write_json
from spatial_benchmark.dataset.authoring.spec import (
    CaseDefinition,
    PoolAudit,
    PoolReview,
    Record,
    RenderRequest,
)
from spatial_benchmark.dataset.case import View


def snapshot_config(case: CaseDefinition) -> Record:
    def view_record(view: View) -> Record:
        if case.view_snapshot_keys is None:
            return asdict(view) | {"filename": view.stem}
        name_key, lens_key = case.view_snapshot_keys
        return {
            name_key: view.name,
            "eye": view.eye,
            "look_at": view.look_at,
            lens_key: view.lens_mm,
        }

    stages = {"text": case.text_stage}
    for stage, preset in case.presets.items():
        entry = {"views": [view_record(view) for view in case.views(stage)]}
        if len(case.private_views) == 1:
            entry["held_out_view"] = view_record(case.private_views[0])
        elif case.private_views:
            entry["private_views"] = [view_record(view) for view in case.private_views]
        stages[stage] = entry | asdict(preset)

    config = {"schema_version": 1, "case_id": case.id, "question": case.question}
    if case.question_template is not None:
        config["question_template"] = case.question_template
    return config | {
        "options": case.options,
        "geometry": case.layout(),
        "stages": stages,
        "proof": {"query": case.query, "status": "unverified"},
    }


def build_text(case: CaseDefinition, output: Path) -> None:
    from spatial_benchmark.dataset.authoring.text import draw_floor_plan

    draw = case.hooks.draw_text or draw_floor_plan
    draw(case, case.layout(), output)


def render_stage(case: CaseDefinition, request: RenderRequest) -> Path:
    if request.extra_clutter and request.stage != "dressed":
        raise ValueError("--extra-clutter requires the dressed stage.")
    if request.extra_clutter and not case.supports_extra_clutter:
        raise ValueError(f"{case.id} has no additional background prop layer.")
    if case.requires_assets and request.assets is None:
        raise ValueError(f"{case.id} requires --assets.")

    preset = case.presets[request.stage]
    if request.samples is not None:
        if not case.supports_samples:
            raise ValueError(
                "Indoor room presets define their own Cycles sample count."
            )
        if request.samples < 1:
            raise ValueError("--samples must be positive.")
        preset = replace(preset, samples=request.samples)

    from spatial_benchmark.dataset.authoring.render import capture_pool

    config = snapshot_config(case)
    stage = config["stages"][request.stage]
    if request.extra_clutter:
        stage["extra_background_clutter"] = True
    stage["samples"] = preset.samples

    assets = asset_snapshot(request.assets) if request.assets is not None else None
    output = case.pool_path(request.root, request.stage)
    captures, world = capture_pool(case, request, preset, output, config["geometry"])
    write_json(
        output / "private/case-config.json", config | {"rendered_stage": request.stage}
    )
    if assets is not None:
        write_json(output / "private/assets.json", assets)
    write_json(output / "private/captures.json", captures)
    # Both review and selection require the world receipt. Publish it last.
    write_json(output / "private/world.json", world)
    return output


def review_pool(
    case: CaseDefinition, root: Path, stage: str, observations: Path | None = None
) -> Record | None:
    from spatial_benchmark.dataset.authoring.review import read_pool, save_preview

    output = case.pool_path(root, stage)
    # A failed review must invalidate any manifest left by an earlier review.
    manifest = output / "inputs.json"
    manifest.unlink(missing_ok=True)
    originals = read_pool(case, output, stage)
    review = PoolReview(output, stage, originals, observations)
    audit = (
        case.hooks.review_pool(case, review) if case.hooks.review_pool else PoolAudit()
    )
    save_preview(case, review)

    if audit.admitted:
        reserved = {"question", case.option_key, *originals}
        if reserved.intersection(audit.fields):
            raise ValueError(
                "A review hook cannot replace the question or original image records."
            )
        if audit.selected_views is not None:
            originals = {
                variant: [
                    image
                    for image in images
                    if image["view"] in audit.selected_views[variant]
                ]
                for variant, images in originals.items()
            }
        write_json(
            manifest,
            {"question": case.question, case.option_key: case.options, **originals}
            | audit.fields,
        )
    return audit.verdict

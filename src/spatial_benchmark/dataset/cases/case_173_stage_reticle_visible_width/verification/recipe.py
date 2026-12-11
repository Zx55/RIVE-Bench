"""Bind checked scene instances to the independent option predicates."""

from dataclasses import replace
from pathlib import Path

from PIL import Image

from spatial_benchmark.dataset.authoring.room_survey import create_room_recipe
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_173_stage_reticle_visible_width.layout import (
    CASE_ID,
    CONTROLS,
)

from spatial_benchmark.dataset.cases.case_173_stage_reticle_visible_width.verification.intervals import (
    width_receipt,
    width_theorems,
)
from spatial_benchmark.dataset.packets.originals import original_images

_GRID_RECIPE = create_room_recipe(
    prefix=CASE_ID,
    query=CASE_ID,
    read_count=3,
    lean=Path(__file__).resolve().parents[1] / "lean",
    multiple=True,
    controls=CONTROLS,
)


def source(root: Path, geometry: Record, world: Record) -> Record:
    observed = _GRID_RECIPE.source(root, geometry, world)
    for variant, views in original_images(root).items():
        calibration = next(view for view in views if view["view"] == 2)
        evidence = observed[variant]
        with Image.open(root / calibration["path"]) as original:
            evidence["continuous_width"] = width_receipt(
                evidence, original.convert("RGB")
            )
    return observed


def proofs(geometry: Record, answers: dict[str, str], evidence: Record) -> list[str]:
    return _GRID_RECIPE.proofs(geometry, answers, evidence) + width_theorems(
        answers, evidence
    )


RECIPE = replace(_GRID_RECIPE, source=source, proofs=proofs)

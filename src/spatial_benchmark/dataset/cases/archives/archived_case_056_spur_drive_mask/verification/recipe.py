"""Extract witnessed grid cells from the original Blender exposures."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import create_recipe
from spatial_benchmark.dataset.cases.archives.archived_case_056_spur_drive_mask.layout import (
    CASE_ID,
    CONTROLS,
    QUERY,
    read_angles,
)

RECIPE = create_recipe(
    prefix=CASE_ID,
    query=QUERY,
    read_count=4,
    multiple=True,
    lean=Path(__file__).resolve().parents[1] / "lean",
    controls=CONTROLS,
    categorical=read_angles,
)

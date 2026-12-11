"""Bind sliding inspection slit to the checked RGB marker data."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import create_recipe
from spatial_benchmark.dataset.cases.archives.archived_case_072_sliding_inspection_slit.layout import (
    CASE_ID,
    CONTROLS,
    QUERY,
)

RECIPE = create_recipe(
    prefix=CASE_ID,
    query=QUERY,
    read_count=3,
    multiple=True,
    lean=Path(__file__).resolve().parents[1] / "lean",
    controls=CONTROLS,
)

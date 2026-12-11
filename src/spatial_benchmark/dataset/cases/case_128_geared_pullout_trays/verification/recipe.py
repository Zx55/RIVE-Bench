"""Bind geared pull-out trays to the checked RGB marker data."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import create_recipe
from spatial_benchmark.dataset.cases.case_128_geared_pullout_trays.layout import (
    CASE_ID,
    CONTROLS,
    QUERY,
)

RECIPE = create_recipe(
    prefix=CASE_ID,
    query=QUERY,
    read_count=4,
    multiple=True,
    lean=Path(__file__).resolve().parents[1] / "lean",
    controls=CONTROLS,
)

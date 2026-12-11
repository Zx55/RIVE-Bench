"""Bind block volumes and the complete guide path to the separate geometry verdicts."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    create_recipe,
)

from spatial_benchmark.dataset.cases.case_102_ballast_support.layout import (
    CONTROLS,
    QUERY,
)

RECIPE = create_recipe(
    prefix="ballast_support",
    query=QUERY,
    read_count=5,
    lean=Path(__file__).resolve().parents[1] / "lean",
    multiple=True,
    controls=CONTROLS,
)

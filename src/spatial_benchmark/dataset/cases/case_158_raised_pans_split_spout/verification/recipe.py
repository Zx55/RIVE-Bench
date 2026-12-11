"""Read this case's calibrated source marks and bind the checked scene."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import create_recipe
from spatial_benchmark.dataset.cases.case_158_raised_pans_split_spout.layout import (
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

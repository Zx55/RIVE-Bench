"""Read the finite quarter-turn and bracket clearance from originals."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    create_recipe,
)

from spatial_benchmark.dataset.cases.archives.archived_case_048_rolling_hatch.layout import (
    CONTROLS,
    QUERY,
)

RECIPE = create_recipe(
    prefix="rolling_hatch",
    query=QUERY,
    read_count=4,
    multiple=True,
    lean=Path(__file__).resolve().parents[1] / "lean",
    controls=CONTROLS,
)

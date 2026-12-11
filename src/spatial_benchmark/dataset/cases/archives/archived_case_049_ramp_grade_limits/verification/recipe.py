"""Read the lane color association and verify the open grade interval."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    create_recipe,
)

from spatial_benchmark.dataset.cases.archives.archived_case_049_ramp_grade_limits.layout import (
    CONTROLS,
    QUERY,
)


def association(_plates: list[Record], visual: Record) -> dict[str, int]:
    colors = [visual["2"]["marker_colors"][f"key{i}"] for i in range(4)]
    return {
        f"match{i}": colors.index(visual["1"]["marker_colors"][f"slot{i}"])
        for i in range(4)
    }


RECIPE = create_recipe(
    prefix="ramp_grade_limits",
    query=QUERY,
    read_count=3,
    multiple=False,
    lean=Path(__file__).resolve().parents[1] / "lean",
    controls=CONTROLS,
    categorical=association,
)

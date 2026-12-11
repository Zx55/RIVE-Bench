"""Read the pair of visible occupancy witnesses and check admissible matrices."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    BRASS,
    INK,
    create_recipe,
)

from spatial_benchmark.dataset.cases.case_098_cistern_support.layout import QUERY


def openings(_plates: list[Record], visual: Record) -> dict[str, int]:
    read = {}
    for view, key in (("3", "east_viewport"), ("4", "west_viewport")):
        color = tuple(visual[view]["marker_colors"]["inside"])
        if color not in (BRASS, INK):
            raise ValueError(
                "The viewport is neither a brass block top nor the deep recess."
            )
        read[key] = int(color == BRASS)
    return read


RECIPE = create_recipe(
    prefix="cistern_support",
    query=QUERY,
    read_count=5,
    multiple=True,
    lean=Path(__file__).resolve().parents[1] / "lean",
    controls={},
    categorical=openings,
)

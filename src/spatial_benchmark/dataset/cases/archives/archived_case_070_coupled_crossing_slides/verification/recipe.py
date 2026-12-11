"""Read the installed follower clamp's driven sense from the belt closeup."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.room_survey import create_room_recipe
from spatial_benchmark.dataset.authoring.spec import Record

from ..layout import CASE_ID, CONTROLS, QUERY


def coupled_sense(_plates: list[Record], visual: Record) -> dict[str, int]:
    marks = visual["1"]["markers"]
    x = marks["attachment"][0][0]
    left = marks["run_l"][0][0]
    right = marks["run_r"][0][0]
    if right - left < 120 or min(abs(x - left), abs(x - right)) > 7:
        raise ValueError(
            "The follower attachment does not resolve to one of the two live belt runs."
        )
    return {"sign": 1 if abs(x - left) < abs(x - right) else -1}


RECIPE = create_room_recipe(
    prefix=CASE_ID,
    query=QUERY,
    read_count=4,
    lean=Path(__file__).resolve().parents[1] / "lean",
    multiple=True,
    controls=CONTROLS,
    categorical=coupled_sense,
)

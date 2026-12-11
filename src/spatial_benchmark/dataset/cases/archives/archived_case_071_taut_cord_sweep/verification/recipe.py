"""Check the registered return corner and the independent stored cord reel."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.room_survey import create_room_recipe
from spatial_benchmark.dataset.authoring.spec import Record

from ..layout import CASE_ID, CONTROLS, QUERY


def return_path(_plates: list[Record], visual: Record) -> dict[str, int]:
    markers = visual["1"]["markers"]
    x, y = markers["return_corner"][0]
    horizontal = markers["return_x"][0]
    vertical = markers["return_y"][0]
    reel = markers["reel"][0]
    follower = markers["jade"][0]

    if not (
        reel[0] > horizontal[0] > x + 60
        and follower[1] < vertical[1] < y - 60
        and all(abs(p[1] - y) < 8 for p in (horizontal, reel))
        and all(abs(p[0] - x) < 8 for p in (vertical, follower))
    ):
        raise ValueError(
            "The fixed return does not run around the indexed guide corner."
        )
    return {"return": 1}


RECIPE = create_room_recipe(
    prefix=CASE_ID,
    query=QUERY,
    read_count=3,
    lean=Path(__file__).resolve().parents[1] / "lean",
    multiple=True,
    controls=CONTROLS,
    categorical=return_path,
)

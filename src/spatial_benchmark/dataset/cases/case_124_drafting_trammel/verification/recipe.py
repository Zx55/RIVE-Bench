"""Check the two visible rail keys and independently read the frozen originals."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.room_survey import create_room_recipe
from spatial_benchmark.dataset.authoring.spec import Record

from ..layout import CASE_ID, CONTROLS, QUERY


def rail_key(_plates: list[Record], visual: Record) -> dict[str, int]:
    marks = visual["1"]["markers"]
    x, y = marks["corner"][0]
    sx, sy = marks["square"][0]
    rx, ry = marks["round"][0]
    across = abs(sx - x) > 65 and abs(sy - y) < 8 and abs(rx - x) < 8
    up = abs(sx - x) < 8 and abs(sy - y) > 65 and abs(ry - y) < 8
    if across == up:
        raise ValueError(
            "The two physical keys do not resolve to distinct registered rails."
        )
    return {"key": int(up)}


RECIPE = create_room_recipe(
    prefix=CASE_ID,
    query=QUERY,
    read_count=3,
    lean=Path(__file__).resolve().parents[1] / "lean",
    multiple=True,
    controls=CONTROLS,
    categorical=rail_key,
)

"""Recover metric surveys and the drive's signed quarter-turn from RGB."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.room_survey import create_room_recipe
from spatial_benchmark.dataset.authoring.spec import Record

from ..layout import CASE_ID, CONTROLS, LETTERS, QUERY


def direction(dx: float, dy: float) -> int:
    """Classify a screen-space arrow by its separated cardinal sector."""
    if max(abs(dx), abs(dy)) < 26 or min(abs(dx), abs(dy)) > 0.16 * max(
        abs(dx), abs(dy)
    ):
        raise ValueError("The drive witness does not resolve a cardinal direction.")
    if abs(dx) > abs(dy):
        return 0 if dx > 0 else 2
    return 1 if dy < 0 else 3


def read_drive(_plates: list[Record], visual: Record) -> dict[str, int]:
    stations = visual["2"]["markers"]
    headings = {}
    for key in LETTERS:
        x, y = stations[key][0]
        head_x, head_y = stations[f"head{key}"][0]
        headings[f"h{key}"] = direction(head_x - x, head_y - y)

    marks = visual["3"]["markers"]
    x, y = marks["axis"][0]
    sx, sy = marks["start"][0]
    ex, ey = marks["stop"][0]
    if direction(sx - x, sy - y) != 0:
        raise ValueError("The working selector start does not match its loaded key.")
    end = direction(ex - x, ey - y)
    if end not in {1, 3}:
        raise ValueError("The working selector is not a signed quarter-turn.")
    return {"turn": 1 if end == 1 else -1, **headings}


RECIPE = create_room_recipe(
    prefix=CASE_ID,
    query=QUERY,
    read_count=3,
    lean=Path(__file__).resolve().parents[1] / "lean",
    multiple=True,
    controls=CONTROLS,
    categorical=read_drive,
)

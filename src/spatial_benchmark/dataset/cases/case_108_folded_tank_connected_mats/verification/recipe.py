"""Read registered pipe/bed surveys and bind the exact option certificates."""

from dataclasses import replace
from pathlib import Path

from spatial_benchmark.dataset.authoring.room_survey import create_room_recipe
from spatial_benchmark.dataset.authoring.spec import Record

from ..layout import CASE_ID, CONTROLS

_EXHIBIT = create_room_recipe(
    prefix=CASE_ID,
    query=CASE_ID,
    read_count=5,
    lean=Path(__file__).resolve().parents[1] / "lean",
    multiple=True,
    controls=CONTROLS,
)


# The original exhibit source recipe reads every rendered measuring witness.
# This adapter supplies a temporary schema for the heights that are subtracted.
def source(root: Path, geometry: Record, rendered: Record) -> Record:
    from copy import deepcopy

    expanded = deepcopy(geometry)
    for record in expanded["worlds"].values():
        w = record["witness"]
        w.update(
            bedEdge=w["bed"] + w["riseX"],
            yLow=w["bed"],
            yHigh=w["bed"] + w["riseY"],
            exitRead=-1 if w["activeExit"] > 0 else -2,
        )
        for key in ("riseX", "riseY", "activeExit"):
            del w[key]
    read = _EXHIBIT.source(root, expanded, rendered)
    for row in read.values():
        m = row["measurement"]
        for k, end, start in (("riseX", "bedEdge", "bed"), ("riseY", "yHigh", "yLow")):
            a, b = m[end], m[start]
            low, high = a["grid_interval"]
            lo, hi = b["grid_interval"]
            m[k] = {
                "value": a["value"] - b["value"],
                "image": a["image"],
                "grid_interval": [low - hi, high - lo],
            }
        pipe = m["exitRead"]
        outlet = 6 + 4 * pipe["value"]
        low, high = (6 + 4 * x for x in pipe["grid_interval"])
        if low <= 0 <= high:
            raise ValueError("The traced feed tube does not resolve a unique overflow.")
        m["activeExit"] = {
            "value": 1 if outlet > 0 else -1,
            "image": pipe["image"],
            "grid_interval": [low, high],
        }
    return read


RECIPE = replace(_EXHIBIT, source=source)

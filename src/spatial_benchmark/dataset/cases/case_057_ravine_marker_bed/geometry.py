"""Read the two possible inclined beds and test signed marker heights."""

from copy import deepcopy
from fractions import Fraction as Q
from itertools import product
from json import dumps, loads
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
Record = dict[str, Any]
ROLE_IDS = ("01", "02", "03", "04", "05")
LETTERS = "ABCD"


def configuration() -> Record:
    return loads((ROOT / "layout.json").read_text())


def alternative(w: Record, role: str) -> Record:
    adjusted = deepcopy(w)
    move = adjusted["controls"][role]
    if "axis" in move:
        adjusted["bed"][move["axis"]] = move["amount"]
    elif "selection" in move:
        adjusted["selected_bed"] = move["selection"]
    else:
        adjusted["probe_points"][move["choice"]][move["index"]][2] = move["height"]
    return adjusted


def as_q(values: list[float]) -> list[Q]:
    return [Q(str(x)) for x in values]


def signed_height(point: list[float], bed: Record, choice: str, z_scale: float) -> Q:
    x, y, z = as_q(point)
    p, q, r = as_q([bed["slope_x"], bed["slope_y"], bed[choice]])
    return Q(str(z_scale)) * (z - p * x - q * y - r)


def guard(point: list[float], bed: Record, choice: str, scale: float) -> list[float]:
    coords = [p for p in point[:2]] + [point[2]]
    ranges = [(el - 0.075, el + 0.075) for el in coords]
    props = (bed["slope_x"], bed["slope_y"], bed[choice])
    widths = (0.012, 0.012, 0.075)
    choices = [(p - r, p + r) for p, r in zip(props, widths, strict=True)]
    distances = []
    for x, y, z, p, q, r in product(*ranges, *choices):
        distances.append(
            float(
                signed_height(
                    [x, y, z], {"slope_x": p, "slope_y": q, choice: r}, choice, scale
                )
            )
        )
    return [min(distances), max(distances)]


def evaluate(w: Record) -> Record:
    scale = w["axis_scale_z"]
    b, choice = w["bed"], w["selected_bed"]
    views = {}
    answer = ""
    for opt in LETTERS:
        measures = [signed_height(p, b, choice, scale) for p in w["probe_points"][opt]]
        guards = [guard(p, b, choice, scale) for p in w["probe_points"][opt]]
        assert all(lower * upper > 0 for lower, upper in guards), (choice, opt, guards)
        passes = measures[0] * measures[1] < 0
        if passes:
            answer += opt
        views[opt] = {
            "signed_offset_m": [float(m) for m in measures],
            "guards_m": guards,
            "crosses": passes,
        }
    return {"answer": answer, "choice": choice, "probes": views}


def receipt(w: Record) -> Record:
    base = evaluate(w)
    rivals = {r: evaluate(alternative(w, r)) for r in ROLE_IDS}
    assert base["answer"] == "BC"
    assert [v["answer"] for v in rivals.values()] == ["A", "AC", "CD", "ABC", "B"]
    return {"nominal": base, "omission_variants": rivals}


if __name__ == "__main__":
    (ROOT / "metric-audit.json").write_text(
        dumps(receipt(configuration()), indent=2) + "\n"
    )

"""Analyze the maximum swept length through each open L with a clipped nose."""

from copy import deepcopy
import json
from math import atan, cos, degrees, pi, sin, sqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = json.loads((ROOT / "layout.json").read_text())
DIMS_PAD = 0.019
CLIP_PAD = 0.034
AXIS_PAD = 0.023
WIDTH_CLEARANCE = 0.04


def resolve(state: str) -> tuple[dict[str, float], dict[str, dict[str, object]]]:
    rail = DATA["rail"].copy()
    guides = deepcopy(DATA["guides"])
    for key, value in DATA["controls"].get(state, {}).items():
        if key in rail:
            rail[key] = value
        else:
            guides[key].update(value)
    return rail, guides


def value(a: float, b: float, clip: float, theta: float) -> float:
    x, y = cos(theta), sin(theta)
    return a / x + b / y + clip / max(x, y)


def capacity(a: float, b: float, clip: float) -> tuple[float, float]:
    diagonal = pi / 4
    left = min(diagonal, atan((b / (a + clip)) ** (1 / 3)))
    right = max(diagonal, atan(((b + clip) / a) ** (1 / 3)))
    return min((value(a, b, clip, angle), angle) for angle in (left, right))


def audit(state: str) -> dict[str, object]:
    rail, guides = resolve(state)
    length = rail["right"] - rail["left"]
    answer = ""
    probes = {}
    for key, guide in guides.items():
        a, b = guide["widths"]
        clip = guide["clip"]
        limit, theta = capacity(a, b, clip)
        low = capacity(
            a - DIMS_PAD - WIDTH_CLEARANCE,
            b - DIMS_PAD - WIDTH_CLEARANCE,
            max(0, clip - CLIP_PAD),
        )[0]
        # Upper bound at an explicit unavoidable ordinary rod angle.
        high = value(
            a + DIMS_PAD, b + DIMS_PAD, clip + (CLIP_PAD if clip else 0), theta
        )
        passes = low > length + AXIS_PAD
        other_sense = sqrt(2) * max(
            a + DIMS_PAD + clip + (CLIP_PAD if clip else 0), b + DIMS_PAD
        )
        fails = max(high, other_sense) < length - AXIS_PAD
        if passes == fails:
            raise ValueError(
                f"Thin-rail and finite-clearance bands fail to separate {state}/{key}: {low}, {high}."
            )
        if passes:
            answer += key
        gap = (
            low - length - AXIS_PAD
            if passes
            else length - AXIS_PAD - max(high, other_sense)
        )
        probes[key] = {
            "widths_m": [a, b],
            "nose_clip_m": clip,
            "nominal_capacity_m": limit,
            "bottleneck_angle_deg": degrees(theta),
            "capacity_lower_m": low,
            "capacity_upper_m_at_probe": high,
            "other_rotation_sense_max_at_positive_45_m": other_sense,
            "measured_verdict": passes,
            "strict_margin_m": gap,
            "capacity_at_45_deg_m": value(a, b, clip, pi / 4),
        }
    if not answer:
        raise ValueError("At least one turn must remain possible.")
    if (
        DATA["guide_length"]
        < length + AXIS_PAD + max(row["clip"] for row in guides.values()) + 0.15
    ):
        raise ValueError(
            "The guide arms do not provide demonstrably finite staging space."
        )
    return {"length_m": length, "answer": answer, "candidates": probes}


if __name__ == "__main__":
    rows = {key: audit(key) for key in ("base", *DATA["controls"])}
    (ROOT / "metrics.json").write_text(json.dumps(rows, indent=2) + "\n")
    for key, row in rows.items():
        print(
            key,
            row["answer"],
            [
                (k, round(v["nominal_capacity_m"], 2), round(v["strict_margin_m"], 3))
                for k, v in row["candidates"].items()
            ],
        )

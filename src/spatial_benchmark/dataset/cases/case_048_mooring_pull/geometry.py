"""Force-direction checks for the prototype two-cleat replacements."""

from copy import deepcopy
from itertools import product
from json import dumps, loads
from math import asin, atan2, cos, degrees, radians, sin, sqrt
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
Record = dict[str, Any]
XY = tuple[float, float]


def layout() -> Record:
    return loads((ROOT / "layout.json").read_text())


def at(angle: float, radius: float = 1.0) -> XY:
    theta = radians(angle)
    return radius * cos(theta), radius * sin(theta)


def rival(world: Record, omitted: str) -> Record:
    other = deepcopy(world)
    edit = world["omissions"][omitted]
    if "guide" in edit:
        other["guides"][edit["guide"]]["angle"] = edit["angle"]
    elif "swap_weights" in edit:
        other["blocks"] = {
            "red": world["blocks"]["teal"],
            "teal": world["blocks"]["red"],
        }
    else:
        other["cleat_pairs"][edit["pair"]][edit["endpoint"]][0] = edit["angle"]
    return other


def sum_pull(world: Record, mode: str = "physical") -> XY:
    xy = []
    for name, guide in world["guides"].items():
        length = guide["radius"]
        weight = world["blocks"][name]
        multiplier = {
            "physical": weight,
            "equal": 1,
            "length": length,
            "weight_times_length": weight * length,
        }[mode]
        xy.append(at(guide["angle"], multiplier))
    return xy[0][0] + xy[1][0], xy[0][1] + xy[1][1]


def cone_results(world: Record, pull: XY) -> Record:
    angle = degrees(atan2(pull[1], pull[0])) % 360
    clearances = {}
    for name, (start, stop) in world["cleat_pairs"].items():
        assert 0 < stop[0] - start[0] < 180
        clearance = min(angle - start[0], stop[0] - angle)
        clearances[name] = clearance
    return {
        "target_positive_resultant": pull,
        "target_angle_degrees": angle,
        "answer": [name for name, value in clearances.items() if value > 0],
        "signed_sector_margins_degrees": clearances,
    }


def determinant_interval(a: list[XY], b: list[XY]) -> XY:
    values = [x * v - y * u for x, y, u, v in product(a[0], a[1], b[0], b[1])]
    return min(values), max(values)


def independent_sign_bands(
    world: Record, velocity_error: float, angle_error: float
) -> Record:
    ex = 2 * sin(radians(angle_error / 2))
    resultant = [(v - velocity_error, v + velocity_error) for v in sum_pull(world)]
    signs = {}
    for letter, (low, high) in world["cleat_pairs"].items():
        lower = [(v - ex, v + ex) for v in at(low[0])]
        upper = [(v - ex, v + ex) for v in at(high[0])]
        signs[letter] = [
            determinant_interval(lower, resultant),
            determinant_interval(resultant, upper),
        ]
    assert [ch for ch, bands in signs.items() if all(s[0] > 0 for s in bands)] == ["C"]
    assert all(any(s[1] < 0 for s in signs[ch]) for ch in "ABD")
    return signs


def receipt(world: Record) -> Record:
    base = cone_results(world, sum_pull(world))
    source_angle = 2.5
    alternative_angle = 1.5
    vector_error = 2 * sum(world["blocks"].values()) * sin(radians(source_angle / 2))
    magnitude = sqrt(sum(number * number for number in sum_pull(world)))
    direction_radius = degrees(asin(vector_error / magnitude))
    total_error = direction_radius + alternative_angle
    assert all(
        abs(value) > total_error
        for value in base["signed_sector_margins_degrees"].values()
    )
    controls = {}
    for omitted in world["omissions"]:
        other = rival(world, omitted)
        controls[omitted] = cone_results(other, sum_pull(other))
        assert controls[omitted]["answer"] != base["answer"]
        assert controls[omitted]["answer"]

    misleading = {
        mode: cone_results(world, sum_pull(world, mode))
        for mode in ("equal", "length", "weight_times_length")
    }
    misleading["straight_back_guard"] = cone_results(world, (0, 1))
    misleading["heavier_ray_only"] = cone_results(
        world, at(world["guides"]["teal"]["angle"])
    )
    tower_unit_rays = []
    for rope, (x, y) in world["winch_locations"].items():
        length = sqrt(x * x + y * y)
        k = world["blocks"][rope] / length
        tower_unit_rays.append((k * x, k * y))
    a, b = tower_unit_rays
    misleading["towers_instead_of_deflectors"] = cone_results(
        world, (a[0] + b[0], a[1] + b[1])
    )
    assert all(values["answer"] != base["answer"] for values in misleading.values())
    return {
        "nominal": base,
        "source_rope_angle_error_degrees": source_angle,
        "candidate_eye_angle_error_degrees": alternative_angle,
        "resultant_angle_error_degrees": direction_radius,
        "stress_bands_4deg_rope_1p5deg_eyes": independent_sign_bands(
            world, 6 * sin(radians(2)), alternative_angle
        ),
        "signed_determinant_bands": independent_sign_bands(
            world, vector_error, alternative_angle
        ),
        "worst_post_uncertainty_delta_degrees": {
            name: abs(value) - total_error
            for name, value in base["signed_sector_margins_degrees"].items()
        },
        "omissions": controls,
        "shortcuts": misleading,
    }


if __name__ == "__main__":
    (ROOT / "geometry-receipt.json").write_text(
        dumps(receipt(layout()), indent=2) + "\n"
    )

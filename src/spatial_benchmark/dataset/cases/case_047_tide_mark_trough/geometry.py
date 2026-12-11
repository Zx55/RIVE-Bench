"""State and certificate calculations for the outdoor wash vat."""

from copy import deepcopy
from itertools import product
from json import loads
from math import hypot
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
LAYOUT = loads((ROOT / "layout.json").read_text())
Record = dict[str, Any]
Point = tuple[float, float]
OPTIONS = {letter: f"Eye {letter}" for letter in "ABCD"}
QUESTION = (
    "The two liners bear one old still-water mark. Put the empty wash vat back at that tilt. "
    "Which lettered plumb lines, hung from the centers of the eyes, would reach "
    "the inside of their matching floor patches? Select all that apply. One or more may be correct."
)
ROLES = (
    "front_liner",
    "side_liner",
    "installed_eyes",
    "floor_patches",
    "hanger_heights",
)


def state(variant: str = "base") -> Record:
    node = deepcopy(LAYOUT)
    if variant == "base":
        return node
    change = LAYOUT["controls"][variant]
    if "plane" in change:
        node["historical_water_plane"] = change["plane"]
    if "eye" in change:
        mark, eye = change["eye"]
        node["hanger_eye_centers"][mark] = eye
    if "patch" in change:
        mark, patch = change["patch"]
        node["floor_patches"][mark] = patch
    return node


def tide_line(node: Record, face: str) -> tuple[float, float]:
    origin, a, b = node["historical_water_plane"]
    half = node["inner_half_width"]
    intercept, slope = (
        (origin - b * half, a) if face == "front" else (origin + a * half, b)
    )
    return round(intercept, 8), slope


def floor_hit(eye: list[float], plane: list[float]) -> Point:
    x, y, height = eye
    _, a, b = plane
    return x + a * height, y + b * height


def exact_margin(point: Point, patch: list[float]) -> float:
    x, y = point
    x0, y0, x1, y1 = patch
    return min(x - x0, y - y0, x1 - x, y1 - y)


def interval_margin(
    eye: list[float], plane: list[float], patch: list[float], uncertainty: Record
) -> list[float]:
    x, y, z = eye
    _, a, b = plane
    x0, y0, x1, y1 = patch
    du, dz, edge = (
        uncertainty["hanger_plan_center"],
        uncertainty["hanger_height"],
        uncertainty["each_patch_edge"],
    )
    da, db = uncertainty["old_plane_slope_by_axis"]
    # Each projection is multi-affine in the eye position, height and slope.
    points = [
        floor_hit([x + u * du, y + v * du, z + w * dz], [0, a + s * da, b + t * db])
        for u, v, w, s, t in product((-1, 1), repeat=5)
    ]
    xlo, xhi = min(p[0] for p in points), max(p[0] for p in points)
    ylo, yhi = min(p[1] for p in points), max(p[1] for p in points)
    lower = min(xlo - x0, ylo - y0, x1 - xhi, y1 - yhi) - edge
    upper = min(xhi - x0, yhi - y0, x1 - xlo, y1 - ylo) + edge
    return [round(lower, 6), round(upper, 6)]


def guard_clear_drop(node: Record, letter: str) -> float:
    eye = node["hanger_eye_centers"][letter]
    x, y, height = eye
    end = floor_hit(eye, node["historical_water_plane"])
    dx, dy = end[0] - x, end[1] - y
    length2 = dx * dx + dy * dy
    guards = [node["inner_half_width"] - max(abs(x), abs(y), abs(end[0]), abs(end[1]))]
    for name, (other_x, py, arm_height) in node["hanger_eye_centers"].items():
        px = other_x + node["hanger_stem_offset_x"]
        ratio = min(1.0, max(0.0, ((px - x) * dx + (py - y) * dy) / length2))
        d = hypot(px - x - ratio * dx, py - y - ratio * dy)
        guards.append(d - node["hanger_base_radius"])
        if name != letter and arm_height <= height:
            crossing = 1 - arm_height / height
            qx, qy = x + crossing * dx, y + crossing * dy
            dd = max(0, px - qx, qx - other_x)
            guards.append(hypot(dd, qy - py) - 0.012)
    return min(guards)


def audit_world(node: Record) -> Record:
    h = node["inner_half_width"]
    k, a, b = node["historical_water_plane"]
    corners = [k + a * x + b * y for x, y in product((-h, h), repeat=2)]
    assert min(corners) > 0.075 and max(corners) < node["wall_height"] - 0.070
    options = {}
    for letter, eye in node["hanger_eye_centers"].items():
        patch = node["floor_patches"][letter]
        result = floor_hit(eye, node["historical_water_plane"])
        margin = exact_margin(result, patch)
        bands = interval_margin(
            eye, node["historical_water_plane"], patch, node["prototype_uncertainty"]
        )
        clear = guard_clear_drop(node, letter)
        assert abs(margin) > 0.050 and clear > 0.095
        options[letter] = {
            "floor_hit": [round(axis, 6) for axis in result],
            "signed_edge_margin_m": round(margin, 6),
            "margin_bound_m": bands,
            "solid_clearance_m": round(clear, 6),
            "inside": margin > 0,
        }
    return {
        "water_depth_bounds_at_four_corners_m": [
            round(min(corners), 6),
            round(max(corners), 6),
        ],
        "front_trace_intercept_slope": tide_line(node, "front"),
        "side_trace_intercept_slope": tide_line(node, "side"),
        "options": options,
        "answer": "".join(letter for letter, row in options.items() if row["inside"]),
        "answer_current_straight_down": "".join(
            letter
            for letter, eye in node["hanger_eye_centers"].items()
            if exact_margin(tuple(eye[:2]), node["floor_patches"][letter]) > 0
        ),
    }


def equal_height_band(node: Record, letter: str) -> list[float]:
    x, y, _ = node["hanger_eye_centers"][letter]
    _, a, b = node["historical_water_plane"]
    xmin, ymin, xmax, ymax = node["floor_patches"][letter]
    xband = sorted(((xmin - x) / a, (xmax - x) / a))
    yband = sorted(((ymin - y) / b, (ymax - y) / b))
    return [round(max(xband[0], yband[0]), 6), round(min(xband[1], yband[1]), 6)]


def audit() -> Record:
    base = state()
    output = {}
    for name in ("base", *LAYOUT["controls"]):
        status = audit_world(state(name))
        expected = "ACD" if name == "base" else LAYOUT["controls"][name]["answer"]
        assert status["answer"] == expected, (name, status)
        if name in ("base", "omit_1", "omit_2", "omit_3", "omit_4", "omit_5"):
            for row in status["options"].values():
                lo, hi = row["margin_bound_m"]
                assert (lo > 0) if row["inside"] else (hi < 0), (name, row)
        output[name] = status
    equal_height = {letter: equal_height_band(base, letter) for letter in "ACD"}
    assert max(r[0] for r in equal_height.values()) > min(
        r[1] for r in equal_height.values()
    )
    output["base"]["accepted_common_height_bands_m"] = equal_height
    assert tide_line(base, "side") == tide_line(state("omit_1"), "side")
    assert tide_line(base, "front") == tide_line(state("omit_2"), "front")
    return output

"""Metric design and bounded affine support for each physical landing panel."""

from copy import deepcopy
from json import loads
from math import hypot, radians, sin
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
LAYOUT = loads((ROOT / "layout.json").read_text())
Record = dict[str, Any]
Point = tuple[float, float]
QUESTION = (
    "The test strips show how much the film shrinks along the two colored directions. "
    "The printed film shrinks uniformly by those factors. "
    "Heat the printed sheet the same way, then lay it flat so the center and directions "
    "of its colored cross align with the cross on each tray. Which printed spots would lie "
    "completely inside their matching lettered panels? Select all that apply. One or more may be correct."
)
OPTIONS = {letter: f"Spot {letter}" for letter in "ABCD"}
ROLE_NAMES = (
    "Blue strip",
    "Red strip",
    "Printed film",
    "A and B panels",
    "C and D panels",
)


def dot(a: Point, b: Point) -> float:
    return a[0] * b[0] + a[1] * b[1]


def length(a: Point) -> float:
    return hypot(*a)


def unit(a: Point) -> Point:
    n = length(a)
    return a[0] / n, a[1] / n


def scale(a: Point, k: float) -> Point:
    return a[0] * k, a[1] * k


def plus(a: Point, b: Point) -> Point:
    return a[0] + b[0], a[1] + b[1]


def minus(a: Point, b: Point) -> Point:
    return a[0] - b[0], a[1] - b[1]


def perp(a: Point) -> Point:
    return -a[1], a[0]


def shrink(p: Point, u: Point, v: Point, s: list[float]) -> Point:
    return plus(scale(u, dot(u, p) * s[0]), scale(v, dot(v, p) * s[1]))


def scene(name: str) -> Record:
    node = deepcopy(LAYOUT)
    if name == "base":
        return node
    control = node["controls"][name]
    if "factor" in control:
        axis, factor = control["factor"]
        node["factors"][axis] = factor
    if "dot" in control:
        letter, vector = control["dot"]
        node["dots"][letter] = vector
    if "panel_center" in control:
        letter, center = control["panel_center"]
        node["plates"][letter]["center"] = center
    return node


def plate_polygon(panel: Record) -> list[Point]:
    x = unit(tuple(panel["normal"]))
    y = perp(x)
    w, h = panel["half"]
    center = tuple(panel["center"])
    return [
        plus(center, plus(scale(x, sx * w), scale(y, sy * h)))
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))
    ]


def physical_seating(node: Record) -> dict[str, float]:
    # Each tray presents two separate plates in the same flat keyed frame.
    results = {}
    for group in ("AB", "CD"):
        inside = [node["plates"][letter] for letter in group]
        polygons = [plate_polygon(panel) for panel in inside]
        axes = [(unit(tuple(panel["normal"]))) for panel in inside]
        gaps = []
        for s in (axes[0], perp(axes[0]), axes[1], perp(axes[1])):
            a, b = [sorted(dot(point, s) for point in poly) for poly in polygons]
            gaps.append(max(a[0] - b[-1], b[0] - a[-1]))
        if max(gaps) <= 30:
            raise ValueError("Mounted panels overlap or collide with each other.")
        results[group] = max(gaps)
    return results


def margins(node: Record, model: str = "physical") -> Record:
    u = unit(tuple(node["material_u"]))
    v = perp(u)
    s = node["factors"][:]
    if model == "isotropic":
        s = [sum(s) / 2] * 2
    if model == "swapped":
        s.reverse()
    if model == "camera_axes":
        u, v = (1.0, 0.0), (0.0, 1.0)
    if model == "unshrunk":
        s = [1.0, 1.0]

    lim = node["uncertainty"]
    # For R diag(s) R^T the operator error from rotating both axes together
    # is bounded by the anisotropy times |sin angle|. Add the independent
    # scale-factor allowance, then propagate each Euclidean positional error.
    trans = lim["coupon_factor"] + abs(s[1] - s[0]) * sin(
        radians(lim["material_angle_deg"])
    )
    max_scale = max(s) + lim["coupon_factor"]
    normal_delta = 2 * sin(radians(lim["panel_normal_deg"]) / 2)
    result = {}
    for letter, (a, b, r) in node["dots"].items():
        q = (a, b)
        p = shrink(q, u, v, s)
        panel = node["plates"][letter]
        center = tuple(panel["center"])
        shift = minus(p, center)
        n = unit(tuple(panel["normal"]))
        centers, gaps, changes = [], [], []
        for normal, half in zip((n, perp(n)), panel["half"], strict=True):
            support = r * length(shrink(normal, u, v, s))
            offset = abs(dot(normal, shift))
            centers.append(half - offset)
            gaps.append(half - offset - support)
            center_error = (
                trans * length(q)
                + max_scale * lim["print_center_mm"]
                + lim["matched_origin_mm"]
                + lim["panel_center_mm"]
                + normal_delta * length(shift)
            )
            shape_error = (
                r * (trans + max_scale * normal_delta) + max_scale * lim["radius_mm"]
            )
            changes.append(center_error + shape_error + lim["panel_half_width_mm"])
        result[letter] = {
            "point_mm": list(p),
            "panel_center_margins_mm": centers,
            "whole_spot_side_margins_mm": gaps,
            "nominal_margin_mm": min(gaps),
            "bounded_worst_margin_mm": min(
                g - e for g, e in zip(gaps, changes, strict=True)
            ),
            "bounded_best_margin_mm": min(
                g + e for g, e in zip(gaps, changes, strict=True)
            ),
        }
    return result


def answer(result: Record, checked: bool) -> str:
    if checked:
        for letter, row in result.items():
            if row["bounded_worst_margin_mm"] <= 0 <= row["bounded_best_margin_mm"]:
                raise ValueError(
                    f"{letter} is indecisive at the stated uncertainties: {row}"
                )
    return "".join(
        letter for letter, item in result.items() if item["nominal_margin_mm"] > 0
    )


def worlds() -> Record:
    cases = {}
    for name in ("base", *LAYOUT["controls"]):
        node = scene(name)
        result = margins(node)
        actual = answer(result, checked=True)
        target = "ACD" if name == "base" else LAYOUT["controls"][name]["expected"]
        if actual != target:
            raise ValueError(f"{name} gives {actual}, expected {target}.")
        cases[name] = {
            "factors": node["factors"],
            "answer": actual,
            "plate_clearance_mm": physical_seating(node),
            "margins": result,
        }
    base = scene("base")
    cases["shortcuts"] = {}
    for model in ("isotropic", "swapped", "camera_axes", "unshrunk"):
        result = margins(base, model)
        cases["shortcuts"][model] = {
            "answer": answer(result, checked=False),
            "margins": result,
        }
    return cases

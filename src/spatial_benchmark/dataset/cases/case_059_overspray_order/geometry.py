"""Recover the old upper covers and certify whole-disc coverage by their union."""

from copy import deepcopy
from fractions import Fraction
from itertools import pairwise
from json import loads
from math import hypot, sqrt
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
LAYOUT = loads((ROOT / "layout.json").read_text())
Record = dict[str, Any]
Rect = tuple[Fraction, Fraction, Fraction, Fraction]
Point = tuple[Fraction, Fraction]
COLORS = ("green", "amber", "rust")
SPRAY_OPENING = tuple(Fraction(n, 1000) for n in (286, 258, 771, 797))
OPTIONS = {letter: f"Medallion {letter}" for letter in "ABCD"}
ROLE_NAMES = (
    "Green trial ears",
    "Amber trial ears",
    "Rust trial ears",
    "Clean cover plates",
    "Fresh matching print",
)
QUESTION = (
    "Each matching pair of ears was stacked under its own opening during one straight-down blue test spray. "
    "One ear belongs to the printed sheet and the other to a cover. "
    "The clean covers and fresh print show the positions they had in the keyed frame. "
    "Which medallions would have been completely hidden by the covers, viewed straight down during that test? "
    "Select all that apply. One or more may be correct."
)


def world(name: str) -> Record:
    data = deepcopy(LAYOUT)
    if name == "base":
        return data
    path = data["controls"][name]
    for key, field in (
        ("order", "cover_order_above_print"),
        ("footprint", "cover_footprints"),
        ("medallion", "medallions"),
    ):
        if key in path:
            label, value = path[key]
            data[field][label] = value
    return data


def exact(value: float | int) -> Fraction:
    return Fraction(str(value))


def rectangles(data: Record, names: list[str], d: Fraction) -> list[Rect]:
    boxes = []
    for c in names:
        for spec in (
            data["cover_footprints"][c],
            data["ear_layouts"][c]["witness"],
            data["ear_layouts"][c]["neck"],
        ):
            x0, y0, x1, y1 = map(exact, spec)
            if x0 + d < x1 - d and y0 + d < y1 - d:
                boxes.append((x0 + d, y0 + d, x1 - d, y1 - d))
    return boxes


def contains(panel: Rect, p: Point) -> bool:
    x0, y0, x1, y1 = panel
    return x0 <= p[0] <= x1 and y0 <= p[1] <= y1


def cell_distance_disc(
    node: Record, plates: list[Rect], spot: Point
) -> tuple[Fraction, Point]:
    # Use a margin larger than every disc beyond the photographed sheet so
    # no outside gap can be missed. Plate sides partition each open cell.
    x0, y0, x1, y1 = map(exact, node["frame"])
    blank = Fraction(4)
    xs = sorted({x0 - blank, x1 + blank, *(r[j] for r in plates for j in (0, 2))})
    ys = sorted({y0 - blank, y1 + blank, *(r[j] for r in plates for j in (1, 3))})
    nearest = None
    for xlo, xhi in pairwise(xs):
        for ylo, yhi in pairwise(ys):
            sample = ((xlo + xhi) / 2, (ylo + yhi) / 2)
            if any(contains(cover, sample) for cover in plates):
                continue
            point = (max(xlo, min(xhi, spot[0])), max(ylo, min(yhi, spot[1])))
            dx, dy = spot[0] - point[0], spot[1] - point[1]
            candidate = (dx * dx + dy * dy, point)
            if nearest is None or candidate[0] < nearest[0]:
                nearest = candidate
    if nearest is None:
        raise ValueError(
            "A finite installed cover exceeded the entire registration board."
        )
    return nearest


def validate_physical(node: Record) -> Record:
    footprint = {c: rectangles(node, [c], Fraction(0)) for c in COLORS}
    z = {
        name: (1 if node["cover_order_above_print"][name] else -1) * (index + 1) * 4
        for index, name in enumerate(COLORS)
    }
    z["print"] = 0
    margins = {}
    for c, paper in footprint.items():
        x0, y0, x1, y1 = paper[1]
        ux, vx = x1 - x0, y1 - y0
        a, b, d, e = SPRAY_OPENING
        opening = (x0 + ux * a, y0 + vx * b, x0 + ux * d, y0 + vx * e)
        if any(
            max(r[0], opening[0]) < min(r[2], opening[2])
            and max(r[1], opening[1]) < min(r[3], opening[3])
            for other in COLORS
            if other != c
            for r in footprint[other]
        ):
            raise ValueError(
                "A third cover masks an intended isolated witness opening."
            )
        margins[c] = {
            "spray_opening_xy": [float(x) for x in opening],
            "top_surface": max((c, "print"), key=z.__getitem__),
            "face_elevations_mm": {tag: z[tag] for tag in (c, "print")},
            "first_hit_vertical_interval": True,
            "same_full_overlap": True,
            "untouched_reference_mm": 16,
        }
    disks = list(node["medallions"].items())
    for i, (name, (x, y, r)) in enumerate(disks):
        if not (r < x < 16 - r and r < y < 12 - r):
            raise ValueError(f"Medallion {name} is cropped off its original print.")
        for _, (u, v, q) in disks[i + 1 :]:
            if hypot(x - u, y - v) < r + q + 0.10:
                raise ValueError("The source artwork medallions overlap.")
    return margins


def check(node: Record) -> Record:
    active = [c for c in COLORS if node["cover_order_above_print"][c]]
    unit = node["unit_mm"]
    uncertainty = node["tolerance"]
    edge = exact(uncertainty["edge"])
    # The center allowance is Euclidean after both images are registered.
    disk = exact(uncertainty["center"]) + exact(uncertainty["radius"])
    verdicts = {}
    for a, (x, y, radius) in node["medallions"].items():
        point = (exact(x), exact(y))
        r = exact(radius)
        nominal, exposed = cell_distance_disc(
            node, rectangles(node, active, Fraction(0)), point
        )
        inner, _ = cell_distance_disc(node, rectangles(node, active, edge), point)
        outer, _ = cell_distance_disc(node, rectangles(node, active, -edge), point)
        certain = inner > (r + disk) ** 2
        excluded = outer < (r - disk) ** 2
        if certain == excluded:
            raise ValueError(
                f"The whole-area verdict for {a} lacks the required margin."
            )
        alone = [
            c
            for c in active
            if cell_distance_disc(node, rectangles(node, [c], -edge), point)[0]
            >= (r - disk) ** 2
        ]
        verdicts[a] = {
            "hidden": certain,
            "nominal_margin_mm": (sqrt(nominal) - float(r)) * unit,
            "guaranteed_mm": (sqrt(inner) - float(r + disk)) * unit
            if certain
            else (float(r - disk) - sqrt(outer)) * unit,
            "nearest_exposed_cell_point": [float(v) for v in exposed],
            "center_hidden": any(
                contains(b, point) for b in rectangles(node, active, Fraction(0))
            ),
            "could_fit_under_one_upper_cover": alone,
        }
    return {
        "upper_cover_names": active,
        "answer": "".join(a for a, d in verdicts.items() if d["hidden"]),
        "verdicts": verdicts,
        "paint_witnesses": validate_physical(node),
    }


def audit() -> Record:
    checked = {name: check(world(name)) for name in ("base", *LAYOUT["controls"])}
    for name, row in checked.items():
        want = "BCD" if name == "base" else LAYOUT["controls"][name]["expected"]
        if row["answer"] != want:
            raise ValueError(f"{name} gives {row['answer']} rather than {want}.")
    base = checked["base"]["verdicts"]
    if (
        not base["A"]["center_hidden"]
        or base["A"]["hidden"]
        or base["D"]["could_fit_under_one_upper_cover"]
    ):
        raise ValueError("The intended center-only and single-cover decoys broke.")
    return checked

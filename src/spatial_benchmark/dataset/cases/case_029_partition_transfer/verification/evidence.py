"""Rectify pier and hardware marks from the original RGB scanlines."""

from colorsys import rgb_to_hsv
from fractions import Fraction
from itertools import product
from math import ceil, floor
from pathlib import Path

from PIL import Image

from spatial_benchmark.dataset.artifacts import read_json
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_029_partition_transfer.layout import (
    COLORS,
    SIZE,
)
from spatial_benchmark.dataset.packets.originals import original_images

Band = tuple[Fraction, Fraction]
Edges = tuple[Band, Band]
SCALE = 1000
DEPTH_PAD_PX = 5
HUES = {
    "gauge": (0.014, 0.121),
    "red": (0.0, 0.061),
    "yellow": (0.075, 0.195),
    "green": (0.225, 0.495),
    "blue": (0.504, 0.690),
}


def interval(value: int, radius: int) -> Band:
    return Fraction(value - radius), Fraction(value + radius)


def diff(high: Band, low: Band) -> Band:
    return high[0] - low[1], high[1] - low[0]


def rounded(lo: Fraction, hi: Fraction) -> list[int]:
    return [floor(SCALE * lo), ceil(SCALE * hi)]


def gap(left: Edges, right: Edges) -> list[int]:
    # Cross-ratio of the four edge crossings equals (gap / pier width)².
    start = diff(right[0], left[0])
    end = diff(right[1], left[1])
    w0 = diff(left[1], left[0])
    w1 = diff(right[1], right[0])
    if min(start[0], end[0], w0[0], w1[0]) <= 0:
        raise ValueError("The four putative pier edges must be distinct and ordered.")
    return rounded(
        start[0] * end[0] / (w0[1] * w1[1]), start[1] * end[1] / (w0[0] * w1[0])
    )


def overlaps(a: list[int], b: list[int]) -> bool:
    return max(a[0], b[0]) <= min(a[1], b[1])


def register(front: list[list[int]], rear: list[list[int]]) -> tuple[int, int]:
    plausible = [
        (i, j)
        for i, j in product(range(2), repeat=2)
        if overlaps(front[i], rear[j + 1]) and overlaps(front[i + 1], rear[j])
    ]
    if len(plausible) != 1:
        raise ValueError(
            "The marked pier gaps do not establish a unique reversed triple."
        )
    return plausible[0]


def hue_visible(image: Image.Image, mark: list[int], name: str) -> bool:
    x, y = mark
    sample = image.crop((x + 8, y + 8, x + 12, y + 12)).getdata()
    hsv = [rgb_to_hsv(*[channel / 255 for channel in pixel[:3]]) for pixel in sample]
    lo, hi = HUES[name]
    return (
        sum(
            (lo <= h <= hi or name == "red" and h >= 0.955) and s >= 0.18
            for h, s, _ in hsv
        )
        >= 12
    )


def read(
    image: Image.Image, row: Record, shown: Record, view: int
) -> tuple[list[Edges], dict[str, Band]]:
    marks = row["pier_edges_x"]
    modeled = sorted(shown["visible_pier_edge_px"].values())
    radius = row["radius_px"]
    scan = row["scan_y"]
    if (
        len(marks) != 4
        or not isinstance(radius, int)
        or not 1 <= radius <= 3
        or not 15 < scan < SIZE[1] - 15
        or not row["support"].strip()
    ):
        raise ValueError("Invalid scanline or missing source-feature provenance.")

    faces = []
    prior = -1
    for pair, projected in zip(marks, modeled, strict=True):
        left, right = pair
        if (
            not prior + 2 * radius < left < right - 35
            or left < 10
            or right > SIZE[0] - 10
            or not all(
                abs(reported - expected) <= radius
                for reported, expected in zip(pair, projected, strict=True)
            )
        ):
            raise ValueError(
                "A marked edge is uncertain, overlapping or inconsistent with the rendered pier face."
            )
        prior = right
        faces.append((interval(left, radius), interval(right, radius)))

    visible = {"gauge"} if view == 1 else set(COLORS)
    marks = row["hardware_center_px"]
    if set(marks) != visible:
        raise ValueError(
            "An original must identify its visible marker or all four colored plates."
        )
    points = {}
    for color, mark in marks.items():
        x, y = mark
        rendered = shown["cue_center_px"][color]
        if (
            not 15 < x < SIZE[0] - 15
            or not 0 <= abs(y - scan) <= radius
            or not all(
                abs(a - b) <= radius for a, b in zip(mark, rendered, strict=True)
            )
            or not hue_visible(image, mark, color)
        ):
            raise ValueError(
                f"The original has no confirmed {color} center and surrounding finish."
            )
        # Include the small lateral image displacement between the hardware and pier-face planes.
        points[color] = interval(x, radius + DEPTH_PAD_PX)
    return faces, points


def coordinate(
    mark: Band, first: Edges, second: Edges, reversed_axis: bool
) -> list[int]:
    # Use the physically lower-x edge of each registered pier. They appear on
    # the opposite side of each pier rectangle in the reversed photograph.
    edge = 1 if reversed_axis else 0
    a, b = first[edge], second[edge]
    p = [((u - u0) / (u1 - u0)) for u, u0, u1 in product(mark, a, b)]
    q: Band = (
        min(Fraction(1), diff(second[1], second[0])[0] / diff(first[1], first[0])[1]),
        max(Fraction(1), diff(second[1], second[0])[1] / diff(first[1], first[0])[0]),
    )
    # For the shared edge plane let q be the positive camera-depth ratio
    # at the two anchors. Equal pier widths bound q between 1 and the ratio
    # of their visible widths. The inverse 1D projective chart gives s.
    rectified = []
    for projected, depth_ratio in product((min(p), max(p)), q):
        denom = 1 - projected + projected * depth_ratio
        if denom <= 0:
            raise ValueError(
                "The marked source coordinate has unbounded perspective distortion."
            )
        rectified.append(projected * depth_ratio / denom)
    return rounded(min(rectified), max(rectified))


def near_far(marker: list[int], winner: list[int], other: list[int]) -> int:
    worst_win = max(marker[1] - winner[0], winner[1] - marker[0])
    best_other = max(0, other[0] - marker[1], marker[0] - other[1])
    return best_other - worst_win


def source(root: Path, geometry: Record, world: Record) -> Record:
    obs = read_json(root / "observations.json")
    if not obs["registration"].strip() or not obs["coordinate_model"].strip():
        raise ValueError("Missing source model or overlap provenance.")
    captured = {(r["variant"], r["view"]): r for r in world["captures_inspected"]}
    results = {}
    for variant, frames in original_images(root).items():
        if [frame["view"] for frame in frames] != [1, 2]:
            raise ValueError("The survey and receiver faces must be selected in order.")
        face_rows = []
        for frame, row in zip(frames, obs["frames"][variant], strict=True):
            view = frame["view"]
            rendered = captured[(variant, view)]
            if (
                row["view"] != view
                or row["sha256"] != frame["sha256"]
                or rendered["sha256"] != frame["sha256"]
            ):
                raise ValueError(
                    "The source annotation does not bind the selected RGB bytes."
                )
            with Image.open(root / frame["path"]) as image:
                if image.size != SIZE or image.mode != "RGB":
                    raise ValueError(
                        "The source metrology requires the original RGB raster."
                    )
                face_rows.append(read(image, row, rendered["findings"], view))

        (fo, front_marks), (ro, rear_marks) = face_rows
        fg = [gap(a, b) for a, b in zip(fo, fo[1:])]
        rg = [gap(a, b) for a, b in zip(ro, ro[1:])]
        f, r = register(fg, rg)
        if (
            not fo[f][1][1]
            < front_marks["gauge"][0]
            < front_marks["gauge"][1]
            < fo[f + 1][0][0]
        ):
            raise ValueError(
                "The orange center is not visibly in the first registered bay."
            )
        gauge = coordinate(front_marks["gauge"], fo[f], fo[f + 1], False)
        plates = {
            color: coordinate(mark, ro[r + 2], ro[r + 1], True)
            for color, mark in rear_marks.items()
        }
        margins = {
            color: min(
                near_far(gauge, plates[color], plates[other])
                for other in COLORS
                if color != other
            )
            for color in COLORS
        }
        winners = [color for color, margin in margins.items() if margin > 0]
        if len(winners) != 1:
            raise ValueError(
                "The original-grounded intervals do not give a unique nearest plate."
            )
        results[variant] = {
            "front_gap_signature": fg,
            "rear_gap_signature": rg,
            "front_triple": f,
            "rear_triple": r,
            "marker_millibay": gauge,
            "plate_millibay": plates,
            "option_lead_millibay": margins,
            "answer": "ABCD"[COLORS.index(winners[0])],
        }
    return obs | {"partition_metrology": results}

"""Bound projected footprint edges and all physically drawn tape segments."""

from fractions import Fraction
from itertools import pairwise, product
from pathlib import Path

import numpy as np

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.verification.evidence.optical.bounds import (
    Band,
    absolute,
    greatest,
    least,
)
from spatial_benchmark.verification.evidence.optical.certificates import (
    check_layout,
    finite_verdict_lines,
    labels,
    theorem,
    with_bounds,
)
from spatial_benchmark.verification.evidence.optical.pixels import (
    axis_at,
    center,
    hue,
    rgb,
)
from spatial_benchmark.verification.recipe import Recipe

from ..layout import CASE_ID

UNIT = 1000
AXES = {"x0": "blue", "x1": "amber", "y0": "blue", "y1": "amber"}
NAMES = {
    "A": ("A0", "A1"),
    "B": ("B0", "B1"),
    "C": ("C0", "C1", "C2"),
    "D": ("D0", "D1"),
}


def photo_edges(image, hint, lo, hi):
    col, row = map(round, hint)
    start, stop = sorted((round(lo), round(hi)))
    band = image[row - 6 : row + 7, start : stop + 1, :].mean(axis=(0, 2))
    edge = max(np.median(band[:22]), np.median(band[-22:]))
    peak = np.median(band[col - start - 25 : col - start + 26])
    if peak - edge < 18:
        raise ValueError(
            f"The actual illumination edges are not separated ({edge:.2f}, {peak:.2f})."
        )
    found = np.flatnonzero(band > (edge + peak) / 2)
    return (int(found[0]) + start, int(found[-1]) + start)


def project(fn, *ranges):
    reads = [fn(*vals) for vals in product(*((b.lo, b.hi) for b in ranges))]
    return Band(min(reads), max(reads))


def source(root: Path, layout: Record, world: Record) -> Record:
    hints = {c["sha256"]: c["findings"]["marks_px"] for c in world["captures"]}

    def read(
        root: Path, photos: list[Record], _layout: Record
    ) -> tuple[Record, dict[str, Band]]:
        targets = {
            k: color
            for c, color in zip(
                "ABCD", ("teal", "rust", "purple", "amber"), strict=True
            )
            for k in NAMES[c]
        }
        casts = (
            {"reg0": "blue", "reg1": "amber"},
            AXES
            | {
                "g": "purple",
                "k": "teal",
                "lo": "teal",
                "hi": "rust",
                "s0": "blue",
                "s1": "amber",
            },
            AXES | targets,
            AXES | {"near": "blue", "far": "amber", "lo": "teal", "hi": "rust"},
        )
        points = []
        images = []
        for photo, role in zip(photos, casts, strict=True):
            image = rgb(root / photo["path"])
            hint = hints[photo["sha256"]]
            images.append(image)
            points.append(
                {k: center(image, hint[k], (17, 17), hue(c)) for k, c in role.items()}
            )

        p0, p1 = (points[0][k][0] for k in ("reg0", "reg1"))
        card_center = hints[photos[0]["sha256"]]["read"]
        bright0, bright1 = photo_edges(images[0], card_center, p0, p1)
        span = (
            Band.around(bright1 - bright0, 6)
            * Band.around(Fraction(53, 10))
            / absolute(Band.around(p1 - p0, 6))
        )
        half = span / Band.around(2)

        def section(role, k, axis, bounds):
            dim = "xy".index(axis)
            p = points[role]
            return axis_at(
                p[k][dim], p[axis + "0"][dim], p[axis + "1"][dim], *bounds, 3
            )

        gate_x = section(1, "g", "x", (-2, 5))
        card_x = section(1, "k", "x", (-2, 5))
        gobo = (
            section(1, "hi", "y", (-2, 2)) - section(1, "lo", "y", (-2, 2))
        ) / Band.around(2)
        if (half - gobo).lo <= 0 or (card_x - gate_x).lo <= 0:
            raise ValueError(
                "The calibration does not determine a finite point source."
            )
        calibration = project(
            lambda c, h, j, k: (c * j - h * k) / (c - h), half, gobo, gate_x, card_x
        )
        compatible = [
            calibration.meet(section(1, name, "x", (-2, 5))) for name in ("s0", "s1")
        ]
        compatible = [
            candidate for candidate in compatible if candidate.lo <= candidate.hi
        ]
        if len(compatible) != 1:
            raise ValueError(
                "The card does not distinguish the two installed lamp sockets."
            )
        lamp = compatible[0]
        # Camera 2 is an orthographic top view of a jig on exact machined mounting slots.
        # The continuous source calculation uses the actual 3 px bands before entering Lean.
        left, right = (section(3, k, "x", (4, 6)) for k in ("near", "far"))
        lo, hi = (section(3, k, "y", (0, 3)) for k in ("lo", "hi"))
        options = {}
        observation = {}
        for c, names in NAMES.items():
            tape = [
                (section(2, k, "x", (8, 12)), section(2, k, "y", (-5, 5)))
                for k in names
            ]
            tests = []
            intervals = []
            for a, b in pairwise(tape):
                vertices = [
                    (x, y + Band.around(Fraction(s, 100)))
                    for x, y in (a, b)
                    for s in (-3, 3)
                ]
                wedge = [
                    project(
                        lambda gate, width, row, source: width
                        * (row - source)
                        / (gate - source),
                        gate_x,
                        gobo,
                        x,
                        lamp,
                    )
                    - absolute(y)
                    for x, y in vertices
                ]
                post = [
                    project(
                        lambda hp, row, ordinate, source: (hp - source)
                        * ordinate
                        / (row - source),
                        xwall,
                        x,
                        y,
                        lamp,
                    )
                    for x, y in vertices
                    for xwall in (left, right)
                ]
                shadow = greatest(lo - greatest(*post), least(*post) - hi)
                tests.append(least(*wedge, shadow))
                intervals.append(
                    {
                        "beam_clearance": least(*wedge).values(),
                        "post_clearance": shadow.values(),
                        "post_intercepts": [p.values() for p in post],
                    }
                )
            options[c] = least(*tests)
            observation[c] = intervals
        obs = {
            "card_width": span.values(),
            "gobo_half": gobo.values(),
            "lamp_depth": lamp.values(),
            "card_implied_lamp_depth": calibration.values(),
            "post_x_range": [left.values(), right.values()],
            "post_y_range": [lo.values(), hi.values()],
            "segment_margins": observation,
            "pixel_allowance": 3,
        }
        return obs, options

    return with_bounds(root, layout, world, read, UNIT)


def packed_path(points):
    return "[" + ", ".join("[" + ", ".join(map(str, p)) + "]" for p in points) + "]"


def proofs(layout: Record, answers: dict[str, str], evidence: Record) -> list[str]:
    lines = ["open FoldedProjector"]
    for variant, w in layout["worlds"].items():
        routes = "[" + ", ".join(packed_path(path) for path in w["paths"]) + "]"
        fields = ", ".join(
            str(w[k]) for k in ("lamp", "card", "gobo", "post", "tape_half")
        )
        lines.append(f"def {CASE_ID}_{variant}_world : Layout := ⟨{fields}, {routes}⟩")
    a = f"{CASE_ID}_base_world"
    b = f"{CASE_ID}_twin_world"
    lines.append(
        theorem(
            "folded_tape_endpoint_shortcut",
            f"endpointsOnly {a} = [0,1,2] ∧ decisionSet {a} = [0,1]",
        )
    )
    lines.append(
        theorem("folded_tape_fitted_lamp_control", f"decisionSet {a} ≠ decisionSet {b}")
    )
    return lines + finite_verdict_lines(CASE_ID, "margin", answers, evidence)


RECIPE = Recipe(
    CASE_ID,
    CASE_ID,
    source,
    proofs,
    check_layout,
    labels,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
    multiple_select=True,
)

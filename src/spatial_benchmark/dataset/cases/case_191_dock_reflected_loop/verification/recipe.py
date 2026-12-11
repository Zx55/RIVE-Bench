"""Recover the orange reflected loop by a registered water-plane pixel read."""

from fractions import Fraction
from pathlib import Path

import numpy as np

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.verification.evidence.optical.bounds import Band, absolute, ranks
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


def orange(image):
    r, g, b = image.transpose(2, 0, 1)
    return (r > g + 31) & (g > b + 19) & (r > 139)


def reflected_ring(image, hint):
    x, y = map(round, hint)
    radius = 72
    low = y - radius
    arr = orange(image[low : y + radius + 1, x - radius : x + radius + 1])
    rows = []
    widths = []
    for row, is_orange in enumerate(arr):
        picks = np.flatnonzero(is_orange)
        if len(picks) > 1:
            widths.append(picks[-1] - picks[0])
            rows.append(row)
    if not widths or max(widths) < 36:
        raise ValueError(
            "The actual water image does not contain the full orange ring."
        )
    body = [
        r for r, width in zip(rows, widths, strict=True) if width >= 0.77 * max(widths)
    ]
    return (Fraction(x), Fraction(min(body) + max(body) + 2 * low, 2))


def source(root: Path, layout: Record, world: Record) -> Record:
    lookup = {c["sha256"]: c["findings"]["marks_px"] for c in world["captures"]}

    def read(
        root: Path, photos: list[Record], _layout: Record
    ) -> tuple[Record, dict[str, Band]]:
        keys = (
            {"near": "blue", "datum": "teal", "far": "amber"},
            {
                "x0": "blue",
                "x1": "amber",
                "stem": "rust",
                "h0": "blue",
                "h1": "amber",
                "eye": "teal",
            },
            dict(zip("ABCD", ("teal", "rust", "purple", "amber"), strict=True))
            | {"h0": "blue", "h1": "amber"},
        )
        values = []
        for role, (profile, shot) in enumerate(zip(keys, photos, strict=True)):
            image = rgb(root / shot["path"])
            hint = lookup[shot["sha256"]]
            row = {
                k: center(image, hint[k], (18, 18), hue(c)) for k, c in profile.items()
            }
            if role == 0:
                row["reflection"] = reflected_ring(image, hint["reflection"])
            values.append(row)

        reflected, p, q = values
        datum = reflected["datum"][1]
        # The image center and waterline fiducials are on the same pinhole section.
        # For the measured short displacement around the central tick, this envelope
        # includes both endpoint secants and the residual projective curvature.
        reads = [
            axis_at(
                reflected["reflection"][1],
                datum,
                reflected[k][1],
                Fraction("3.2"),
                Fraction(z),
                3,
                target_extra=2,
            )
            for k, z in (("near", "2.65"), ("far", "3.75"))
        ]
        q_water = Band(
            min(v.lo for v in reads), max(v.hi for v in reads)
        ) + Band.around(0, Fraction(1, 50))
        stem = axis_at(p["stem"][0], p["x0"][0], p["x1"][0], 0, 9, 3)
        eye = axis_at(
            p["eye"][1], p["h0"][1], p["h1"][1], Fraction(1, 5), Fraction(11, 4), 3
        )
        rails = {
            c: axis_at(q[c][1], q["h0"][1], q["h1"][1], 0, Fraction(53, 10), 3)
            for c in "ABCD"
        }
        h = eye * (stem / q_water - Band.around(1))
        evidence = {
            "water_hit": q_water.values(),
            "eye_height": eye.values(),
            "stem_depth": stem.values(),
            "rail_tops": {c: v.values() for c, v in rails.items()},
            "loop_height": h.values(),
            "pixel_allowance": 3,
        }
        return evidence, ranks({c: absolute(rail - h) for c, rail in rails.items()})

    return with_bounds(root, layout, world, read, UNIT)


def proofs(layout: Record, answers: dict[str, str], evidence: Record) -> list[str]:
    lines = ["open DockReflection"]
    for v, w in layout["worlds"].items():
        packed = ", ".join(
            map(str, (w["eye_height"], w["water_read"], w["stem_x"], w["rail_tops"]))
        )
        lines.append(f"def {CASE_ID}_{v}_world : Layout := ⟨{packed}⟩")
        lines.append(
            theorem(
                f"reflected_water_hit_is_finite_{v}",
                f"reflectionFits {CASE_ID}_{v}_world",
            )
        )
    lines.append(
        theorem(
            "dock_mount_control",
            f"decisionSet {CASE_ID}_base_world ≠ decisionSet {CASE_ID}_twin_world",
        )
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
)

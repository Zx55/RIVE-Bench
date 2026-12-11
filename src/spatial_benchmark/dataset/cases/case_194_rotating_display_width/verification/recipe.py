"""Measure both cabinet sides, actual stop direction and signed guide limits."""

from fractions import Fraction
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.verification.evidence.optical.bounds import Band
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


def source(root: Path, layout: Record, world: Record) -> Record:
    hints = {c["sha256"]: c["findings"]["marks_px"] for c in world["captures"]}

    def read(
        root: Path, photos: list[Record], _layout: Record
    ) -> tuple[Record, dict[str, Band]]:
        dimensions = {"reg0": "blue", "reg1": "amber", "left": "teal", "right": "rust"}
        guide_keys = {
            c + str(k): color
            for c, color in zip(
                "ABCD", ("teal", "rust", "purple", "amber"), strict=True
            )
            for k in (0, 1)
        }
        readings = (
            dimensions,
            dimensions,
            {
                "x0": "blue",
                "x1": "amber",
                "y0": "blue",
                "y1": "amber",
                "center": "purple",
                "stop": "rust",
                "start": "teal",
            },
            {"reg0": "blue", "reg1": "amber"} | guide_keys,
        )
        points = []
        for photo, keys in zip(photos, readings, strict=True):
            image = rgb(root / photo["path"])
            mark = hints[photo["sha256"]]
            points.append(
                {
                    k: center(image, mark[k], (20, 20), hue(col))
                    for k, col in keys.items()
                }
            )

        def coord(role, key, low, high, dim=0, a="reg0", b="reg1"):
            p = points[role]
            return axis_at(p[key][dim], p[a][dim], p[b][dim], low, high, 3)

        def measured_length(role, a, b, range_half):
            return coord(role, b, -range_half, range_half) - coord(
                role, a, -range_half, range_half
            )

        w, d = (measured_length(j, "left", "right", Fraction(13, 4)) for j in (0, 1))
        x = coord(2, "stop", -4, 4, a="x0", b="x1") - coord(
            2, "center", -4, 4, a="x0", b="x1"
        )
        y = coord(2, "stop", 0, 4, 1, "y0", "y1") - coord(
            2, "center", 0, 4, 1, "y0", "y1"
        )
        if y.lo <= 0:
            raise ValueError("The fitted stop must be in the positive turn sense.")
        regime = y * w - x * d
        if regime.lo > 0:
            peak = w.square() + d.square()
            maximum_source = "interior support"
        elif regime.hi < 0 and x.lo > 0:
            slope = y / x
            if (slope * w - d).hi >= 0:
                raise ValueError(
                    "A possible fitted stop reaches the interior support direction."
                )
            # In this branch support grows along the allowed turn. Use the same
            # endpoint slope in numerator and denominator to preserve that dependence.
            extremal = (
                (a + s * b) ** 2 / (1 + s * s)
                for a, b, s in (
                    (w.lo, d.lo, slope.lo),
                    (w.hi, d.hi, slope.hi),
                )
            )
            peak = Band(*extremal)
            maximum_source = "terminal support"
        else:
            raise ValueError(
                "The images do not establish which part of the continuous sweep attains the maximum."
            )
        guides = {
            c: (
                coord(3, c + "0", -Fraction(57, 10), Fraction(57, 10)),
                coord(3, c + "1", -Fraction(57, 10), Fraction(57, 10)),
            )
            for c in "ABCD"
        }
        limits = {}
        for letter, (left, right) in guides.items():
            if not left.hi < 0 < right.lo:
                raise ValueError("A guide does not bracket the rotation axis.")
            a, b = (left * Band(2, 2)).square(), (right * Band(2, 2)).square()
            limits[letter] = Band(min(a.lo, b.lo), min(a.hi, b.hi)) - peak
        obs = {
            "body_width": w.values(),
            "body_depth": d.values(),
            "stop_x": x.values(),
            "stop_y": y.values(),
            "guide_limits": {
                k: [a.values(), b.values()] for k, (a, b) in guides.items()
            },
            "maximum_squared": peak.values(),
            "maximum_source": maximum_source,
            "pixel_allowance": 3,
        }
        return obs, limits

    return with_bounds(root, layout, world, read, UNIT)


def proofs(layout: Record, answers: dict[str, str], evidence: Record) -> list[str]:
    lines = ["open RotatingDisplay"]
    for v, w in layout["worlds"].items():
        packed = ", ".join(map(str, (w["side"], w["stop"], w["guides"])))
        lines.append(f"def {CASE_ID}_{v}_world : Layout := ⟨{packed}⟩")
    lines.append(
        theorem(
            "endpoints_only_falsely_admit_A_and_C",
            f"endpointsOnly {CASE_ID}_base_world = [0, 1, 2, 3] ∧ decisionSet {CASE_ID}_base_world = [1, 3]",
        )
    )
    lines.append(
        theorem(
            "fitted_stop_control",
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
    multiple_select=True,
)

"""Read the fitted swing, register the floor, and bound whole swept clearance."""

from math import ceil, floor
from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import observations, point
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    check_geometry,
    signed_interval,
)
from spatial_benchmark.verification.lean.bounded_options import option_certificates
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe

from ..layout import FIELDS, OPTIONS, QUERY, measurements, verdict

PREFIX = "terrace_rail"
PX = 2.0
Band = tuple[float, float]


def fit(
    shot: Record, where: str, origin: str, reference: str, end: str, axis: int
) -> Band:
    p = point(shot, where)[axis]
    a = point(shot, origin)[axis]
    b = point(shot, reference)[axis]
    c = point(shot, end)[axis]
    return signed_interval(p, a, a + (c - b), 1000, PX * 1.5)


def plus(a: Band, b: Band) -> Band:
    return a[0] + b[0], a[1] + b[1]


def sub(a: Band, b: Band) -> Band:
    return a[0] - b[1], a[1] - b[0]


def smaller(a: Band, b: Band) -> Band:
    return min(a[0], b[0]), min(a[1], b[1])


def larger(a: Band, b: Band) -> Band:
    return max(a[0], b[0]), max(a[1], b[1])


def square(a: Band) -> Band:
    lo, hi = a
    return (0 if lo <= 0 <= hi else min(lo * lo, hi * hi), max(lo * lo, hi * hi))


def above(a: Band) -> Band:
    return (max(0, a[0]), max(0, a[1]))


def clamped_delta(sample: Band, limit: Band) -> Band:
    def diff(x: float, m: float) -> float:
        return x - max(0, min(x, m))

    return diff(sample[0], limit[1]), diff(sample[1], limit[0])


def reject_margin(x: Band, y: Band, length: Band, r: Band) -> tuple[Band, ...]:
    return (
        smaller(x, y),
        sub(plus(square(x), square(y)), square(plus(length, r))),
        sub(plus(square(above(sub(x, length))), square(y)), square(r)),
        sub(plus(square(x), square(clamped_delta(y, length))), square(r)),
    )


def read(root: Path, geometry: Record, world: Record) -> Record:
    result = {}
    for variant, images in observations(root, geometry, world, 3).items():
        fitted, plan, side = (images[k] for k in ("1", "2", "4"))
        lo, hi = signed_interval(
            point(fitted, "pinStop")[1],
            point(fitted, "underO")[1],
            point(fitted, "underY")[1],
            316,
            PX,
        )
        if hi < 158:
            sense = -1
        elif lo > 158:
            sense = 1
        else:
            raise ValueError(
                "Slot endpoint cannot be signed from the photographed key."
            )
        track = fit(plan, "cap", "pivot", "frameO", "frameX", 0)
        rail_d = fit(plan, "railFar", "railNear", "frameO", "frameY", 1)
        scale = point(side, "scale1")[1] - point(side, "scale0")[1]
        px = point(side, "potHi")[0] - point(side, "potLo")[0]
        pot_d = signed_interval(px, 0.0, -scale, 1000, PX * 1.7)
        rad = ((rail_d[0] + pot_d[0]) / 2, (rail_d[1] + pot_d[1]) / 2)
        heights = {
            k: fit(side, k, "scale0", "scale0", "scale1", 1)
            for k in ("potLo", "potHi", "railLow", "railHigh")
        }
        overlap = sub(
            smaller(heights["railHigh"], heights["potHi"]),
            larger(heights["railLow"], heights["potLo"]),
        )
        values = []
        for k in OPTIONS:
            x = fit(plan, k, "pivot", "frameO", "frameX", 0)
            y = fit(plan, k, "pivot", "frameO", "frameY", 1)
            if x[0] <= 0:
                raise ValueError(
                    "A candidate falls outside the admissible positive-x plan."
                )
            if sense < 0:
                y = (-y[1], -y[0])
            values.extend(reject_margin(x, y, track, rad))
        result[variant] = {
            "bounds": dict(
                zip(
                    FIELDS,
                    ([floor(lo), ceil(hi)] for lo, hi in (*values, overlap)),
                    strict=True,
                )
            ),
            "swing_sense": sense,
            "slot_end_mm": [lo, hi],
            "track_mm": list(track),
            "sum_radius_mm": list(rad),
            "heights_relative_mm": {k: list(v) for k, v in heights.items()},
            "images": images,
            "feature_tolerance_px": PX,
        }
    return result


def proofs(geometry: Record, answers: dict[str, str], source: Record) -> list[str]:
    result = ["open Terrace"]
    for variant, key in answers.items():
        result.extend(
            option_certificates(
                f"{PREFIX}_{variant}",
                FIELDS,
                geometry["worlds"][variant]["witness"],
                {name: tuple(span) for name, span in source[variant]["bounds"].items()},
                key,
            )
        )
    longer = measurements(1, 2170)
    literals = ", ".join(str(longer[key]) for key in FIELDS)
    name = f"{PREFIX}_long_cap"
    passing = verdict(longer)
    result.append(f"def {name} : State := ⟨{literals}⟩")
    for k in OPTIONS:
        pos = f"passes {name} .{k.lower()}"
        result.append(
            theorem(f"{name}_{k.lower()}", pos if k in passing else f"¬ ({pos})")
        )
    return result


RECIPE = Recipe(
    query=QUERY,
    prefix=PREFIX,
    source=read,
    proofs=proofs,
    check_geometry=check_geometry,
    multiple_select=True,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
)

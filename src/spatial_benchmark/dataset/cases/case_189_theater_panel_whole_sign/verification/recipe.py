"""Recover the full finite sign and two fitted apertures from distinct photographs."""

from itertools import product
from math import floor, ceil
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

from ..layout import EYE_Z, FIELDS, OPTIONS, OTHER, QUERY, physical_state, verdict

PREFIX = "theater_sign"
Band = tuple[float, float]
PX = 2.0


def planner(photo: Record, key: str, axis: int) -> Band:
    origin = (-640, -2690)[axis]
    a = point(photo, "plan0")[axis]
    b = point(photo, ("planX", "planY")[axis])[axis]
    low, high = signed_interval(point(photo, key)[axis], a, b, 1000, PX)
    return (low + origin, high + origin)


def plane(photo: Record, prefix: str, feature: str, axis: int) -> Band:
    origin = ((-320 if prefix == "sign" else -1500), 1490)[axis]
    pitch = ((800 if prefix == "sign" else 3000), 1000)[axis]
    a = point(photo, prefix + "ref0")[axis]
    b = point(photo, prefix + ("refY", "refZ")[axis])[axis]
    low, high = signed_interval(point(photo, prefix + feature)[axis], a, b, pitch, PX)
    return (low + origin, high + origin)


def rays(a: Band, b: Band, d: Band, x: Band, tx: Band) -> Band:
    if x[1] >= tx[0] or d[1] >= x[0]:
        raise ValueError("The panel is not between the studs and the sign.")
    values = [
        p + (q - p) * (mark - near) / (far - near)
        for p, q, mark, near, far in product(a, b, x, d, tx)
    ]
    return (min(values), max(values))


def left_difference(a: Band, b: Band) -> Band:
    return (a[0] - b[1], a[1] - b[0])


def clip_margin(
    y: Band,
    z: Band,
    sign: tuple[Band, ...],
    window: tuple[Band, ...],
    x0: Band,
    span: Band,
    tx: Band,
) -> Band:
    signs = (
        rays(y, sign[0], x0, span, tx),
        rays(y, sign[1], x0, span, tx),
        rays(z, sign[2], x0, span, tx),
        rays(z, sign[3], x0, span, tx),
    )
    tests = (
        left_difference(signs[0], window[0]),
        left_difference(window[1], signs[1]),
        left_difference(signs[2], window[2]),
        left_difference(window[3], signs[3]),
    )
    return min(t[0] for t in tests), min(t[1] for t in tests)


def read(root: Path, geom: Record, world: Record) -> Record:
    result = {}
    for variant, photos in observations(root, geom, world, 4).items():
        plan, far, near, sign = (photos[k] for k in ("1", "2", "4", "5"))
        apertures = {}
        for name, photo in (("near", near), ("far", far)):
            depth = (
                planner(plan, name + "front", 0)[0],
                planner(plan, name + "back", 0)[1],
            )
            ranges = tuple(
                plane(photo, name, side, axis)
                for axis in (0, 1)
                for side in ("left", "right")
            )
            apertures[name] = (depth, ranges)
        target = tuple(
            plane(sign, "sign", side, axis)
            for axis in (0, 1)
            for side in ("Low", "High")
        )
        tx = planner(plan, "planeSign", 0)
        bounds = {}
        for k in OPTIONS:
            x0 = planner(plan, k, 0)
            y0 = planner(plan, k, 1)
            for panel, (depth, window) in apertures.items():
                lo, hi = clip_margin(y0, (EYE_Z, EYE_Z), target, window, x0, depth, tx)
                bounds[panel + k] = [floor(lo), ceil(hi)]
        result[variant] = {
            "bounds": bounds,
            "photos": photos,
            "registered_apertures": {
                k: [list(depth), [list(span) for span in opening]]
                for k, (depth, opening) in apertures.items()
            },
            "sign_extents": [list(span) for span in target],
            "pixel_tolerance": PX,
        }
    return result


def proofs(geom: Record, answers: dict[str, str], source: Record) -> list[str]:
    statements = ["open ThroughPanels"]
    for variant, key in answers.items():
        statements.extend(
            option_certificates(
                f"{PREFIX}_{variant}",
                FIELDS,
                geom["worlds"][variant]["witness"],
                {name: tuple(span) for name, span in source[variant]["bounds"].items()},
                key,
            )
        )
    state = physical_state(OTHER)
    record = ", ".join(str(state[k]) for k in FIELDS)
    extra = f"{PREFIX}_other_near_panel"
    statements.append(f"def {extra} : State := ⟨{record}⟩")
    good = verdict(state)
    for k in OPTIONS:
        claim = f"passes {extra} .{k.lower()}"
        statements.append(
            theorem(f"{extra}_{k.lower()}", claim if k in good else f"¬ ({claim})")
        )
    return statements


RECIPE = Recipe(
    query=QUERY,
    prefix=PREFIX,
    source=read,
    proofs=proofs,
    check_geometry=check_geometry,
    multiple_select=True,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
)

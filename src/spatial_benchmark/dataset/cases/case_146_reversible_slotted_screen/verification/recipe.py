"""Reconstruct opaque-shadow intervals from five calibrated native photos."""

from itertools import product
from math import ceil, floor
from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import observations, point
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    check_geometry,
    signed_interval,
)
from spatial_benchmark.verification.lean.bounded_options import (
    BoundedReading,
    option_certificates,
)
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe

from ..layout import (
    EYE_DATUM,
    FIELDS,
    LETTER_FIELDS,
    LOOSE_DATUM,
    NEAR_DATUM,
    OPTIONS,
    QUERY,
    SHAFT_DATUM,
    STRIP_DATUM,
)

PREFIX = "reversible_screen"
PIXELS = 1.5


def band(
    image: Record,
    name: str,
    calibration: tuple[str, str],
    scale: tuple[float, float],
    axis: int,
) -> BoundedReading:
    first, last = (point(image, key)[axis] for key in calibration)
    low, high = signed_interval(
        point(image, name)[axis],
        first,
        last,
        round(1000 * (scale[1] - scale[0])),
        PIXELS,
    )
    start = round(1000 * scale[0])
    return start + floor(low), start + ceil(high)


def xy(
    image: Record,
    prefix: str,
    name: str,
    frame: tuple[tuple[float, float], tuple[float, float]],
) -> tuple[BoundedReading, BoundedReading]:
    x = band(image, name, (prefix + "O", prefix + "X"), frame[0], 1)
    y = band(image, name, (prefix + "O", prefix + "Y"), frame[1], 0)
    return x, y


def neg(b: BoundedReading) -> BoundedReading:
    return -b[1], -b[0]


def rebase(b: BoundedReading, axis: BoundedReading) -> BoundedReading:
    return tuple(2 * v + w for v, w in zip(axis, neg(b), strict=True))


def project(
    eye: tuple[BoundedReading, BoundedReading],
    plane: BoundedReading,
    edge: BoundedReading,
    target: BoundedReading,
) -> BoundedReading:
    xs, ys = eye
    if not xs[1] < plane[0] <= plane[1] < target[0]:
        raise ValueError("Source planes lack a strict front-to-back registration.")
    values = [
        y + (t - x) * (p - y) / (d - x)
        for x, y, d, p, t in product(xs, ys, plane, edge, target)
    ]
    return floor(min(values) * 1000), ceil(max(values) * 1000)


def union_extrema(
    eye: tuple[BoundedReading, BoundedReading],
    faces: tuple[BoundedReading, BoundedReading],
    low: BoundedReading,
    high: BoundedReading,
    target: BoundedReading,
) -> tuple[BoundedReading, BoundedReading]:
    left = [project(eye, p, low, target) for p in faces]
    right = [project(eye, p, high, target) for p in faces]
    return (
        (min(v[0] for v in left), min(v[1] for v in left)),
        (max(v[0] for v in right), max(v[1] for v in right)),
    )


def read(root: Path, geometry: Record, world: Record) -> Record:
    result = {}
    for variant, images in observations(root, geometry, world, 5).items():
        stations, near, loose, stripe, spindle = (images[str(n)] for n in range(2, 7))
        a, b, k = (point(spindle, name)[1] for name in ("shaftUp", "shaftDown", "key"))
        middle = (a + b) / 2
        if abs(k - middle) < 3 * PIXELS:
            raise ValueError("Installed shaft tooth has no distinguishable sign.")
        inverted = k > middle
        pivot_y = band(
            spindle, "shaftPivot", ("shaftDown", "shaftUp"), (-4.54, -3.65), 1
        )
        far_x = tuple(
            band(spindle, name, ("shaftO", "shaftX"), SHAFT_DATUM, 0)
            for name in ("farFront", "farBack")
        )
        floor_edge = point(loose, "slotDown")[1]
        top_edge = point(loose, "slotUp")[1]
        test_level = [point(loose, name)[1] for name in ("slotLo", "slotHi")]
        if not top_edge + 2 * PIXELS < min(test_level) < floor_edge - 2 * PIXELS:
            raise ValueError("The aperture must admit a full-width horizontal eye ray.")
        if not top_edge + 2 * PIXELS < max(test_level) < floor_edge - 2 * PIXELS:
            raise ValueError(
                "The slot's opposite edge does not clear the eye-ray level."
            )
        manufactured = [
            band(loose, name, ("looseO", "looseY"), LOOSE_DATUM, 0)
            for name in ("leftOuter", "slotLo", "slotHi", "rightOuter")
        ]
        if inverted:
            manufactured = [rebase(v, pivot_y) for v in reversed(manufactured)]
        a, b, c, d = manufactured
        near0 = xy(near, "near", "nearLo", NEAR_DATUM)
        near1 = xy(near, "near", "nearHi", NEAR_DATUM)
        tx, striplo = xy(stripe, "strip", "stripLower", STRIP_DATUM)
        _, striphi = xy(stripe, "strip", "stripUpper", STRIP_DATUM)
        bounds = {
            "stripLo": tuple(v * 1000 for v in striplo),
            "stripHi": tuple(v * 1000 for v in striphi),
        }
        for letter in OPTIONS:
            eye = xy(stations, "eye", letter, EYE_DATUM)
            ranges = (
                *union_extrema(eye, (near0[0], near1[0]), near0[1], near1[1], tx),
                *union_extrema(eye, far_x, a, b, tx),
                *union_extrema(eye, far_x, c, d, tx),
            )
            bounds.update(
                {k + letter: v for k, v in zip(LETTER_FIELDS, ranges, strict=True)}
            )
        result[variant] = {
            "bounds": {key: list(value) for key, value in bounds.items()},
            "images": images,
            "installed_leaf": "reverse" if inverted else "forward",
            "pixel_read_radius": PIXELS,
            "shaft_axis_mm": list(pivot_y),
            "opaque_near_faces_mm": [list(near0[0]), list(near1[0])],
            "opaque_far_faces_mm": [list(value) for value in far_x],
            "vertical_clearance_after_pixel_uncertainty": min(
                min(test_level) - top_edge, floor_edge - max(test_level)
            )
            - 2 * PIXELS,
            "slot_and_perimeter_mm": [list(value) for value in manufactured],
        }
    return result


def proofs(geometry: Record, answers: dict[str, str], source: Record) -> list[str]:
    result = ["open ReversibleScreen"]
    for variant, label in answers.items():
        exact = geometry["worlds"][variant]["witness"]
        bounds = {name: tuple(span) for name, span in source[variant]["bounds"].items()}
        result.extend(
            option_certificates(f"{PREFIX}_{variant}", FIELDS, exact, bounds, label)
        )
    base = f"{PREFIX}_base_admits"
    witness = "(-650000)"
    result.extend(
        (
            theorem(
                f"{PREFIX}_base_both_endpoints_hidden",
                "∀ state, " + base + " state → "
                "(passes {state with stripHi := state.stripLo} .a ∧ "
                "passes {state with stripLo := state.stripHi} .a)",
                f"by\n  intro state evidence\n  simp [{base}, passes] at *\n  omega",
            ),
            theorem(
                f"{PREFIX}_base_interior_point_exposed",
                "∀ state, "
                + base
                + f" state → state.stripLo < {witness} ∧ {witness} < state.stripHi ∧ "
                f"¬ passes {{state with stripLo := {witness}, stripHi := {witness}}} .a",
                f"by\n  intro state evidence\n  simp [{base}, passes] at *\n  omega",
            ),
        )
    )
    return result


RECIPE = Recipe(
    query=QUERY,
    prefix=PREFIX,
    source=read,
    proofs=proofs,
    check_geometry=check_geometry,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
    multiple_select=True,
)

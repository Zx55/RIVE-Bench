"""Read the retained case and both aperture faces using calibrated RGB rulers."""

from fractions import Fraction
from itertools import product
from math import ceil, floor
from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import observations, point
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.archives.archived_case_042_upright_loaded_case_openings.layout import (
    BODY_INSET,
    CASE_CENTRES,
    JAMB_OFFSET,
    SILL_DATUM_OFFSET,
    THROATS,
)

Band = tuple[int, int]
PIXEL_RADIUS = 3


def axis(frame: Record, name: str, index: int) -> Fraction:
    return Fraction(str(point(frame, name)[index]))


def corners() -> tuple[int, int]:
    return (-PIXEL_RADIUS, PIXEL_RADIUS)


def extent(
    frame: Record, lower: str, upper: str, prefix: str, index: int, correction: int
) -> Band:
    tag = "x" if index == 0 else "z"
    p, q, a, b = (
        axis(frame, name, index)
        for name in (lower, upper, prefix + tag + "0", prefix + tag + "1")
    )
    if abs(b - a) <= 40:
        raise ValueError(
            "The common physical one-metre graduation is not independently readable."
        )
    measurements = [
        1000 * abs(q + dq - p - dp) / abs(b + db - a - da) + correction
        for dp, dq, da, db in product(corners(), repeat=4)
    ]
    return floor(min(measurements)), ceil(max(measurements))


def identify_loaded(frame: Record) -> str:
    centers = {
        name: (axis(frame, name + "ll", 0) + axis(frame, name + "ur", 0)) / 2
        for name in CASE_CENTRES
    }
    tag = axis(frame, "shoe", 0)
    fitted = set()
    for offset, left, right in product(corners(), repeat=3):
        shifted = {
            name: center + shift
            for (name, center), shift in zip(
                centers.items(), (left, right), strict=True
            )
        }
        fitted.add(min(shifted, key=lambda name: abs(tag + offset - shifted[name])))
    if len(fitted) != 1:
        raise ValueError(
            "The photo does not resolve which case the wheeled shoe holds."
        )
    return fitted.pop()


def nesting(frame: Record, letter: str) -> list[int]:
    pairs = (("fl", "rl", 0), ("rr", "fr", 0), ("ft", "rt", 1))
    margins = []
    for low, high, index in pairs:
        tag = "x" if index == 0 else "z"
        p, q, a, b = (
            axis(frame, name, index)
            for name in (
                letter + low,
                letter + high,
                "wall" + tag + "0",
                "wall" + tag + "1",
            )
        )
        signed = min(
            1000 * (q + dq - p - dp) / abs(b + db - a - da)
            for dp, dq, da, db in product(corners(), repeat=4)
        )
        measured = floor(signed - round(1000 * (JAMB_OFFSET["f"] - JAMB_OFFSET["r"])))
        if measured <= 0:
            raise ValueError(
                f"The rear opening is not distinctly nested at {letter}/{low}."
            )
        margins.append(measured)
    return margins


def subtract(available: Band, required: Band) -> Band:
    return available[0] - required[1], available[1] - required[0]


def source(root: Path, geometry: Record, world: Record) -> Record:
    result = {}
    for name, evidence in observations(root, geometry, world, 2).items():
        case, wall = evidence["1"], evidence["3"]
        fitted = identify_loaded(case)
        width, height = (
            extent(
                case, fitted + "ll", fitted + "ur", "kit", i, round(2000 * BODY_INSET)
            )
            for i in (0, 1)
        )
        measurements = {"case_width": width, "case_height": height}
        signed, nested = {}, {}
        for letter in THROATS:
            stem = letter.lower()
            nested[letter] = nesting(wall, letter)
            for key, face in (("f", "front"), ("r", "rear")):
                jamb = round(1000 * JAMB_OFFSET[key])
                w = extent(
                    wall, letter + key + "l", letter + key + "r", "wall", 0, -2 * jamb
                )
                h = extent(
                    wall,
                    "sill_datum",
                    letter + key + "t",
                    "wall",
                    1,
                    round(1000 * SILL_DATUM_OFFSET) - jamb,
                )
                measurements[letter + key + "w"] = w
                measurements[letter + key + "h"] = h
                signed[f"{stem}_{face}_width"] = subtract(w, width)
                signed[f"{stem}_{face}_height"] = subtract(h, height)
        expected = geometry["worlds"][name]["witness"]
        for key, (lo, hi) in measurements.items():
            if not lo <= expected[key] <= hi:
                raise ValueError(
                    f"The rendered {name}/{key} interval misses the physical body or aperture: {(lo, hi)}."
                )
        result[name] = {
            "visual": evidence,
            "measurement": {
                key: {"bounds_mm": list(bounds)} for key, bounds in measurements.items()
            },
            "clearance_bounds_mm": {
                key: list(bounds) for key, bounds in signed.items()
            },
            "nesting_guards_mm": nested,
            "mounted_shell": fitted,
        }
    return result

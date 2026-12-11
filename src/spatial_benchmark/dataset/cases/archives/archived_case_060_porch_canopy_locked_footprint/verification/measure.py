"""Register the camera pair using the same four fixed post centerlines."""

from fractions import Fraction
from itertools import product
from math import ceil, floor
from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import observations, point
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.archives.archived_case_060_porch_canopy_locked_footprint.layout import (
    AXES,
    FIELDS,
    MARK_INSET,
    NAMES,
    SIDES,
)

Band = tuple[int, int]
PERTURBATION = (-3, 3)


def axis(frame: Record, name: str, index: int) -> Fraction:
    return Fraction(str(point(frame, name)[index]))


def position(
    frame: Record, prefix: str, name: str, index: int, correction: int = 0
) -> Band:
    _, start, span, _ = AXES[index]
    p = axis(frame, name, index)
    a = axis(frame, prefix + "0", index)
    b = axis(frame, prefix + str(index + 1), index)
    if abs(b - a) < 45:
        raise ValueError(f"Cannot recover the porch coordinate axis {prefix}/{index}.")
    observed = [
        start + span * (p + dp - a - da) / (b + db - a - da) + correction
        for dp, da, db in product(PERTURBATION, repeat=3)
    ]
    return floor(min(observed)), ceil(max(observed))


def validate_register(frame: Record, prefix: str) -> None:
    for index, low, span, _ in AXES:
        cross = position(frame, prefix, prefix + "3", index)
        if not cross[0] <= low + span <= cross[1]:
            raise ValueError("The fourth fixed post disagrees with the common frame.")


def subtract(a: Band, b: Band) -> Band:
    return a[0] - b[1], a[1] - b[0]


def footprint(frame: Record, prefix: str, fixture: str) -> dict[str, Band]:
    return {
        side: position(
            frame,
            prefix,
            fixture + ("upper" if upper else "lower"),
            index,
            MARK_INSET if upper else -MARK_INSET,
        )
        for index in (0, 1)
        for upper, side in enumerate(SIDES[2 * index : 2 * index + 2])
    }


def clearance(measurement: dict[str, Band], letter: str) -> Record:
    def check(side: str) -> Band:
        mat = measurement[f"{letter}_{side}"]
        roof = measurement[f"roof_{side}"]
        return subtract(mat, roof) if side in ("left", "near") else subtract(roof, mat)

    guards = {side: check(side) for side in SIDES}
    return {
        "edges_mm": {side: list(v) for side, v in guards.items()},
        "minimum_mm": [
            min(v[0] for v in guards.values()),
            min(v[1] for v in guards.values()),
        ],
    }


def source(root: Path, geometry: Record, world: Record) -> Record:
    result = {}
    for name, evidence in observations(root, geometry, world, 2).items():
        canopy, ground = evidence["1"], evidence["3"]
        validate_register(canopy, "h")
        validate_register(ground, "g")
        active = position(canopy, "h", "lock", 0)
        if active[0] <= 0 <= active[1]:
            raise ValueError("Cannot distinguish the actual canopy locks.")
        expected = geometry["worlds"][name]["witness"]
        known_lock = (expected["roof_left"] + expected["roof_right"]) // 2
        if not active[0] <= known_lock <= active[1]:
            raise ValueError("Mounted lock disagrees with the physical canopy state.")
        measurement = {
            f"{part}_{side}": bounds
            for part in NAMES
            for side, bounds in footprint(
                canopy if part == "roof" else ground,
                "h" if part == "roof" else "g",
                part,
            ).items()
        }
        for item in FIELDS:
            lo, hi = measurement[item]
            if not lo <= expected[item] <= hi:
                raise ValueError(
                    f"{name}/{item}: extent {expected[item]} lies outside [{lo},{hi}] mm."
                )
        edges = {letter: clearance(measurement, letter) for letter in "ABCD"}
        result[name] = {
            "visual": evidence,
            "measurement": {
                item: {"bounds_mm": list(bounds)}
                for item, bounds in measurement.items()
            },
            "mounted_lock_x_mm": list(active),
            "edge_checks": edges,
            "margin_bounds_mm": {
                f"guard_{letter.lower()}": bounds["minimum_mm"]
                for letter, bounds in edges.items()
            },
        }
    return result

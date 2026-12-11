"""Read full slot edges and both possible support heights in the originals."""

from fractions import Fraction
from itertools import product
from math import ceil, floor
from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import observations, point
from spatial_benchmark.dataset.authoring.spec import Record

from ..layout import (
    CAL_POINTS,
    CAL_Z,
    LETTERS,
    RUNNER_INSET,
    RUNNER_WIDTH,
    SLOT_HALF_WIDTH,
    SLOT_OUTSET,
    SLOT_RUN,
    seated,
    slot_centres,
)

Band = tuple[int, int]
Read = tuple[Fraction, Fraction]
PERTURBATION = (-3, 3)


def coordinate(frame: Record, key: str, axis: int) -> Fraction:
    return Fraction(str(point(frame, key)[axis]))


def scaled(
    frame: Record,
    numerator: Read,
    labels: tuple[str, str],
    pitch: int,
) -> Band:
    start, end = (coordinate(frame, key, 1) for key in labels)
    lo, hi = numerator
    if abs(end - start) < 75:
        raise ValueError("A physical calibration ruler is not legible.")
    candidates = [
        pitch * (hi + dhi - lo - dlo) / (end + dend - start - dstart)
        for dhi, dlo, dend, dstart in product(PERTURBATION, repeat=4)
    ]
    return floor(min(candidates)), ceil(max(candidates))


def locate(
    frame: Record,
    name: str,
    markers: tuple[str, str],
    nominal: tuple[int, int],
    offset: int = 0,
) -> Band:
    p = coordinate(frame, name, 1)
    z0 = coordinate(frame, markers[0], 1)
    z1 = coordinate(frame, markers[1], 1)
    z, high = nominal
    candidates = [
        z + (high - z) * (p + dp - z0 - d0) / (z1 + d1 - z0 - d0) + offset
        for dp, d0, d1 in product(PERTURBATION, repeat=3)
    ]
    return floor(min(candidates)), ceil(max(candidates))


def difference(a: Band, b: Band) -> Band:
    return a[0] - b[1], a[1] - b[0]


def check_point(value: int | float, observed: Band) -> Band:
    if not observed[0] <= value <= observed[1]:
        raise ValueError(
            f"A physical edge at {value} mm misses its RGB bounds {observed}."
        )
    return observed


def rails(frame: Record, world: dict[str, int]) -> list[tuple[Band, Band]]:
    result = []
    for i in (0, 1):
        center = world[f"runner{i}"]
        lo = locate(frame, f"wheel{i}lo", ("ulow", "uhigh"), CAL_POINTS, -RUNNER_INSET)
        hi = locate(frame, f"wheel{i}hi", ("ulow", "uhigh"), CAL_POINTS, RUNNER_INSET)
        result.append(
            (
                check_point(center - RUNNER_WIDTH / 2, lo),
                check_point(center + RUNNER_WIDTH / 2, hi),
            )
        )
    return result


def cutouts(
    frame: Record, letter: str, side: int, world: dict[str, int]
) -> list[tuple[Band, Band]]:
    result = []
    for i, center in enumerate(slot_centres(world, letter, side)):
        name = f"{letter}{side:+d}{i}"
        lo = locate(frame, name + "lo", ("slow", "shigh"), CAL_POINTS, SLOT_OUTSET)
        hi = locate(frame, name + "hi", ("slow", "shigh"), CAL_POINTS, -SLOT_OUTSET)
        result.append(
            (
                check_point(center - SLOT_HALF_WIDTH, lo),
                check_point(center + SLOT_HALF_WIDTH, hi),
            )
        )
    return result


def pad_land(runner: tuple[Band, Band], slots: list[tuple[Band, Band]]) -> int:
    low, high = runner[0][1], runner[1][0]
    open_voids = [(lo[0], hi[1]) for lo, hi in slots]
    guaranteed_pads = zip(
        [-SLOT_RUN] + [hi for _, hi in open_voids],
        [lo for lo, _ in open_voids] + [SLOT_RUN],
        strict=True,
    )
    return max(min(high, b) - max(low, a) for a, b in guaranteed_pads)


def seating(
    frame: Record, runners: list[tuple[Band, Band]], world: dict[str, int], letter: str
) -> Record:
    clearance, lands = [], []
    for side in (-1, 1):
        slots = cutouts(frame, letter, side, world)
        for runner, slot in zip(runners, slots, strict=True):
            lo = difference(runner[0], slot[0])
            hi = difference(slot[1], runner[1])
            clearance.append([min(lo[0], hi[0]), min(lo[1], hi[1])])
            lands.append(pad_land(runner, slots))
    seat_down = min(span[0] for span in clearance) > 0
    holds = min(lands) > 0 and any(span[1] < 0 for span in clearance)
    if seat_down == holds or seat_down != seated(world, letter):
        raise ValueError(
            f"The photographed channels do not resolve the support for {letter}: {clearance}, {lands}."
        )
    return {
        "seat_down": seat_down,
        "slot_clearance_mm": clearance,
        "upper_contact_lands_mm": lands,
    }


def source(root: Path, geometry: Record, world: Record) -> Record:
    result = {}
    for key, frames in observations(root, geometry, world, 3).items():
        exact = geometry["worlds"][key]["witness"]
        carrier, rack, side = (frames[v] for v in ("1", "3", "4"))
        tips = rails(carrier, exact)
        vertical_markers = ("zlo", "zhi")
        pitch = CAL_Z[1] - CAL_Z[0]
        height = check_point(
            exact["carrier"],
            scaled(
                side,
                (coordinate(side, "cbase", 1), coordinate(side, "ctop", 1)),
                vertical_markers,
                pitch,
            ),
        )
        ledge = check_point(
            exact["ledge"], locate(side, "ledge", vertical_markers, CAL_Z)
        )
        certificates = {}
        for letter in LETTERS:
            checks = seating(rack, tips, exact, letter)
            heights = {
                level: check_point(
                    exact[letter + level],
                    locate(side, letter + level, vertical_markers, CAL_Z),
                )
                for level in ("rim", "lower")
            }
            fit = heights["lower" if checks["seat_down"] else "rim"]
            signed = [fit[0] + height[0] - ledge[1], fit[1] + height[1] - ledge[0]]
            certificates[letter] = checks | {
                "both_levels_mm": {key: list(band) for key, band in heights.items()},
                "selected_level_mm": list(fit),
                "ledge_clearance_mm": signed,
            }
        result[key] = {
            "visual": frames,
            "carrier_height_mm": list(height),
            "ledge_height_mm": list(ledge),
            "seating": certificates,
            "margin_bounds_mm": {
                f"guard_{c.lower()}": v["ledge_clearance_mm"]
                for c, v in certificates.items()
            },
        }
    return result

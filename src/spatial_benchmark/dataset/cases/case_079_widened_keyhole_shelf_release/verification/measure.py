"""Measure rim centres and reduce their uncertainty to signed clearances."""

from fractions import Fraction
from itertools import product
from math import ceil, floor
from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import observations, point
from spatial_benchmark.dataset.authoring.spec import Record

from ..layout import (
    BAND_NAMES,
    HEAD,
    HOLE,
    HOLE_OUTSET,
    INNER,
    LETTERS,
    NECK,
    NECK_OUTSET,
    OUTER,
    RIM_INSET,
    RULER_HEIGHT,
    RULER_WIDTH,
    SHANK_CERT,
    SIDES,
    SLIDE_HOLE_CERT,
    WALL_STOPS,
)

Band = tuple[int, int]
PERTURBATION = (-3, 3)


def axis(frame: Record, name: str, i: int) -> Fraction:
    return Fraction(str(point(frame, name)[i]))


def measure(
    frame: Record,
    low: Fraction,
    high: Fraction,
    side: str,
    index: int,
    *,
    factor: Fraction = Fraction(1),
    offset: int = 0,
) -> Band:
    tag = "x" if index == 0 else "z"
    a, b = (axis(frame, f"{side}{tag}{n}", index) for n in (0, 1))
    if abs(b - a) < 40:
        raise ValueError("The installed ruler span is not visually resolved.")
    scale = RULER_WIDTH if index == 0 else RULER_HEIGHT
    values = [
        scale * (high + dq - low - dp) / (b + db - a - da) * factor + offset
        for dp, dq, da, db in product(PERTURBATION, repeat=4)
    ]
    return floor(min(values)), ceil(max(values))


def read_bracket(frame: Record, side: str, letter: str) -> tuple[Band, dict[str, Band]]:
    tag = letter + side[0]
    pts = {
        group: tuple(f"{tag}_{group}_{end}" for end in ("minus", "plus"))
        for group in BAND_NAMES
    }

    def center(group: str) -> Fraction:
        return sum(axis(frame, name, 0) for name in pts[group]) / 2

    offset = measure(frame, center("hole"), center("head"), side, 0)
    hardware = {
        group: measure(
            frame,
            *(axis(frame, name, 1) for name in pts[group]),
            side,
            1,
            factor=Fraction(1, 2),
            offset=correction,
        )
        for group, correction in zip(
            BAND_NAMES, (RIM_INSET, -HOLE_OUTSET, -NECK_OUTSET), strict=True
        )
    }
    return offset, hardware


def checked_sizes(bracket: dict[str, Band]) -> None:
    h0, h1 = bracket["head"]
    o0, o1 = bracket["hole"]
    n0, n1 = bracket["neck"]
    slice_at = Fraction(37, 2)
    if (
        not (SHANK_CERT < n0 <= NECK <= n1 < slice_at)
        or not h0 <= HEAD <= h1
        or not o0 <= HOLE <= o1
        or o0 <= h1 + INNER
        or o0 < SHANK_CERT + SLIDE_HOLE_CERT
        or slice_at**2 + 4**2 >= h0**2
        or o1**2 >= slice_at**2 + 67**2
    ):
        raise ValueError(f"The photographed radii do not certify the plate: {bracket}")


def robust(left: Band, right: Band, *, fits: bool) -> Record:
    if fits:
        lo = max(0, left[1] - INNER, right[1] - INNER)
        hi = min(WALL_STOPS, left[0] + INNER, right[0] + INNER)
        if lo >= hi:
            raise ValueError(
                f"The selected common release window vanished: {left}, {right}."
            )
        return {"window_mm": [lo, hi], "shift_mm": (lo + hi) // 2}
    gap = max(right[0] - left[1], left[0] - right[1]) - 2 * OUTER
    if gap <= 0:
        raise ValueError(f"The wider excluded windows overlap: {left}, {right}.")
    return {"disjoint_gap_mm": gap}


def source(root: Path, geometry: Record, world: Record) -> Record:
    result = {}
    for variant, evidence in observations(root, geometry, world, 2).items():
        expected = geometry["worlds"][variant]
        bands, sizes = {}, {}
        for letter in LETTERS:
            bands[letter], sizes[letter] = {}, {}
            for side, view in zip(SIDES, ("1", "3"), strict=True):
                offset, fixture = read_bracket(evidence[view], side, letter)
                checked_sizes(fixture)
                if not offset[0] <= expected["witness"][letter + side] <= offset[1]:
                    raise ValueError(
                        f"The installed {variant}/{letter}/{side} lies outside {offset}."
                    )
                bands[letter][side] = list(offset)
                sizes[letter][side] = {k: list(pair) for k, pair in fixture.items()}
        result[variant] = {
            "visual": evidence,
            "bands_mm": bands,
            "hardware_mm": sizes,
            "selected_and_disjoint_mm": {
                letter: robust(
                    *bands[letter].values(), fits=letter in expected["answer"]
                )
                for letter in LETTERS
            },
        }
    return result

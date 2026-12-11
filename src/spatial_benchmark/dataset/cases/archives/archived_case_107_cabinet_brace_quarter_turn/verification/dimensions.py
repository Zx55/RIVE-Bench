"""Bind the cabinet's diagonal clearance to native box and brace evidence."""

from collections.abc import Callable
from fractions import Fraction
from itertools import product
from math import ceil, floor
from pathlib import Path

from PIL import Image

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.service_scene import point
from spatial_benchmark.dataset.packets.originals import original_images

RGB = tuple[int, int, int]
Interval = tuple[int, int]
FEATURE_ERROR_PX = 3
TICK_UNCERTAINTY_PX = 1
UNITS = 1000

BOXES = {
    "A": ((130, 240), (22, 236), lambda r, g, b: b - r > 60 and b - g > 25),
    "B": ((360, 210), (236, 536), lambda r, g, b: r - b > 65 and r - g > 25),
    "C": ((695, 302), (536, 890), lambda r, g, b: g - r > 50 and g - b > 23),
    "D": ((950, 253), (890, 1030), lambda r, g, b: r - g > 45 and r - b > 40),
}


def extent(
    samples: range, read: Callable[[int], RGB], member: Callable[[int, int, int], bool]
) -> Interval:
    stripe = [p for p in samples if member(*read(p))]
    if not stripe or stripe[0] <= samples.start or stripe[-1] == samples.stop - 1:
        raise ValueError(
            "A complete specimen edge must be inside the photographed strip."
        )
    return stripe[0], stripe[-1]


def measured_half_span(edge: Interval, pitch_distance: Fraction) -> Interval:
    span = edge[1] - edge[0]
    # The near and far ruler marks are separated by sixteen regular pitches.
    nominal_steps = 16
    ruler_uncertainty = 2 * TICK_UNCERTAINTY_PX
    lower = Fraction((span - 2 * FEATURE_ERROR_PX) * nominal_steps, 2) / (
        pitch_distance + ruler_uncertainty
    )
    upper = Fraction((span + 2 * FEATURE_ERROR_PX) * nominal_steps, 2) / (
        pitch_distance - ruler_uncertainty
    )
    return floor(UNITS * lower), ceil(UNITS * upper)


def brace_bounds(evidence: Record) -> Interval:
    zero, end, brace = (
        Fraction(point(evidence, name)[0]) for name in ("zero", "ref", "brace")
    )
    # A single perturbed zero is used for both measured spans.
    offsets = (-FEATURE_ERROR_PX, FEATURE_ERROR_PX)
    limits = [
        UNITS * 12 * (brace + b - zero - z) / (end + e - zero - z)
        for z, e, b in product(offsets, repeat=3)
    ]
    return floor(min(limits)), ceil(max(limits))


def tick_present(
    image: Image.Image, center: tuple[int, int], *, horizontal: bool
) -> bool:
    x, y = center
    if horizontal:
        return any(
            2 * sum(image.getpixel((x, y + pad))) + 50
            < sum(image.getpixel((x - 2, y + pad)))
            + sum(image.getpixel((x + 2, y + pad)))
            for pad in (-1, 0, 1)
        )
    return any(
        sum(image.getpixel((x, y + pad))) > sum(image.getpixel((x, y + pad - 3))) + 60
        for pad in (-1, 0, 1)
    )


def bounds(root: Path, variant: str, evidence: Record) -> Record:
    photos = {row["view"]: row for row in original_images(root)[variant]}
    with Image.open(root / photos[1]["path"]) as source:
        image = source.convert("RGB")
    if image.size != (1120, 425):
        raise ValueError("Re-register the ruler in the specimen photograph.")
    width_marks = ((256, 343), (503, 343))
    height_marks = ((240, 80), (240, 326))
    if not all(tick_present(image, p, horizontal=True) for p in width_marks):
        raise ValueError("The specimen width reference ticks are unresolved.")
    if not all(tick_present(image, p, horizontal=False) for p in height_marks):
        raise ValueError("The specimen height reference ticks are unresolved.")

    widths = Fraction(width_marks[1][0] - width_marks[0][0])
    heights = Fraction(height_marks[1][1] - height_marks[0][1])
    result = {}
    for letter, ((x, y), (left, right), member) in BOXES.items():
        width = extent(range(left, right), lambda u: image.getpixel((u, y)), member)
        height = extent(range(25, 352), lambda v: image.getpixel((x, v)), member)
        result[letter] = {
            "width_edge_px": list(width),
            "height_edge_px": list(height),
            "a": list(measured_half_span(width, widths)),
            "b": list(measured_half_span(height, heights)),
        }
    return {
        "units_per_tick": UNITS,
        "sha256": photos[1]["sha256"],
        "width_reference_px": [list(mark) for mark in width_marks],
        "height_reference_px": [list(mark) for mark in height_marks],
        "specimens": result,
        "brace": list(brace_bounds(evidence["visual"]["2"])),
    }

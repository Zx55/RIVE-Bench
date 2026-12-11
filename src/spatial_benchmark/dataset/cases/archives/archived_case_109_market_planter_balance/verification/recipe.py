"""Read the urn and all sixteen floor contacts in their calibrated frames."""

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
from spatial_benchmark.verification.recipe import Recipe

from ..layout import FIELDS, FRAME_X, FRAME_Y, OPTIONS, QUERY

PREFIX = "market_urn"
PIXEL_RADIUS = 2.0


def band(shot: Record, prefix: str, name: str, axis: int) -> BoundedReading:
    frame = (FRAME_X, FRAME_Y)[axis]
    endpoint = ("se", "nw")[axis]
    first = point(shot, prefix + "sw")[axis]
    last = point(shot, prefix + endpoint)[axis]
    measured = point(shot, name)[axis]
    low, high = signed_interval(
        measured, first, last, round(1000 * (frame[1] - frame[0])), PIXEL_RADIUS
    )
    start = round(1000 * frame[0])
    return (start + floor(low), start + ceil(high))


def combined(readings: list[BoundedReading]) -> BoundedReading:
    return (min(lo for lo, _ in readings), max(hi for _, hi in readings))


def read(root: Path, geometry: Record, world: Record) -> Record:
    result = {}
    for variant, images in observations(root, geometry, world, 2).items():
        layout, supports = images["1"], images["3"]
        values = {
            "loadX": band(layout, "tray", "urn", 0),
            "loadY": band(layout, "tray", "urn", 1),
        }
        fronts = []
        rears = []
        for letter in OPTIONS:
            left = [band(supports, letter, letter + "l" + side, 0) for side in "fb"]
            right = [band(supports, letter, letter + "r" + side, 0) for side in "fb"]
            values[f"left{letter}"] = combined(left)
            values[f"right{letter}"] = combined(right)
            fronts.extend(
                band(supports, letter, letter + side + "f", 1) for side in "lr"
            )
            rears.extend(
                band(supports, letter, letter + side + "b", 1) for side in "lr"
            )
        values["front"] = combined(fronts)
        values["rear"] = combined(rears)
        result[variant] = {
            "bounds": {key: list(value) for key, value in values.items()},
            "images": images,
            "read_tolerance_px": PIXEL_RADIUS,
            "frame_size_mm": [2380, 1160],
        }
    return result


def proofs(geometry: Record, answers: dict[str, str], source: Record) -> list[str]:
    statements = ["open MarketUrn"]
    for variant, label in answers.items():
        exact = geometry["worlds"][variant]["witness"]
        bounds = {key: tuple(value) for key, value in source[variant]["bounds"].items()}
        statements.extend(
            option_certificates(f"{PREFIX}_{variant}", FIELDS, exact, bounds, label)
        )
    return statements


RECIPE = Recipe(
    query=QUERY,
    prefix=PREFIX,
    source=read,
    proofs=proofs,
    check_geometry=check_geometry,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
)

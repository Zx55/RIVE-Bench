"""Read the calibration exposure and register the two exterior lamp surveys."""

import math
from fractions import Fraction
from pathlib import Path

import numpy as np
from PIL import Image

from spatial_benchmark.dataset.artifacts import read_json, sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.packets.originals import image_path, original_images

from ..layout import CORE, camera_setup


def rgb(path: Path) -> np.ndarray:
    with Image.open(path) as image:
        return np.array(image.convert("RGB"), dtype=np.float64)


def patch(
    frame: np.ndarray, point: tuple[float, float] | list[float], radius: int = 2
) -> np.ndarray:
    x, y = map(round, point)
    return frame[y - radius : y + radius + 1, x - radius : x + radius + 1].mean(
        axis=(0, 1)
    )


def rail_colors(frame: np.ndarray, metadata: Record) -> tuple[float, float]:
    low, high = metadata["rail_centers"]
    lx, ly = low["pixel"]
    rx, ry = high["pixel"]
    ra, ga, ba = patch(frame, (lx, ly))
    rb, gb, bb = patch(frame, (rx, ry))
    if not (
        low["in_frame"]
        and high["in_frame"]
        and abs(ly - ry) < 0.1
        and lx < rx
        and ga > ra + 23
        and ba > ra + 23
        and rb > gb + 19
        and gb > bb + 10
    ):
        raise ValueError(
            "The turquoise and copper datum rails do not match the source pixels."
        )
    return lx, rx


def green(sample: np.ndarray) -> bool:
    r, g, b = sample
    return bool(g > r + 45 and g > b + 28)


def read_screen(frame: np.ndarray, metadata: Record, nominal: Record) -> float:
    low_rail, high_rail = rail_colors(frame, metadata)
    middle = (low_rail + high_rail) / 2
    eye, _, vertical_fov, _, height = camera_setup(1)
    # The screen plane is normal to the almost level camera direction.
    pixel_scale = height / (
        2 * math.tan(math.radians(vertical_fov / 2)) * abs(-2.402 - eye[1])
    )
    x, y = map(round, metadata["spot"]["pixel"])
    crop = frame[y - 13 : y + 14, x - 13 : x + 14]
    amber = (
        (crop[:, :, 0] > 212)
        & (crop[:, :, 1] > 205)
        & (crop[:, :, 0] - crop[:, :, 2] > 16)
    )
    rows, cols = np.where(amber)
    if (
        len(rows) < 90
        or abs(float(rows.mean()) - 13) > 1.7
        or abs(float(cols.mean()) - 13) > 1.7
    ):
        raise ValueError(
            "The lone amber exposure does not have a readable centered footprint."
        )
    measured_x = 1000 * (x + float(cols.mean()) - 13 - middle) / pixel_scale
    if abs(measured_x - nominal["spot_mm"]) > 12:
        raise ValueError(
            "The registered amber spot exceeds the 12 mm coordinate envelope."
        )
    for (x_edge, y_edge), direction in zip(
        metadata["inside_edges"], (-1, 1), strict=True
    ):
        if not green(patch(frame, (x_edge + 4 * direction, y_edge), 0)) or green(
            patch(frame, (x_edge - 4 * direction, y_edge), 0)
        ):
            raise ValueError(
                "The inner edge of a green strip is not a readable band boundary."
            )
    return round(measured_x, 3)


def opaque_lamp_color(sample: np.ndarray, letter: str) -> bool:
    r, g, b = sample
    return bool(
        {
            "A": g > r + 39 and b > r + 42,
            "B": r > g + 30 and g > b + 12,
            "C": b > r + 53 and b > g + 40,
            "D": r > g + 29 and b > g + 27,
            "test": r > g + 35 and g > b + 42,
        }[letter]
    )


def read_lamp(
    frame: np.ndarray, record: Record, letter: str, datum: tuple[float, float, float]
) -> Record:
    x, y = record["pixel"]
    x0, y0, pixels_per_m = datum
    radius = 0.16 * pixels_per_m
    rim = [patch(frame, (x - radius, y)), patch(frame, (x + radius, y))]
    if not record["in_frame"] or not all(
        opaque_lamp_color(mark, letter) for mark in rim
    ):
        raise ValueError(
            f"The two sides of the {letter} lamp housing do not enclose its shown center."
        )
    return {
        "x_mm": round(1000 * (x - x0) / pixels_per_m),
        "depth_mm": round(1000 * (y0 - y) / pixels_per_m),
    }


def chart(frame: np.ndarray, metadata: Record) -> tuple[float, float, float]:
    a, b = rail_colors(frame, metadata)
    pixels_per_m = (b - a) / 4.2
    if (
        abs((pixels_per_m * camera_setup(metadata["role"])[2]) / frame.shape[0] - 1)
        > 0.0001
    ):
        raise ValueError("The matched rails use a different paving scale.")
    x, y = metadata["wall_datum"]
    if abs(x - (a + b) / 2) > 0.1:
        raise ValueError("The front wall axis and frame rail midline disagree.")
    return x, y, pixels_per_m


def annotations(path: Path) -> Record:
    return {
        "inputs_sha256": sha(path.read_bytes()),
        "screen": "The visible colored frame uprights register the screen's left/right orientation to the exterior. Record the amber centroid and the inner edge of each long green strip.",
        "test_lamp": "The fixed amber lamp is centered on the square bolted pedestal under the roof. The other amber housing is on a wooden wheeled cart.",
        "yard": "The front roof edge is directly above the front wall plane. Measure the fixed lamp centers against this edge and the rail span using the common one meter paving grid.",
        "tolerance": "The marked heights and grid define the ideal plan datum and source depths. The proof allows a 12 mm envelope in the horizontal spot, lamp and green strip readings.",
    }


def source(root: Path, layout: Record, native: Record) -> Record:
    expected = annotations(root / "inputs.json")
    if expected != read_json(root / "observations.json"):
        raise ValueError(
            "Bind the calibrated screen and court marks to the selected originals."
        )
    observed = {(row["variant"], row["view"]): row for row in native["captures"]}
    variants = {}
    for variant, originals in original_images(root).items():
        if tuple(row["view"] for row in originals) != CORE:
            raise ValueError(
                "Retain the screen exposure, test lamp and yard in core order."
            )
        frames = {row["view"]: rgb(image_path(root, row["path"])) for row in originals}
        nom = layout["states"][variant]
        screen, below, yard = (observed[variant, role] for role in CORE)
        spot = read_screen(frames[1], screen, nom)
        exterior = chart(frames[2], below)
        mid = chart(frames[3], yard)
        calibration = read_lamp(frames[2], below["fixed_amber"], "test", exterior)
        lights = {
            label: read_lamp(frames[3], ray, label, mid)
            for label, ray in yard["targets"].items()
        }
        if calibration != nom["amber"] or lights != nom["lamps"]:
            raise ValueError(
                "The optically marked exterior locations differ from the fixed lamp plan."
            )
        calibration_hit = Fraction(
            calibration["depth_mm"] * nom["spot_mm"]
            + layout["screen_depth_mm"] * calibration["x_mm"],
            calibration["depth_mm"] + layout["screen_depth_mm"],
        )
        if calibration_hit.denominator != 1:
            raise ValueError(
                "The registered amber line does not intersect the marked wall at a unique millimeter."
            )
        variants[variant] = {
            "amber": calibration,
            "lamps": lights,
            "spot_mm": nom["spot_mm"],
            "spot_centroid_mm": spot,
            "aperture_mm": int(calibration_hit),
            "band_mm": layout["band_mm"],
        }
    return {"annotations": expected, "variants": variants}

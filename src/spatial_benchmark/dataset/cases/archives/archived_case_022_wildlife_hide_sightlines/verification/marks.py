"""Read target, fastener, rail, post and aperture boundaries from native pixels."""

from collections.abc import Sequence
from pathlib import Path
from typing import TypeAlias

import numpy as np
from PIL import Image
from scipy.ndimage import find_objects, label

from spatial_benchmark.dataset.authoring.spec import Record

Point: TypeAlias = tuple[int, int]
RGB: TypeAlias = tuple[float, float, float]

COLORS = {
    "bead": (0.92, 0.275, 0.033),
    "amber": (0.76, 0.43, 0.075),
    "teal": (0.084, 0.48, 0.46),
    "mark": (0.89, 0.883, 0.775),
    "brass": (0.81, 0.49, 0.10),
}


def srgb(rgb: RGB) -> np.ndarray:
    return np.array(
        [
            round(
                255 * (12.92 * c if c < 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055)
            )
            for c in rgb
        ],
        dtype=np.int16,
    )


def locate_color(
    array: np.ndarray,
    guide: Sequence[float],
    color: str,
    limit: int,
    tolerance: int = 18,
) -> Point:
    cx, cy = (round(p) for p in guide)
    x0, x1 = max(0, cx - limit), min(array.shape[1], cx + limit + 1)
    y0, y1 = max(0, cy - limit), min(array.shape[0], cy + limit + 1)
    pix = array[y0:y1, x0:x1]
    expected = srgb(COLORS[color])
    indices, _ = label(np.all(np.abs(pix - expected) <= tolerance, axis=2))
    blobs = []
    for key, limits in enumerate(find_objects(indices), 1):
        by, bx = limits
        mass = int(np.count_nonzero(indices[by, bx] == key))
        if mass >= 6:
            blobs.append((mass, bx, by))
    if not blobs:
        raise ValueError(f"No readable {color} feature in search window at {guide}.")
    _, bx, by = max(blobs, key=lambda entity: entity[0])
    return round(x0 + (bx.start + bx.stop) / 2), round(y0 + (by.start + by.stop) / 2)


def level_stripe(array: np.ndarray, guide: Sequence[float]) -> Point:
    x, y = (round(v) for v in guide)
    start, end = max(y - 30, 0), min(y + 12, array.shape[0])
    rows = array[start:end, x - 95 : x + 96]
    match = np.all(np.abs(rows - srgb(COLORS["mark"])) <= 18, axis=2)
    bright = np.where((match.sum(axis=1) > 0.78 * rows.shape[1]))[0]
    if not len(bright):
        raise ValueError("The shared level strip is missing.")
    return x, start + int(bright[-1]) + 1


def edge_pick(
    rgb: np.ndarray,
    guess: float,
    chord: slice,
    horizontal: bool,
    allowance: int,
    inward: int = 0,
) -> int:
    arr = rgb if horizontal else rgb.transpose((1, 0, 2))
    c = round(guess)
    row_lo, row_hi = c - allowance - 3, c + allowance + 3
    tile = arr[row_lo:row_hi, chord].astype(np.float64)
    # Independent pixel measurement. The rough search box tells where to look,
    # while the strongest actual color transition establishes the edge.
    profile = np.median(tile, axis=1)
    changes = np.linalg.norm(profile[2:] - profile[:-2], axis=1)
    peak = float(changes.max())
    if peak < 7:
        raise ValueError(
            f"Too little local contrast to measure the timber boundary near pixel {guess}."
        )
    if inward:
        # The attached high-contrast lip strip has two edges. In the survey
        # its edge facing the opening coincides with the actual timber contour.
        peaks = np.flatnonzero(changes >= max(7, 0.32 * peak))
        end = int(peaks[-1]) if inward > 0 else int(peaks[0])
        active = changes[max(0, end - 2) : min(end + 3, len(changes))]
        i = max(0, end - 2) + int(np.argmax(active))
    else:
        i = int(np.argmax(changes))
    return row_lo + 1 + i


def native_marks(path: Path, role: int, guide: Record) -> dict[str, Point]:
    with Image.open(path) as im:
        array = np.asarray(im.convert("RGB"), dtype=np.int16)
    result = {}
    for key, rec in guide.items():
        x, y = rec["xy_px"]
        if key == "target":
            if role != 3:
                result[key] = locate_color(array, (x, y), "bead", 66, 10)
        elif key == "deck":
            if role <= 2:
                result[key] = level_stripe(array, (x, y))
        elif key.startswith("frame."):
            result[key] = locate_color(
                array,
                (x, y),
                "amber" if key.endswith(".left") else "teal",
                62 if role < 3 else 29,
            )
        elif key.startswith("datum."):
            result[key] = locate_color(array, (x, y), "mark", 37)
        elif key.startswith("station."):
            result[key] = locate_color(
                array, (x, y), "mark" if role == 4 else "brass", 22 if role == 4 else 47
            )
        elif key.startswith("face."):
            chord = slice(round(x) - 105, round(x) + 106)
            result[key] = round(x), edge_pick(array, y, chord, True, 8)
        else:
            edge, side = key.split(".")
            a, c = guide[f"{edge}.lower_left"]["xy_px"]
            b, d = guide[f"{edge}.upper_right"]["xy_px"]
            midx, midy = round((a + b) / 2), round((c + d) / 2)
            y_window = slice(midx - 68, midx + 69)
            x_window = slice(midy - 36, midy + 37)
            result[key] = (
                edge_pick(
                    array,
                    x,
                    x_window,
                    False,
                    10,
                    (1 if side == "lower_left" else -1) if edge == "near" else 0,
                ),
                edge_pick(
                    array,
                    y,
                    y_window,
                    True,
                    10,
                    (-1 if side == "lower_left" else 1) if edge == "near" else 0,
                ),
            )
    return result

"""Bind the reflected tip, actual tether, and four shop sign lower edges."""

from math import ceil, floor
from pathlib import Path

import numpy as np
from PIL import Image

from spatial_benchmark.dataset.artifacts import read_json, sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.packets.originals import image_path, original_images

from ..layout import CORE

REFLECTED_BANDS = {
    "near": ([(356, 414), (359, 323)], [3530, 4050]),
    "far": ([(748, 369), (747, 319)], [4650, 5050]),
}
SIGN_PATCHES = {
    "A": (773, 144, 871, 227),
    "B": (479, 176, 579, 266),
    "C": (185, 276, 283, 367),
    "D": (1065, 20, 1167, 118),
}
TETHER_PATCHES = {
    "near": (118, 355, 169, 590),
    "far": (881, 355, 936, 590),
}


def rgb(path: Path) -> np.ndarray:
    with Image.open(path) as photo:
        return np.array(photo.convert("RGB"), dtype=np.int16)


def reds(picture: np.ndarray) -> np.ndarray:
    r, g, b = picture.transpose(2, 0, 1)
    return (r > 92) & (r > g * 1.70) & (r > b * 1.75)


def crop(picture: np.ndarray, area: tuple[int, int, int, int]) -> np.ndarray:
    left, top, right, bottom = area
    return picture[top:bottom, left:right]


def reflected_tip(picture: np.ndarray) -> int:
    area = (501, 302, 619, 402)
    selected = np.where(reds(crop(picture, area)))[0]
    if len(selected) < 220:
        raise ValueError("No visible pointed red pennant in the finite glass pane.")
    return int(selected.max()) + area[1]


def choose_post(picture: np.ndarray) -> str:
    counts = {
        side: int(np.count_nonzero(reds(crop(picture, area))))
        for side, area in TETHER_PATCHES.items()
    }
    candidates = [side for side, count in counts.items() if count > 200]
    if len(candidates) != 1:
        raise ValueError("The tether evidence cannot be attached to a unique post.")
    return candidates[0]


def detect_channel(rgb: np.ndarray, shade: str) -> np.ndarray:
    red, green, blue = rgb.transpose(2, 0, 1)
    if shade == "blue":
        return (blue > red + 30) & (blue > green + 21)
    if shade == "yellow":
        return (red > green + 18) & (green > blue + 48)
    if shade == "green":
        return (green > red + 36) & (blue > red + 16)
    return (red > green + 44) & (red > blue + 60)


def datum_center(picture: np.ndarray, section: tuple[int, int], bluish: bool) -> float:
    top, bottom = section
    segment = picture[top:bottom, 65:107]
    red, green, blue = segment.transpose(2, 0, 1)
    if bluish:
        evidence = (blue > red + 30) & (green > red + 19)
    else:
        evidence = (green > red + 9) & (green > blue + 14)
    selected = np.flatnonzero(evidence.sum(axis=1) > 27)
    if len(selected) < 3:
        raise ValueError("A common painted calibration band is not legible.")
    return float(np.median(selected)) + top


def sign_bands(picture: np.ndarray, capture: Record) -> dict[str, list[int]]:
    low = datum_center(picture, (334, 357), False)
    high = datum_center(picture, (122, 146), True)
    scale = (low - high) / (5050 - 3530)
    bounds = {}
    for option, shade in zip(
        "ABCD", ("blue", "yellow", "green", "orange"), strict=True
    ):
        area = SIGN_PATCHES[option]
        rows, _ = np.where(detect_channel(crop(picture, area), shade))
        if len(rows) < 2000:
            raise ValueError(f"Sign {option} has no complete visible lower edge.")
        edge = area[1] + int(rows.max()) + 1
        if abs(edge - capture["sign_edges"][option][1]) > 5:
            raise ValueError(
                f"Sign {option}'s photographed edge is inconsistent with the render."
            )
        height = 3530 + (low - edge) / scale
        bounds[option] = [floor(height - 38), ceil(height + 38)]
    return bounds


def tip_band_check(
    picture: np.ndarray,
    reflected_row: int,
    view: Record,
) -> dict[str, list[int]]:
    observed = {}
    if abs(reflected_row - view["reflected_tip_pixel"][1]) > 5:
        raise ValueError("The visible tip leaves its reflected camera projection.")
    for side, (marks, heights) in REFLECTED_BANDS.items():
        near_marker = 0 if side == "near" else 2
        bands = view["reflected_bands"][side][near_marker : near_marker + 2]
        low, high = [expected[1] for expected in marks]
        if not high + 8 < reflected_row < low - 8:
            raise ValueError(
                f"The visible red tip leaves the {side} support's height band."
            )
        colors = ("green", "ochre") if side == "near" else ("cream", "blue")
        for (x, y), mark, color in zip(marks, bands, colors, strict=True):
            if (
                abs(x - mark["native"][0]) > 5
                or abs(y - mark["native"][1]) > 5
                or not mark["last_hit"]
                or not mark["last_hit"].lower().startswith(side)
            ):
                raise ValueError("A painted reference band is hidden by the fascia.")
            patch = picture[y - 7 : y + 7, x - 19 : x + 19]
            red, green, blue = patch.mean(axis=(0, 1))
            readable = {
                "green": green > red + 9 and green > blue + 10,
                "ochre": red > green and green > blue + 18,
                "cream": min(red, green) > 90 and green > blue + 12,
                "blue": blue > red + 22 and green > red + 12,
            }
            if not readable[color]:
                raise ValueError(f"The marked reflected {color} band is unreadable.")
        observed[side] = heights
    return observed


def source(root: Path, layout: Record, world: Record) -> Record:
    markings = read_json(root / "observations.json")
    if markings["sha256"] != sha((root / "inputs.json").read_bytes()):
        raise ValueError(
            "The elevation and reflected marks need the selected RGB hashes."
        )
    captures = {(row["variant"], row["view"]): row for row in world["captures"]}
    result = {}
    for variant, selected in original_images(root).items():
        if [row["view"] for row in selected] != list(CORE):
            raise ValueError(
                "Require the glass, tether and direct signs in source order."
            )
        photos = {
            entry["view"]: rgb(image_path(root, entry["path"])) for entry in selected
        }
        tip_row = reflected_tip(photos[1])
        tip_bands = tip_band_check(photos[1], tip_row, captures[variant, 1])
        side = choose_post(photos[2])
        heights = sign_bands(photos[3], captures[variant, 3])
        current = layout["states"][variant]
        if (
            current["pole"] != side
            or not tip_bands[side][0] <= current["tip_mm"] <= tip_bands[side][1]
            or any(
                not lo <= current["sign_bottoms_mm"][label] <= hi
                for label, (lo, hi) in heights.items()
            )
        ):
            raise ValueError(
                "The evaluated post and sign edges are outside the source bands."
            )
        active_tip = tip_bands[side]
        allowed = [label for label, span in heights.items() if span[1] < active_tip[0]]
        rejected = [label for label, span in heights.items() if span[0] > active_tip[1]]
        if len(allowed) + len(rejected) != 4:
            raise ValueError(
                "A source sign lower edge could straddle the inferred tip."
            )
        best = max(allowed, key=lambda label: heights[label][0])
        if any(
            heights[label][1] >= heights[best][0] for label in allowed if label != best
        ):
            raise ValueError(
                "The signs below the tip do not form an unambiguous order."
            )
        if best != current["answer"]:
            raise ValueError(
                "The visible height ranking disagrees with the world label."
            )
        result[variant] = {
            "answer": best,
            "pole": side,
            "tip_row": tip_row,
            "tip_bands": tip_bands,
            "sign_heights": heights,
            "above": rejected,
            "below": allowed,
            "true_tip": current["tip_mm"],
            "true_bottoms": current["sign_bottoms_mm"],
        }
    return {"variants": result, "annotations": markings}


def annotations(manifest: Path) -> Record:
    return {
        "sha256": sha(manifest.read_bytes()),
        "reflection": "The backward BIKE plaque and glass frame identify reflection. The red point falls between the near olive post's green and ochre bands and between the far slate post's cream and blue bands.",
        "support": "The thin red strand continues down the appropriate full-size pole and enters its lower clamp. The nearby basket strap is a shorter cable attached to a different object.",
        "elevation": "An orthogonal view shows all four sign lower edges on separate paving bases. The common painted bands determine one absolute vertical datum for each sign.",
    }

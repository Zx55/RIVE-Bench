"""Read signed directions and the four receiver matches from marked native RGBs."""

from __future__ import annotations

import numpy as np
from PIL import Image

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.verification.evidence.floor_bounds import (
    Band,
    FloorBounds,
    subtract,
)

SLOTS = ("near_left", "near_right", "far_left", "far_right")
PAINT = {
    "red": lambda r, g, b: r > g + 34 and r > b + 25,
    "yellow": lambda r, g, b: r + 8 > g and g > b + 22 and r > b + 35,
    "teal": lambda r, g, b: g > r + 20 and b > r + 17,
    "ochre": lambda r, g, b: r > g + 9 and g > b + 12,
}


def mark(frame: Record, key: str, size: tuple[int, int]) -> tuple[list[float], float]:
    item = frame["marks"][key]
    pixel, radius = item["pixel"], item["radius_px"]
    if len(pixel) != 2 or not 0 < radius <= 8 or not item["review"]:
        raise ValueError(f"Invalid original annotation for {key}.")
    if any(
        not radius <= v < dimension - radius
        for v, dimension in zip(pixel, size, strict=True)
    ):
        raise ValueError(f"Mark outside the native raster: {key}.")
    return pixel, radius


def paint(image: Image.Image, frame: Record, key: str, color: str) -> None:
    (x, y), radius = mark(frame, key, image.size)
    window = image.crop(
        (int(x - radius), int(y - radius), int(x + radius + 1), int(y + radius + 1))
    )
    samples = window.getdata()
    if sum(PAINT[color](*rgb[:3]) for rgb in samples) < len(samples) * 0.24:
        raise ValueError(f"The marked region does not show {color} paint: {key}.")


def strict_sign(interval: Band, minimum: float) -> bool:
    low, high = interval
    if low > minimum:
        return True
    if high < -minimum:
        return False
    raise ValueError(f"The observed band {interval} cannot settle a signed relation.")


def prepared(frame: Record, image: Image.Image) -> Record:
    paint(image, frame, "sleeve_rim", "red")
    paint(image, frame, "handle", "yellow")
    tip, tip_error = mark(frame, "sleeve_rim", image.size)
    collar, collar_error = mark(frame, "red_mount", image.size)
    blank, blank_error = mark(frame, "cap", image.size)
    left, _ = mark(frame, "frame_0", image.size)
    right, _ = mark(frame, "frame_1", image.size)
    handle, _ = mark(frame, "handle", image.size)
    a = np.array(right) - left
    u = a / np.linalg.norm(a)
    offset = float((np.array(collar) - blank) @ u)
    budget = (collar_error + blank_error) * 1.6 + 12
    near_handle = strict_sign((offset - budget, offset + budget), 36)

    if (np.array(handle) - (np.asarray(left) + right) / 2) @ u < 95:
        raise ValueError(
            "The marked positive axis does not point toward the carrying handle."
        )
    if np.linalg.norm(np.array(tip) - collar) > 72 + tip_error:
        raise ValueError(
            "The red sleeve and its foot are not on the same annotated ferrule."
        )
    return {
        "toward_handle": near_handle,
        "mount_separation_px": [offset - budget, offset + budget],
    }


def chart(
    frame: Record, image: Image.Image, corners: dict[str, tuple[int, int]]
) -> FloorBounds:
    grid, radii = [], []
    for key, point in corners.items():
        pixel, radius = mark(frame, key, image.size)
        grid.append([*pixel, *point])
        radii.append(radius)
    return FloorBounds.fit(grid, radii)


def docked(frame: Record, image: Image.Image) -> Record:
    paint(image, frame, "handle", "yellow")
    for side, color in (("l", "teal"), ("r", "ochre")):
        paint(image, frame, f"dock_{side}_front", color)
        paint(image, frame, f"dock_{side}_back", color)
    registration = chart(
        frame,
        image,
        {
            "lid_near_l": (-1, -1),
            "lid_near_r": (1, -1),
            "lid_far_l": (-1, 1),
            "lid_far_r": (1, 1),
        },
    )
    _, frontness = registration.ground_band(*mark(frame, "handle", image.size))
    # The upright handle is above the lid. The margin dominates projection through
    # its small height difference, with its edge membership checked in the RGB.
    whole = frontness[0] - 0.19, frontness[1] + 0.19
    return {
        "handle_far": strict_sign(whole, 0.58),
        "registered_handle_band": list(whole),
    }


def inclination(frame: Record, image: Image.Image) -> Record:
    registration = chart(
        frame,
        image,
        {
            "post_l_low": (-1, 0),
            "post_r_low": (1, 0),
            "post_l_high": (-1, 1),
            "post_r_high": (1, 1),
        },
    )
    differences = []
    for names in (("deck_l", "deck_r"), ("deck_centre_l", "deck_centre_r")):
        p, q = (mark(frame, name, image.size) for name in names)
        _, lo = registration.ground_band(*p)
        _, hi = registration.ground_band(*q)
        delta = subtract(lo, hi)
        differences.append((delta[0] - 0.12, delta[1] + 0.12))

    left, _ = mark(frame, "deck_l", image.size)
    right, _ = mark(frame, "deck_r", image.size)
    difference = np.asarray(right) - left
    for key in ("edge_1", "edge_2", "edge_3"):
        point, tolerance = mark(frame, key, image.size)
        displacement = np.asarray(point) - left
        offset = abs(difference[0] * displacement[1] - difference[1] * displacement[0])
        if offset / np.linalg.norm(difference) > tolerance + 4:
            raise ValueError(
                "Marked guide points do not describe a single straight incline."
            )

    signs = [strict_sign(value, 0.13) for value in differences]
    if (
        len(set(signs)) != 1
        or frame["guide_review"]
        != "two distinct lanes, four separate open chute mouths"
    ):
        raise ValueError("The guide tracks do not have a fixed common lower end.")
    for slot in SLOTS:
        mark(frame, f"mouth_{slot}", image.size)
    return {
        "low_right": signs[0],
        "left_minus_right_band_in_post_spacing": [list(value) for value in differences],
    }


def receiver_matches(frame: Record, image: Image.Image) -> Record:
    tips: dict[str, tuple[list[float], float]] = {}
    widths: dict[str, float] = {}
    cups = frame["cup_slots"]
    if set(cups) != set(SLOTS) or set(cups.values()) != set("ABCD"):
        raise ValueError("The four observed receivers must occupy four distinct slots.")
    for slot in SLOTS:
        paint(image, frame, f"tag_{slot}", "teal" if slot.endswith("left") else "ochre")
        tips[slot] = mark(frame, f"tip_{slot}", image.size)
        letter = cups[slot]
        mark(frame, f"label_{letter}", image.size)
        front_l = mark(frame, f"cup_{letter}_front_l", image.size)
        front_r = mark(frame, f"cup_{letter}_front_r", image.size)
        # A front rim furnishes an x bracket for the tip, under a conservative
        # allowance for vertical perspective and hand-digitized picture marks.
        tip_x = tips[slot][0][0]
        guard = tips[slot][1] + max(front_l[1], front_r[1]) + 9
        if min(tip_x - front_l[0][0], front_r[0][0] - tip_x) <= guard:
            raise ValueError(
                f"Tip does not project inside the marked aperture for {letter}."
            )
        widths[slot] = front_r[0][0] - front_l[0][0]
    # Identically sized cups and paired tips have near and far order in both
    # end banks. Near openings have wider projections. The separately bent
    # chute sleeves determine row correspondence from the guide view.
    for side in ("left", "right"):
        near, far = f"near_{side}", f"far_{side}"
        if widths[near] - widths[far] <= 19:
            raise ValueError("The marked cups do not resolve the near and far rows.")
        if tips[near][0][1] - tips[far][0][1] <= tips[near][1] + tips[far][1] + 5:
            raise ValueError("The tip collars do not resolve the near and far rows.")
    for row in ("near", "far"):
        if tips[f"{row}_right"][0][0] - tips[f"{row}_left"][0][0] < image.width * 0.40:
            raise ValueError("The marked tips do not separate the stand ends.")
    if (
        frame["cup_review"]
        != "each independent tip is over its registered receiver opening"
    ):
        raise ValueError("The continuous receiving path needs native-RGB review.")
    return {"receivers": cups, "front_rim_widths_px": widths}


READERS = (prepared, docked, inclination, receiver_matches)

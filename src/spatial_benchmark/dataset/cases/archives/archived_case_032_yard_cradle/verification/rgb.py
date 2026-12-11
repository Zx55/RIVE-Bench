"""Confirm the registered marks, full rest edges, and round receivers in RGB."""

from pathlib import Path

import numpy as np
from PIL import Image

from spatial_benchmark.dataset.artifacts import read_json, sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.packets.originals import image_path, original_images

from ..layout import CORE, CURB_SPAN_MM, camera_setup


def rgb(path: Path) -> np.ndarray:
    with Image.open(path) as frame:
        return np.array(frame.convert("RGB"), dtype=np.float64)


def sample(
    frame: np.ndarray, pixel: list[float] | np.ndarray, radius: int = 2
) -> np.ndarray:
    x, y = map(round, pixel)
    return frame[y - radius : y + radius + 1, x - radius : x + radius + 1].mean(
        axis=(0, 1)
    )


def cream(patch: np.ndarray) -> bool:
    red, green, blue = patch
    return bool(red > 135 and green > 132 and red > blue + 23)


def teal(patch: np.ndarray) -> bool:
    red, green, blue = patch
    return bool(green > red + 45 and blue > red + 48)


def cross_read(frame: np.ndarray, mark: Record) -> bool:
    red, green, blue = sample(frame, mark["pixel"], 1)
    return bool(mark["in_frame"] and red > 150 and green > 148 and green > blue + 10)


def ground_registration(frame: np.ndarray, row: Record) -> float:
    left, right = row["curbs"]
    anchor1 = np.array(left["pixel"])
    anchor2 = np.array(right["pixel"])
    span = float(anchor2[0] - anchor1[0])
    if not (
        left["in_frame"]
        and right["in_frame"]
        and abs(anchor1[1] - anchor2[1]) < 0.01
        and teal(sample(frame, anchor1))
        and cream(sample(frame, anchor2))
    ):
        raise ValueError("The two curb fixtures cannot register the yard views.")
    pixels_per_m = span / (CURB_SPAN_MM / 1000)
    expected = frame.shape[0] / camera_setup(row["role"])[2]
    if abs(pixels_per_m / expected - 1) > 0.0001:
        raise ValueError("The native curb baseline uses a different scale.")
    # The stripes further distinguish the two otherwise similar capped curbs.
    for offset in (-0.18, 0.18):
        if not cream(sample(frame, anchor1 + np.array((offset * pixels_per_m, 0)))):
            has_two_white_stripes = (
                sample(frame, anchor1 + np.array((offset * pixels_per_m, 0))).mean()
                > 150
            )
            if not has_two_white_stripes:
                raise ValueError("The teal curb's two light stripes are not visible.")
    if sample(frame, anchor2 + np.array((0.21 * pixels_per_m, 0))).mean() > 100:
        raise ValueError("The cream curb's single dark stripe is not visible.")
    return pixels_per_m


def read_underbody(frame: np.ndarray, row: Record) -> None:
    if not cross_read(frame, row["cross"]) or not cream(
        sample(frame, row["clip"]["pixel"])
    ):
        raise ValueError("The underside image lacks its center or corner datum.")
    pin = row["pin"]["pixel"]
    if not row["pin"]["in_frame"] or sample(frame, pin, 1).mean() > 75:
        raise ValueError("The marked pin center is hidden in the inspection.")
    x, y = map(round, pin)
    if np.max(frame[y - 13 : y + 14, x - 13 : x + 14].mean(axis=2)) < 120:
        raise ValueError(
            "The lower pin cap has no visible highlight in the inspection."
        )
    edges = np.array(row["shoe_corners"])
    centroid = edges.mean(axis=0)
    for first, second in zip(edges, np.roll(edges, -1, axis=0), strict=True):
        middle = (first + second) / 2
        outward = (middle - centroid) / np.linalg.norm(middle - centroid)
        inside = sample(frame, middle - 6 * outward, 1)
        outside = sample(frame, middle + 7 * outward, 1)
        if inside.mean() - outside.mean() < 36 or inside[0] < inside[2] + 15:
            raise ValueError("A shoe edge fails its near-boundary RGB contrast.")
    left, right = row["frame_width_points"]
    if abs(left[0] - right[0]) < 0.60 * frame.shape[1]:
        raise ValueError("The common 2.4 m frame width is too small to read.")


def read_yaw(frame: np.ndarray, row: Record) -> bool:
    if not cross_read(frame, row["cross"]) or not cream(
        sample(frame, row["clip"]["pixel"])
    ):
        raise ValueError("The lowered cradle's center or corner cannot be read.")
    center_x, center_y = row["cross"]["pixel"]
    clip_x, clip_y = row["clip"]["pixel"]
    if (clip_x < center_x) != (clip_y > center_y) or abs(clip_x - center_x) < 125:
        raise ValueError(
            "The clipped corner must identify one of the two lowered orientations."
        )
    return bool(clip_x < center_x)


def rest_colors(patch: np.ndarray, letter: str) -> bool:
    r, g, b = patch
    return bool(
        {
            "A": g > r + 34 and g > b + 26,
            "B": b > r + 60 and b > g + 40,
            "C": r > b + 90 and g > b + 50,
            "D": r > g + 23 and b > g + 26,
        }[letter]
    )


def read_bays(
    frame: np.ndarray, row: Record, pixels_per_m: float, before: list[Record]
) -> list[Record]:
    records = []
    for bay, nominal in zip(row["bays"], before, strict=True):
        option = bay["option"]
        if not cross_read(frame, bay["cross"]) or not rest_colors(
            sample(frame, bay["rest_interior"]["pixel"]), option
        ):
            raise ValueError(f"The {option} cross or painted rest is not resolved.")
        bore = sample(frame, bay["socket"]["pixel"])
        rim = sample(frame, bay["socket_rim"])
        if bore.mean() > 95 or rim.mean() - bore.mean() < 50:
            raise ValueError(f"The {option} receiver is obscured.")
        (left, bottom), (right, top) = bay["rest_edges"]
        middle_x, middle_y = (left + right) / 2, (bottom + top) / 2
        interior = (
            (left + 2, middle_y),
            (right - 2, middle_y),
            (middle_x, top + 2),
            (middle_x, bottom - 2),
        )
        exterior = (
            (left - 2, middle_y),
            (right + 2, middle_y),
            (middle_x, top - 2),
            (middle_x, bottom + 2),
        )
        for inside, outside in zip(interior, exterior, strict=True):
            if not rest_colors(sample(frame, inside, 0), option) or rest_colors(
                sample(frame, outside, 0), option
            ):
                raise ValueError(
                    f"The full {option} rest is not bounded by its marked edges."
                )
        cx, cy = bay["cross"]["pixel"]
        sx, sy = bay["socket"]["pixel"]
        mm_per_pixel = 1000 / pixels_per_m
        rest = [
            round(mm_per_pixel * k)
            for k in (left - cx, right - cx, cy - bottom, cy - top)
        ]
        socket = [round(mm_per_pixel * k) for k in (sx - cx, cy - sy)]
        measured = {"option": option, "pad_mm": rest, "socket_mm": socket}
        if measured != nominal:
            raise ValueError(
                f"The full {option} footprint differs from its authored spatial model."
            )
        records.append(measured)
    return records


def annotations(path: Path) -> Record:
    return {
        "inputs_sha256": sha(path.read_bytes()),
        "tipped": "The centered cross and cream clipped corner register the plate to the lowered view. The face and pin lie toward the clipped side. Use the visible 2.4 m chassis width as their common scale.",
        "lowered": "The same cream corner is currently to the upper right. The teal double-striped curb and cream dark-striped curb fix the orientation and a 5.5 m baseline for the docking overview.",
        "bays": "The crosses are the origin of each resting pose. Calibrate the full colored rest rectangle and each ring opening at the curb-baseline scale. Calibrated source marks use a 20 mm coordinate envelope.",
    }


def source(root: Path, layout: Record, world: Record) -> Record:
    manual = read_json(root / "observations.json")
    if manual != annotations(root / "inputs.json"):
        raise ValueError(
            "Bind the marked cradle, curbs and bays to the selected native RGBs."
        )
    observed = {(row["variant"], row["view"]): row for row in world["captures"]}
    variants = {}
    for variant, originals in original_images(root).items():
        if tuple(row["view"] for row in originals) != CORE:
            raise ValueError(
                "The core must retain the two cradle views and the yard plan."
            )
        frames = {row["view"]: rgb(image_path(root, row["path"])) for row in originals}
        tip, lower, plan = (observed[variant, role] for role in CORE)
        read_underbody(frames[1], tip)
        ground_registration(frames[2], lower)
        scale = ground_registration(frames[3], plan)
        turn = read_yaw(frames[2], lower)
        nominal = layout["states"][variant]
        if turn != nominal["yaw_half_turn"]:
            raise ValueError(
                "The visible registration does not match the lowered geometry."
            )
        variants[variant] = {
            "tipped_rect_mm": nominal["tipped_rect_mm"],
            "tipped_pin_mm": nominal["tipped_pin_mm"],
            "yaw_half_turn": turn,
            "bays": read_bays(frames[3], plan, scale, nominal["bays"]),
            "yard_pixels_per_m": scale,
        }
    return {"annotations": manual, "variants": variants}

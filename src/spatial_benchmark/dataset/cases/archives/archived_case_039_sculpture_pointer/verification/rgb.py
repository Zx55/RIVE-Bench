"""Match the two signed side offsets and the four plan arrow directions."""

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


def sample(
    frame: np.ndarray, pixel: list[float] | np.ndarray, margin: int = 2
) -> np.ndarray:
    x, y = map(round, pixel)
    return frame[y - margin : y + margin + 1, x - margin : x + margin + 1].mean(
        axis=(0, 1)
    )


def anchor_color(patch: np.ndarray, index: int) -> bool:
    r, g, b = patch
    if index == 0:
        return bool(g > r + 35 and b > r + 35)
    if index == 1:
        return bool(r > g + 8 and g > b + 38)
    if index == 2:
        return bool(r > g + 34 and g > b + 22)
    return bool(max(patch) - min(patch) < 42)


def checked_anchors(frame: np.ndarray, photo: Record) -> dict[int, np.ndarray]:
    anchors = {}
    for item in photo["anchors"]:
        index = item["index"]
        if not item["in_frame"] or not anchor_color(
            sample(frame, item["pixel"]), index
        ):
            raise ValueError("A banded orientation block has the wrong source color.")
        anchors[index] = np.array(item["pixel"])
    teals = anchors[0]
    scale = frame.shape[0] / camera_setup(photo["role"])[2]
    for sign in (-1, 1):
        mark = sample(frame, teals + np.array((sign * 0.115 * scale, 0)))
        if mark.mean() < 147 or mark[0] < mark[2] + 16:
            raise ValueError(
                "Both pale stripes on the same teal anchor must remain visible."
            )
    return anchors


def decode_tab(frame: np.ndarray, photo: Record) -> float:
    anchors = checked_anchors(frame, photo)
    dimension = 1 if photo["role"] == 1 else 2
    reference = 4820 if dimension == 1 else 3680
    span = float(anchors[dimension][0] - anchors[0][0])
    if (span > 0) != (dimension == 1):
        raise ValueError("The orientation blocks do not fix the calibrated sign.")
    base, finish = photo["base_tab"], photo["tip_tab"]
    a, g, b = sample(frame, base["pixel"])
    r, s, t = sample(frame, finish["pixel"])
    if (
        not base["in_frame"]
        or not finish["in_frame"]
        or a < g + 23
        or g < b + 33
        or r < s + 56
        or r < t + 58
    ):
        raise ValueError("The brass base and red tapered tip cannot be distinguished.")
    return reference * float(finish["pixel"][0] - base["pixel"][0]) / span


def hue(pixel: np.ndarray, letter: str) -> bool:
    r, g, b = pixel
    return bool(
        {
            "A": g > r + 35 and b > r + 31,
            "B": r > g + 17 and g > b + 41,
            "C": b > r + 48 and b > g + 34,
            "D": r > g + 31 and b > g + 32,
        }[letter]
    )


def decode_plan(frame: np.ndarray, photo: Record) -> dict[str, Record]:
    anchors = checked_anchors(frame, photo)
    horizontal = (anchors[1][0] - anchors[0][0]) / 4820
    vertical = (anchors[0][1] - anchors[2][1]) / 3680
    if horizontal <= 0 or vertical <= 0 or abs(horizontal - vertical) > 0.00002:
        raise ValueError("The top chart must match the two different side axes.")
    directions = {}
    for letter, inspected in photo["spokes"].items():
        pos = np.array(inspected["base"]["pixel"])
        tip = np.array(inspected["tip"])
        delta = tip - pos
        axis = delta / np.linalg.norm(delta)
        if not hue(sample(frame, inspected["tip_inside"]["pixel"]), letter) or not hue(
            sample(frame, inspected["shaft"]["pixel"]), letter
        ):
            raise ValueError(
                f"The tapered and straight portions of spoke {letter} differ."
            )
        if sample(frame, pos).mean() > 110 or hue(
            sample(frame, tip + 3.2 * axis, 1), letter
        ):
            raise ValueError("A spur's round boss or final tip cannot be read.")
        directions[letter] = {
            "jig": inspected["jig"],
            "direction_mm": [round(delta[0] / horizontal), round(-delta[1] / vertical)],
        }
    return directions


def annotations(path: Path) -> Record:
    return {
        "inputs_sha256": sha(path.read_bytes()),
        "signs": "The front photo has teal on screen left and cream on screen right. The west photo has copper on screen left and teal on screen right, reversing the northward image displacement.",
        "ends": "The pale-banded brass block and tapered red tab are the two vertically suspended points. Record the signed components from brass to red.",
        "spokes": "The four round bosses and tapered tips give all four plan directions. The top reveals both orientation baselines and the cover's long metal edge.",
        "error": "Each recovered pointer component may vary by 20 mm. Each spoke endpoint may move independently by 12 mm per axis, allowing 24 mm on the measured component.",
    }


def source(root: Path, layout: Record, native: Record) -> Record:
    notes = annotations(root / "inputs.json")
    if notes != read_json(root / "observations.json"):
        raise ValueError(
            "Bind the two signed tab projections and four spur ends to the selected originals."
        )
    records = {(row["variant"], row["view"]): row for row in native["captures"]}
    observed = {}
    for variant, originals in original_images(root).items():
        if tuple(o["view"] for o in originals) != CORE:
            raise ValueError(
                "Use the two side projections and the overhead in registry order."
            )
        frames = {row["view"]: rgb(image_path(root, row["path"])) for row in originals}
        measured = {
            "pointer_mm": [
                round(decode_tab(frames[v], records[variant, v])) for v in (1, 2)
            ],
            "spokes": decode_plan(frames[3], records[variant, 3]),
        }
        if any(
            value != layout["states"][variant][key] for key, value in measured.items()
        ):
            raise ValueError(
                "The scored signs or spoke vectors disagree with the calibrated originals."
            )
        observed[variant] = measured
    return {"annotations": notes, "variants": observed}

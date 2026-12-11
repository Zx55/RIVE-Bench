"""Match the center discs and full panel borders against the native originals."""

from pathlib import Path

import numpy as np
from PIL import Image

from spatial_benchmark.dataset.artifacts import read_json, sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.packets.originals import image_path, original_images

from ..layout import CORE, REGISTERS, camera_setup


def rgb(path: Path) -> np.ndarray:
    with Image.open(path) as image:
        return np.array(image.convert("RGB"), dtype=np.float64)


def patch(frame: np.ndarray, x: float, y: float, radius: int = 2) -> np.ndarray:
    cx, cy = round(x), round(y)
    return frame[cy - radius : cy + radius + 1, cx - radius : cx + radius + 1].mean(
        axis=(0, 1)
    )


def register(frame: np.ndarray, meta: Record) -> float:
    low, high = meta["inlays"]
    x, y = low["pixel"]
    x2, y2 = high["pixel"]
    scale = (x2 - x) / (abs(REGISTERS[1][0] - REGISTERS[0][0]) / 1000)
    if not low["in_frame"] or not high["in_frame"] or abs(y2 - y) > 0.01:
        raise ValueError("The same two ground inlays must register the yard.")
    r, g, b = patch(frame, x, y)
    if not (r > g + 13 and g > b + 34):
        raise ValueError("The brass inlay is not visible.")
    if any(
        patch(frame, x + direction * 0.059 * scale, y).mean() > 116
        for direction in (-1, 1)
    ):
        raise ValueError("The two grooves in the brass inlay cannot be read.")
    if patch(frame, x2 + 0.048 * scale, y2).mean() - patch(frame, x2, y2).mean() < 55:
        raise ValueError("The cream insert does not distinguish the stone inlay.")
    (c, _), (d, _) = meta["one_meter"]
    if (
        abs(scale - (d - c)) > 0.005
        or abs(scale - frame.shape[0] / camera_setup(meta["role"])[2]) > 0.005
    ):
        raise ValueError("The native shots do not share their marked one meter scale.")
    return scale


def read_centers(frame: np.ndarray, note: Record, scale: float) -> list[int]:
    values = []
    ox, oy = note["crossing"]
    for index, center in enumerate(note["centers"]):
        x, y = center["pixel"]
        r, g, b = patch(frame, x, y)
        if not center["in_frame"] or min(r, g, b) < 190 or abs(r - g) > 20:
            raise ValueError("A cart's pale center disc cannot be located.")
        a, c, d = patch(frame, x + 0.085 * scale, y)
        if (index == 0 and a < c + 45) or (index == 1 and d < a + 50):
            raise ValueError("The pale mark is not on its intended colored carrier.")
        skew = abs(y - oy) if index == 0 else abs(x - ox)
        if skew > 0.01:
            raise ValueError("A measured disc center lies off its lane axis.")
        values.append(round(1000 * ((x - ox) if index == 0 else (oy - y)) / scale))
    return values


def hue(patch_color: np.ndarray, letter: str) -> bool:
    r, g, b = patch_color
    return bool(
        {
            "A": r > g + 51 and g > b + 11,
            "B": g > r + 48 and b > r + 46,
            "C": r > g + 20 and b > g + 30,
            "D": r > g + 18 and g > b + 44,
        }[letter]
    )


def read_panels(frame: np.ndarray, note: Record, scale: float) -> dict[str, list[int]]:
    ox, oy = note["crossing"]
    answer = {}
    for letter, panel in note["panels"].items():
        sw, ne = panel["corners"]
        x0, y0 = sw
        x1, y1 = ne
        col, row = panel["test_column"], panel["test_row"]
        samples = (
            ((x0 + 3, row), (x0 - 3, row)),
            ((x1 - 3, row), (x1 + 3, row)),
            ((col, y0 - 3), (col, y0 + 3)),
            ((col, y1 + 3), (col, y1 - 3)),
        )
        if not hue(patch(frame, *panel["color_probe"]["pixel"]), letter):
            raise ValueError(
                f"The {letter} colored field fails its native RGB identification."
            )
        for inside, outside in samples:
            if not hue(patch(frame, *inside, 0), letter) or hue(
                patch(frame, *outside, 0), letter
            ):
                raise ValueError(f"A {letter} border is obscured or the wrong color.")
        answer[letter] = [
            round(1000 * v / scale) for v in (x0 - ox, x1 - ox, oy - y0, oy - y1)
        ]
    return answer


def annotations(inputs: Path) -> Record:
    return {
        "inputs_sha256": sha(inputs.read_bytes()),
        "frames": "The two timed crops repeat the upward y axis and the aligned paving grid. The red cart travels on the low horizontal rail, the blue cart on the raised vertical rail.",
        "centers": "The little pale circle on each housing marks its plan center. Record both positions at both sample times against the fixed rail crossing and pavers.",
        "map": "The bronze double groove and bright bolt on dark stone establish the same paving frame in the local floor photo. Each panel border is flagged for measurement.",
        "model": "The benchmark source admits 20 mm of error in each timed track mark and 12 mm in each panel edge. Cart speeds are separately constant between and after the samples.",
    }


def source(root: Path, layout: Record, native: Record) -> Record:
    recorded = annotations(root / "inputs.json")
    if recorded != read_json(root / "observations.json"):
        raise ValueError(
            "Bind the four timing marks and panel borders to the selected originals."
        )
    photos = {(item["variant"], item["view"]): item for item in native["captures"]}
    found = {}
    for variant, stack in original_images(root).items():
        if tuple(frame["view"] for frame in stack) != CORE:
            raise ValueError(
                "Keep the first timed shot, the second timed shot and the panel plan in order."
            )
        frames = {item["view"]: rgb(image_path(root, item["path"])) for item in stack}
        scales = [register(frames[role], photos[variant, role]) for role in CORE]
        extracted = {
            "first_mm": read_centers(frames[1], photos[variant, 1], scales[0]),
            "second_mm": read_centers(frames[2], photos[variant, 2], scales[1]),
            "panel_mm": read_panels(frames[3], photos[variant, 3], scales[2]),
        }
        if any(layout["states"][variant][key] != v for key, v in extracted.items()):
            raise ValueError(
                "A scored timing mark or paving edge differs from the observed geometry."
            )
        found[variant] = extracted
    return {"annotations": recorded, "variants": found}

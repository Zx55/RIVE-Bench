"""Confirm signed stile orders, a shared upright scale, and the painted diagonal."""

from pathlib import Path

import numpy as np
from PIL import Image

from spatial_benchmark.dataset.artifacts import read_json, sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.packets.originals import image_path, original_images

from ..layout import CORE, DIAMETER_MM, REFERENCE_SPAN_MM, camera_setup


def rgb(path: Path) -> np.ndarray:
    with Image.open(path) as img:
        return np.asarray(img.convert("RGB"), dtype=np.float64)


def readpx(
    frame: np.ndarray, point: list[float] | tuple[float, float], spread: int = 2
) -> np.ndarray:
    x, y = map(round, point)
    return frame[y - spread : y + spread + 1, x - spread : x + spread + 1].mean(
        axis=(0, 1)
    )


def color_code(pixel: np.ndarray, name: str) -> bool:
    r, g, b = pixel
    return bool(
        {
            "A": r > g + 57 and r > b + 60,
            "B": g > r + 38 and b > r + 31,
            "C": r > g + 24 and g > b + 44,
            "D": r > g + 27 and b > g + 33,
            "teal": g > r + 37 and b > r + 36,
            "cream": r > g + 7 and g > b + 31,
            "copper": r > g + 33 and g > b + 21,
            "brass": r > g + 26 and g > b + 41,
            "pale": r > g and g > b + 28 and r > 177 and g > 167,
        }[name]
    )


def anchors(frame: np.ndarray, photo: Record) -> dict[int, list[float]]:
    result = {}
    for mark in photo["anchors"]:
        index = mark["index"]
        x, y = mark["pixel"]
        if index == 1:
            x -= 0.11 * frame.shape[0] / camera_setup(photo["role"])[2]
        if index < 3 and not color_code(
            readpx(frame, (x, y)), ("teal", "cream", "copper")[index]
        ):
            raise ValueError("The three unequal paving datums cannot be read.")
        result[index] = mark["pixel"]
    return result


def scale_reference(frame: np.ndarray, photo: Record) -> float:
    bottom, top = photo["scale_bands"]
    px_bottom, py_bottom = bottom["pixel"]
    px_top, py_top = top["pixel"]
    scale = (py_bottom - py_top) / REFERENCE_SPAN_MM
    if (
        abs(px_bottom - px_top) > 0.005
        or abs(scale * 1000 - frame.shape[0] / camera_setup(photo["role"])[2]) > 0.005
    ):
        raise ValueError(
            "The same banded vertical post must have the expected physical scale."
        )
    for x, y in ((px_bottom, py_bottom), (px_top, py_top)):
        middle = readpx(frame, (x, y))
        outside = readpx(frame, (x, y + 10))
        if middle.mean() < 100 or middle.mean() - outside.mean() < 33:
            raise ValueError(
                "A scale band on the shared upright is not visually readable."
            )
    return scale


def signed_elevation(frame: np.ndarray, photo: Record) -> dict[str, int]:
    matched = anchors(frame, photo)
    sign = 1 if photo["role"] == 1 else -1
    companion = 1 if sign == 1 else 2
    if (matched[companion][0] - matched[0][0]) * sign <= 0:
        raise ValueError(
            "The west and south photographs use different registered axis signs."
        )
    scale = scale_reference(frame, photo)
    output = {}
    for letter, panel in photo["panels"].items():
        ab = panel["brass"]["pixel"]
        cd = panel["pale"]["pixel"]
        if not color_code(readpx(frame, ab), "brass") or not color_code(
            readpx(frame, cd), "pale"
        ):
            raise ValueError(
                f"The gold and pale end caps cannot be distinguished for {letter}."
            )
        if not color_code(readpx(frame, panel["face"]["pixel"]), letter):
            raise ValueError(f"The end caps do not bind to the {letter} lacquer face.")
        x0, x1 = panel["diameter_columns"]
        diameter = (x1 - x0) / scale
        if abs(diameter - DIAMETER_MM) > 1.2:
            raise ValueError(
                "The cap rims exceed their surveyed nominal silhouette diameter."
            )
        cx, cy = ab
        for direction in (-1, 1):
            inner = readpx(frame, (cx + direction * 0.032 * 1000 * scale, cy), 1)
            outer = readpx(frame, (cx + direction * 0.098 * 1000 * scale, cy), 1)
            if not color_code(inner, "brass") or color_code(outer, "brass"):
                raise ValueError(
                    "The narrow cap edge fails its native RGB distinction."
                )
        output[letter] = round(sign * (cd[0] - ab[0]) / scale)
    return output


def approach_sign(frame: np.ndarray, photo: Record) -> int:
    refs = anchors(frame, photo)
    if refs[1][0] <= refs[0][0] or refs[2][1] >= refs[0][1]:
        raise ValueError("The plan does not align to both side datum pairs.")
    marks = photo["marker"]
    start = marks["ring"]["pixel"]
    arrow = marks["stripe"]["pixel"]
    end = marks["diag_end"]
    xdiff = arrow[0] - start[0]
    ydiff = arrow[1] - start[1]
    if (
        ydiff < 60
        or abs(abs(xdiff) - ydiff) > 0.01
        or abs(abs(end[0] - start[0]) - (end[1] - start[1])) > 0.01
    ):
        raise ValueError(
            "The indicated approach is not the physically painted paving diagonal."
        )
    red, green, blue = readpx(frame, arrow)
    if red < 160 or green < 150 or red < blue + 20 or readpx(frame, start).mean() > 133:
        raise ValueError("The round viewing mark or stripe is missing in the plan.")
    return 1 if xdiff < 0 else -1


def annotations(path: Path) -> Record:
    return {
        "inputs_sha256": sha(path.read_bytes()),
        "scale": "Both elevation originals show the same two cream bands on the southwest upright, 2 m center to center. The teal double-banded paving marker is beside that post.",
        "ends": "Measure each signed displacement from the brass stile to the pale stile. Increasing x runs from teal toward cream. Increasing y runs from teal toward copper and appears leftward in the west view.",
        "approach": "The round mark and painted stripe follow a visible one-to-one paving diagonal. The canopy prevents a direct overhead measurement of the hidden panels.",
        "physical": "The width proof permits 20 mm on each signed component and 8 mm variation in the nominal 148 mm round end-stile diameter. The colored sheet is thin enough to stay between the two enclosing cylindrical stiles.",
    }


def source(root: Path, layout: Record, native: Record) -> Record:
    notes = annotations(root / "inputs.json")
    if notes != read_json(root / "observations.json"):
        raise ValueError(
            "Bind the cap positions, scale reference, and diagonal to the exact RGBs."
        )
    rows = {(r["variant"], r["view"]): r for r in native["captures"]}
    observed = {}
    for variant, originals in original_images(root).items():
        if tuple(row["view"] for row in originals) != CORE:
            raise ValueError(
                "Keep the two calibrated elevations and the approach plan in order."
            )
        frames = {r["view"]: rgb(image_path(root, r["path"])) for r in originals}
        first, second = (signed_elevation(frames[i], rows[variant, i]) for i in (1, 2))
        direction = approach_sign(frames[3], rows[variant, 3])
        spans = {k: {"span_mm": [first[k], second[k]]} for k in first}
        correct = layout["states"][variant]
        if direction != correct["view_diagonal"] or any(
            values["span_mm"] != correct["panel"][k]["span_mm"]
            for k, values in spans.items()
        ):
            raise ValueError(
                "An independently read signed width disagrees with the modeled viewpoint."
            )
        observed[variant] = {"view_diagonal": direction, "panel": spans}
    return {"annotations": notes, "variants": observed}

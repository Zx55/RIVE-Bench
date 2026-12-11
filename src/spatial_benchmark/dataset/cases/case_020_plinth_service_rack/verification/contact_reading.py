"""Read pad states from native RGB profiles at the inspected same-depth edges."""

from math import ceil, cos, floor, radians
from typing import Any

import numpy as np

from spatial_benchmark.dataset.cases.case_020_plinth_service_rack.layout import FILM

PIXEL_ERROR = 2


def color(image: np.ndarray, x: int, y: int) -> tuple[int, int, int]:
    rgb = np.median(image[y, x - 3 : x + 4], axis=0)
    return tuple(int(channel) for channel in rgb)


def read_line(image: np.ndarray, body_seed: list[float], role: int) -> dict[str, Any]:
    x, expected = map(round, body_seed)
    # The same candidate-independent strip is searched in every world.
    rows = range(expected - 14, expected + 108)
    profile = {y: color(image, x, y) for y in rows}
    steel = [y for y, (r, _, b) in profile.items() if b - r >= 7 and y < expected + 7]
    brass = [y for y, (r, _, b) in profile.items() if r - b >= 20 and y > expected - 4]
    if not steel or not brass:
        raise ValueError(
            f"Both contact materials must be visible at {(role, x, expected)}."
        )

    face, pad = max(steel) + 1, min(brass)
    if abs(face - expected) > 5 or pad < face - 3:
        raise ValueError(
            f"Raw profiles disagree with the calibrated opposing face: {face}, {pad}."
        )
    gap = max(0, pad - face)
    mm_per_pixel = (
        1000 * FILM[role].width / (image.shape[1] * cos(radians(FILM[role].roll)))
    )
    limits = [
        floor(max(0, gap - 2 * PIXEL_ERROR - 2) * mm_per_pixel),
        ceil((gap + 2 * PIXEL_ERROR + 2) * mm_per_pixel),
    ]
    middle = (face + pad) // 2
    r, g, b = profile[middle]
    if gap > 50:
        if max(r, g, b) - min(r, g, b) > 18 or g < r - 4:
            raise ValueError(
                f"A separated pad must expose the backing panel, received {(r, g, b)}."
            )
    elif gap > 5:
        raise ValueError("A small unresolved apparent gap cannot certify a contact.")
    return {
        "face_px": [x, face],
        "pad_px": [x, pad],
        "midpoint_rgb": [r, g, b],
        "apparent_gap_px": gap,
        "interval_mm": limits,
    }


def contacts(image: np.ndarray, witness: dict[str, Any], role: int) -> list[dict]:
    output = []
    open_gap = 170 if role == 1 else 164
    for row in witness["contacts"]:
        lines = [
            read_line(image, same_depth[0], role)
            for same_depth in row["same_depth_edge_pixels"]
        ]
        low = min(line["interval_mm"][0] for line in lines)
        high = max(line["interval_mm"][1] for line in lines)
        candidates = [gap for gap in (0, open_gap) if low <= gap <= high]
        actual = row["opposing_face_mm"] - row["pad_top_mm"]
        if candidates != [actual]:
            raise ValueError(
                f"Raw pad state must distinguish both detents at {role}/{row['index']}."
            )
        output.append(
            {
                "index": row["index"],
                "interval_mm": [low, high],
                "seated": candidates == [0],
                "profiles": lines,
                "witness_face_overlap_mm": row["overlap_mm"],
                "witness_depth_mm": row["same_depth_mm"],
            }
        )
    return output

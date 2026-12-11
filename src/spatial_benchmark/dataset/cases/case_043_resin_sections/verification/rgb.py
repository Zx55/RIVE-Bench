"""Read the fixture from RGB marks without camera matrices or authored planes."""

from pathlib import Path

import numpy as np
from PIL import Image

from spatial_benchmark.dataset.authoring.spec import Record

# Reviewed native-pixel search windows. Their locations identify features only.
# Each ruler line and its numeral are independently visible in the packet.
RULE_X = {1: (897, 914), 2: (371, 387), 3: (793, 809), 4: (533, 548)}
TICK_WINDOWS = (
    (2, 1213),
    (4, 1062),
    (6, 910),
    (8, 759),
    (10, 608),
    (12, 456),
    (14, 305),
)
PORT_COLUMNS = {1: 1046, 2: 290, 3: 940}
PORT_Y = {1: (1190, 1155, 960, 925), 2: (963, 928, 733, 698), 3: (720, 685, 455, 420)}
TWIN_ROUND_Y = (1190, 1155, 770, 736)
PANEL_SEARCH = {
    "A": (334, 560, 551, 894),
    "B": (830, 763, 1300, 980),
    "C": (580, 258, 1292, 409),
    "D": (559, 410, 797, 768),
}
KEY_SEARCH = {
    "round": (265, 1122, 310, 1170),
    "square": (1291, 1122, 1337, 1170),
    "diamond": (326, 160, 374, 205),
}
KEY_COLUMNS = {1: 1046, 2: 290, 3: 940}
KEY_SHAPES = {1: "round", 2: "square", 3: "diamond"}


def read_image(path: Path, expected: tuple[int, int]) -> np.ndarray:
    with Image.open(path) as image:
        if image.size != expected or image.mode not in ("RGB", "RGBA"):
            raise ValueError(f"Unexpected dimensions or color mode for {path}.")
        return np.asarray(image.convert("RGB"), dtype=np.int16)


def centroid(mask: np.ndarray, left: int = 0, top: int = 0) -> tuple[float, float]:
    y, x = np.where(mask)
    if len(x) < 12:
        raise ValueError("An RGB witness is too small or absent.")
    return float(x.mean() + 0.5 + left), float(y.mean() + 0.5 + top)


def bright_ink(p: np.ndarray) -> np.ndarray:
    return p.min(axis=2) >= 219


def brass(p: np.ndarray) -> np.ndarray:
    r, g, b = p.transpose(2, 0, 1)
    return (r - g >= 13) & (g - b >= 7) & (r >= 112)


def ruler(rgb: np.ndarray, role: int) -> tuple[np.ndarray, Record]:
    lo, hi = RULE_X[role]
    marks = []
    for numeral, approx_y in TICK_WINDOWS:
        lines = rgb[approx_y - 5 : approx_y + 6, lo:hi].mean(axis=(1, 2))
        intensity = float(max(lines)) - lines
        mask = intensity >= max(12, intensity.max() * 0.24)
        if mask.sum() > 5 or intensity.max() < 44:
            raise ValueError(f"Could not recover ruler line {numeral} in view {role}.")
        rows = np.arange(approx_y - 5, approx_y + 6) + 0.5
        value = float(np.average(rows[mask], weights=intensity[mask]))
        marks.append([numeral, value])
    forward = np.polyfit([m[1] for m in marks], [m[0] for m in marks], 1)
    residual = max(abs(float(np.polyval(forward, row)) - z) for z, row in marks)
    if residual >= 0.012 or not 0.012 < -forward[0] < 0.015:
        raise ValueError(
            "The photographed ruler has a nonuniform pitch or changed scale."
        )
    return forward, {
        "visible_ticks": marks,
        "read_residual_unit": residual,
        "search_column": [lo, hi],
    }


def port_class(raw: np.ndarray) -> tuple[str, np.ndarray]:
    r, g, b = raw.transpose(2, 0, 1)
    blue = (b > g + 12) & (b > r + 26)
    clay = (r > g + 33) & (g > b + 16)
    ivory = (r > b + 6) & (r < g + 31) & (g >= b + 1) & (r >= 90)
    core = raw[10:17, 10:17]
    masks = {"clay": clay, "blue": blue, "ivory": ivory}
    counts = {
        name: int(np.count_nonzero(mask[10:17, 10:17])) for name, mask in masks.items()
    }
    dominant = max(counts, key=lambda name: counts[name])
    if counts[dominant] < 47:
        raise ValueError(
            f"Port core does not have a clearly distinct resin color: {core[3, 3].tolist()}."
        )
    return dominant, masks[dominant]


def ports(rgb: np.ndarray, role: int, variant: str, tolerance_px: int) -> Record:
    coefficients, marks = ruler(rgb, role)
    readings = []
    centers = TWIN_ROUND_Y if role == 1 and variant == "twin" else PORT_Y[role]
    column = PORT_COLUMNS[role]
    for y in centers:
        patch = rgb[y - 13 : y + 14, column - 13 : column + 14]
        kind, mask = port_class(patch)
        yy, xx = np.indices(mask.shape)
        circ = (xx - 13) ** 2 + (yy - 13) ** 2 <= 9.6**2
        if (mask & circ).sum() < 150:
            raise ValueError("The port color footprint is too small.")
        x, image_y = centroid(mask & circ, column - 13, y - 13)
        z = float(np.polyval(coefficients, image_y))
        span = (tolerance_px + 0.5) * abs(float(coefficients[0])) + marks[
            "read_residual_unit"
        ]
        readings.append(
            {
                "color": kind,
                "rgb_center": [x, image_y],
                "level": z,
                "interval": [z - span, z + span],
                "area_color_pixels": int((mask & circ).sum()),
            }
        )
    if [p["color"] for p in readings] != ["clay", "blue", "blue", "ivory"]:
        raise ValueError("The port transitions are not clay–blue and blue–ivory.")
    key = in_view_key(rgb, role)
    return {
        "side": role,
        "key": key,
        "ruler": marks,
        "readings": readings,
        "lower": [readings[0]["interval"][0], readings[1]["interval"][1]],
        "upper": [readings[2]["interval"][0], readings[3]["interval"][1]],
    }


def in_view_key(rgb: np.ndarray, role: int) -> Record:
    x, y = KEY_COLUMNS[role], 206
    roi = rgb[y - 28 : y + 29, x - 28 : x + 29]
    mask = brass(roi)
    center = centroid(mask, x - 28, y - 28)
    return {
        "shape": KEY_SHAPES[role],
        "center": list(center),
        "pixels": int(mask.sum()),
    }


def cut(rgb: np.ndarray, tolerance_px: int) -> Record:
    coefficients, marks = ruler(rgb, 4)
    # The leftmost saturated part is the visible brass tip; the inscription and
    # screwdriver slots are outside this window.
    patch = rgb[672:720, 602:682]
    mask = brass(patch)
    a = np.where(mask.any(axis=0))[0]
    if a.size < 30:
        raise ValueError("Could not identify the brass pointer.")
    x = int(a.min())
    _, tip_y = centroid(mask[:, x : x + 8], 602 + x, 672)
    z = float(np.polyval(coefficients, tip_y))
    span = (tolerance_px + 0.5) * abs(float(coefficients[0])) + marks[
        "read_residual_unit"
    ]
    return {
        "pixel": [602 + x, tip_y],
        "level": z,
        "ruler": marks,
        "interval": [z - span, z + span],
    }


def line(rgb: np.ndarray, box: tuple[int, int, int, int], axis: int) -> float:
    x, y, X, Y = box
    crop = rgb[y:Y, x:X]
    count = (crop.min(axis=2) >= 236).sum(axis=axis)
    strong = np.where(count > count.max() * 0.55)[0]
    if not 1 <= len(strong) <= 10 or count.max() < 35:
        raise ValueError(f"Unreadable plan engraving in {box}.")
    return float(
        np.average(strong + 0.5, weights=count[strong]) + (x if axis == 0 else y)
    )


def plan(
    rgb: np.ndarray, tolerance_px: int
) -> tuple[list[Record], dict[str, Record], Record]:
    left = line(rgb, (251, 550, 267, 691), 0)
    right = line(rgb, (1333, 550, 1349, 691), 0)
    top = line(rgb, (478, 148, 723, 161), 1)
    bottom = line(rgb, (478, 1230, 723, 1242), 1)
    px = (right - left) / 12
    py = (bottom - top) / 12
    if not (89 < px < 92 and abs(px - py) < 0.13):
        raise ValueError("The measured top frame is not registered to a square.")
    interval = (tolerance_px + 1) / min(px, py)
    anchors = []
    for key in ("round", "square", "diamond"):
        a, b, c, d = KEY_SEARCH[key]
        mask = brass(rgb[b:d, a:c])
        X, Y = centroid(mask, a, b)
        u, v = (X - left) / px, (bottom - Y) / py
        # Side index columns sit on the indicated face. The top inset stamp
        # supplies the tangent coordinate along that one frame edge.
        if key == "round":
            u = 0
        elif key == "square":
            u = 12
        else:
            v = 12
        anchors.append(
            {
                "shape": key,
                "center_px": [X, Y],
                "count": int(mask.sum()),
                "xy": [u, v],
                "coordinate_intervals": [
                    [u - interval, u + interval],
                    [v - interval, v + interval],
                ],
            }
        )
    result = {}
    for letter, (x, y, X, Y) in PANEL_SEARCH.items():
        crop = rgb[y:Y, x:X]
        glyph = bright_ink(crop)
        columns = np.where(glyph.sum(axis=0) > 28)[0]
        rows = np.where(glyph.sum(axis=1) > 28)[0]
        if columns.size <= 2 or rows.size <= 2:
            raise ValueError(f"Cannot read outline {letter} from the actual original.")
        lx = float(columns[columns <= columns.min() + 8].mean() + 0.5 + x)
        rx = float(columns[columns >= columns.max() - 8].mean() + 0.5 + x)
        ty = float(rows[rows <= rows.min() + 8].mean() + 0.5 + y)
        by = float(rows[rows >= rows.max() - 8].mean() + 0.5 + y)
        a, b, c, d = (
            (lx - left) / px,
            (rx - left) / px,
            (bottom - by) / py,
            (bottom - ty) / py,
        )
        horizontal = b - a > d - c
        mask_ends = (
            [(a, c), (a, d), (b, c), (b, d)]
            if horizontal
            else [(a, c), (b, c), (a, d), (b, d)]
        )
        if abs((b - a) - (d - c)) < 4 * interval:
            raise ValueError(
                f"The two short sides of rectangle {letter} are ambiguous."
            )
        result[letter] = {
            "bounds_px": [lx, ty, rx, by],
            "bounds": [a, b, c, d],
            "across_x": horizontal,
            "points": [
                [[u - interval, u + interval], [v - interval, v + interval]]
                for u, v in mask_ends
            ],
        }
    return (
        anchors,
        result,
        {
            "calibrated_frame_px": [left, top, right, bottom],
            "plan_pixels_per_unit": [px, py],
        },
    )


def read_packet(paths: dict[int, Path], variant: str, tolerance_px: int = 3) -> Record:
    image = {
        i: read_image(p, (1600, 1390) if i == 5 else (1230, 1450))
        for i, p in paths.items()
    }
    rows = [ports(image[i], i, variant, tolerance_px) for i in (1, 2, 3)]
    height = cut(image[4], tolerance_px)
    anchors, panels, frame = plan(image[5], tolerance_px)
    return {
        "pixel_tolerance": tolerance_px,
        "ports": rows,
        "height": height,
        "anchors": anchors,
        "panels": panels,
        "frame": frame,
        "assumptions": [
            "The observed stamps register each port row to the indicated frame edge of the solid billet.",
            "The rulers use a common length unit and fixed base elevation. Their ticks approximately form a uniform orthographic scale.",
            "The plate border sits directly over the cross-section perimeter. Outline coordinates come from the centres of the engraved strokes.",
            "Both seams are planar and the visually sampled transitions enclose seam heights at their three registered column positions.",
        ],
    }

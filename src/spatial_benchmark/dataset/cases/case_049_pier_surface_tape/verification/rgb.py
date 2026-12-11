"""Calibrate the five source crops using their visible grids and ruler marks."""

from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from spatial_benchmark.dataset.authoring.spec import Record

# Reviewed native-pixel regions around marked grout lines and meter-course ticks.
# None of these adapters receives projected world points or renderer matrices.
GRID = {
    1: ([(1, 296), (2, 482), (3, 670), (4, 857), (5, 1044), (6, 1231)], (214, 265)),
    2: ([(i, round((i + 0.48) * 101.47)) for i in range(1, 14)], (318, 355)),
    3: ([(1, 310), (2, 416)], (801, 849)),
    4: ([(2, 60), (3, 410), (4, 760), (5, 1110)], (18, 143)),
    5: ([(4, 119), (5, 396), (6, 673), (7, 950), (8, 1227)], (20, 118)),
}
LEVEL = {
    1: (815, [(1, 358), (2, 171)]),
    2: (179, [(i, round((6.69 - i) * 101.47)) for i in range(1, 7)]),
    3: (283, [(i, round((12.12 - i) * 105.95)) for i in range(1, 8)]),
    4: (681, [(3, 570), (4, 220)]),
    5: (57, [(5, 700), (6, 424), (7, 147)]),
}
CLAIMS = {
    4: ((700, 147, 1130, 310), (95, 420, 654, 601)),
    5: ((329, 452, 577, 652), (465, 132, 1279, 320)),
}


def rgb(path: Path) -> np.ndarray:
    with Image.open(path) as image:
        if image.mode not in ("RGB", "RGBA"):
            raise ValueError(f"Expected an RGB original at {path}.")
        return np.asarray(image.convert("RGB"), dtype=np.int16)


def peak(values: np.ndarray, center: int, lit: bool) -> float:
    shoulders = [float(np.median(half)) for half in (values[:3], values[-3:])]
    signal = values - max(shoulders) if lit else min(shoulders) - values
    if float(signal.max()) < 8:
        raise ValueError(
            "An annotated metrology feature no longer has enough visible contrast."
        )
    mask = signal > max(3, float(signal.max()) * 0.55)
    radius = len(values) // 2
    coordinates = np.arange(center - radius, center + radius + 1) + 0.5
    if int(mask.sum()) > 2 * radius - 3:
        raise ValueError("A metrology line is too broad to locate precisely.")
    return float(np.average(coordinates[mask], weights=signal[mask]))


def calibration(image: np.ndarray, role: int) -> Record:
    grid, span = GRID[role]
    track, ticks = LEVEL[role]
    lo, hi = span
    cols = []
    for ordinal, aim in grid:
        patch = image[lo:hi, aim - 14 : aim + 15]
        column = peak(patch.mean(axis=(0, 2)), aim, False)
        cols.append([ordinal, column])
    rows = []
    for ordinal, aim in ticks:
        reach = 12 if role in (4, 5) else (8 if role == 1 else 6)
        patch = image[aim - reach : aim + reach + 1, track - 5 : track + 6]
        row = peak(patch.mean(axis=(1, 2)), aim, True)
        rows.append([ordinal, row])
    X = np.polyfit([p[0] for p in cols], [p[1] for p in cols], 1).tolist()
    Y = np.polyfit([p[0] for p in rows], [p[1] for p in rows], 1).tolist()
    residual = max(abs(v - (X[0] * i + X[1])) for i, v in cols)
    residual = max(residual, max(abs(v - (Y[0] * i + Y[1])) for i, v in rows))
    if abs(X[0] + Y[0]) > 2 or X[0] <= 0 or Y[0] >= 0 or residual > 1.7:
        raise ValueError(
            f"Photo {role} no longer shows a consistent square unit pitch."
        )
    return {
        "column_marks": cols,
        "level_marks": rows,
        "horizontal_pitch_and_zero": X,
        "vertical_pitch_and_zero": Y,
        "residual_px": residual,
    }


def value_at(cal: Record, coordinate: float, y_axis: bool) -> float:
    k, b = cal["vertical_pitch_and_zero" if y_axis else "horizontal_pitch_and_zero"]
    return (coordinate - b) / k


def mask_color(im: np.ndarray, kind: str) -> np.ndarray:
    r, g, b = im.transpose(2, 0, 1)
    if kind == "blue":
        return (b > r + 32) & (b > g + 18)
    if kind == "red":
        return (r > g + 37) & (r > b + 57)
    if kind == "green":
        return (g > r + 10) & (g > b + 5)
    return (r > g + 12) & (g > b + 10) & (r > 130)


def stud(image: np.ndarray, cal: Record, kind: str) -> Record:
    a, b, c, d = (790, 19, 1095, 80) if kind == "blue" else (528, 101, 978, 164)
    active = mask_color(image[b:d, a:c], kind)
    y, x = np.where(active)
    if len(x) < 190:
        raise ValueError(
            f"The {kind} center does not have visibly strong color support."
        )
    u = float(x.mean() + a + 0.5)
    v = float(y.mean() + b + 0.5)
    return {
        "count": len(x),
        "pixel": [u, v],
        "u": value_at(cal, u, False),
        "z": value_at(cal, v, True),
    }


def gradient_edge(values: np.ndarray, aim: int) -> float:
    # A manually located silhouette edge is refined to the steepest local boundary.
    gradient = np.linalg.norm(np.diff(values, axis=0), axis=1)
    if float(gradient.max()) < 3:
        raise ValueError(
            "A measured outline edge is too faint in the photographed crop."
        )
    return float(aim - 4 + np.argmax(gradient))


def side_width(image: np.ndarray, cal: Record, role: int) -> Record:
    start, end, row_span = (
        (49, 1469, (666, 674)) if role == 2 else (205, 522, (448, 457))
    )
    aa, bb = row_span
    left = gradient_edge(image[aa:bb, start - 5 : start + 6].mean(axis=0), start)
    right = gradient_edge(image[aa:bb, end - 5 : end + 6].mean(axis=0), end)
    count = value_at(cal, right, False) - value_at(cal, left, False)
    if count <= 1:
        raise ValueError("Visible side edges are reversed or collapsed.")
    return {"pixel_edges": [left, right], "amount": count}


def crest(image: np.ndarray, cal: Record, height_view: str) -> Record:
    hint = 65 if height_view == "omit_3" else 437
    # The top line spans the whole short face, separate from the backdrop wall.
    v = gradient_edge(image[hint - 5 : hint + 6, 330:414].mean(axis=1), hint)
    return {"pixel_y": v, "amount": value_at(cal, v, True)}


def repair(image: np.ndarray, u: int, z: int, expected: str) -> Record:
    y, x = np.where(mask_color(image[z - 38 : z + 39, u - 44 : u + 45], "brass"))
    if len(x) < 105:
        raise ValueError("Corner repair no longer has a clear metallic form.")
    width = int(x.max() - x.min() + 1)
    height = int(y.max() - y.min() + 1)
    density = len(x) / (width * height)
    shape = "square" if density > 0.76 else "round"
    if shape != expected or not 0.86 < width / height < 1.16:
        raise ValueError(f"The {expected} corner repair lost its signed shape cue.")
    return {
        "pixel": [u, z],
        "brass_pixels": len(x),
        "shape": shape,
        "fill_ratio": density,
    }


def read_label(image: np.ndarray, u: int, z: int, role: int) -> str:
    half_x, half_y = (36, 39) if role == 4 else (29, 31)
    glyph = image[z - half_y : z + half_y + 1, u - half_x : u + half_x + 1]
    base = np.median(glyph.reshape(-1, 3), axis=0)
    bright = (glyph[:, :, 0] >= base[0] + 27) & (glyph[:, :, 2] >= base[2] + 10)
    count, components, stats, _ = cv2.connectedComponentsWithStats(
        (~bright).astype(np.uint8), connectivity=4
    )
    inside = []
    for i in range(1, count):
        a, b, w, h, area = stats[i]
        if (
            a > 0
            and b > 0
            and a + w < bright.shape[1]
            and b + h < bright.shape[0]
            and area >= 8
        ):
            inside.append(i)
    _ = components
    letters = {1: "A", 2: "B"} if role == 4 else {0: "C", 1: "D"}
    if int(bright.sum()) < 100 or len(inside) not in letters:
        raise ValueError(
            f"A letter counter or outline is unreadable in photo {role}/{u}/{z}: {len(inside)}."
        )
    return letters[len(inside)]


def inlays(image: np.ndarray, cal: Record, role: int) -> dict[str, Record]:
    outcomes = {}
    for a, b, c, d in CLAIMS[role]:
        mask = mask_color(image[b:d, a:c], "green")
        y, x = np.where(mask)
        if len(x) < 1000:
            raise ValueError(
                f"A green inlay has insufficient visible area in photo {role}."
            )
        u, U, v, V = (
            int(x.min() + a),
            int(x.max() + a + 1),
            int(y.min() + b),
            int(y.max() + b + 1),
        )
        title = read_label(image, (u + U) // 2, (v + V) // 2, role)
        if title in outcomes:
            raise ValueError("Two separate inlays resolve to one visible letter.")
        outcomes[title] = {
            "pixel_edges": [u, U, v, V],
            "bounds": [
                value_at(cal, u, False),
                value_at(cal, U, False),
                value_at(cal, V, True),
                value_at(cal, v, True),
            ],
        }
    return outcomes


def read_role(path: Path, role: int, state: str) -> Record:
    photo = rgb(path)
    cal = calibration(photo, role)
    result = {"fit": cal}
    if role == 1:
        return result | {
            "blue": stud(photo, cal, "blue"),
            "square_front": repair(photo, 134, 291, "square"),
        }
    if role == 2:
        return result | {
            "red": stud(photo, cal, "red"),
            "width": side_width(photo, cal, 2),
            "round_rear": repair(photo, 1456, 541, "round"),
        }
    if role == 3:
        return result | {
            "depth": side_width(photo, cal, 3),
            "crest": crest(photo, cal, state),
            "square_short": repair(photo, 507, 1140, "square"),
            "round_short": repair(photo, 219, 1140, "round"),
        }
    return result | {"inlays": inlays(photo, cal, role)}


def read_packet(paths: dict[int, Path], state: str) -> Record:
    views = {i: read_role(path, i, state) for i, path in paths.items()}
    front, rear, side, low, high = (views[i] for i in range(1, 6))
    blue, red = front["blue"], rear["red"]
    width, depth, top = rear["width"], side["depth"], side["crest"]
    keys = {
        "square_front": front["square_front"],
        "round_rear": rear["round_rear"],
        "square_short": side["square_short"],
        "round_short": side["round_short"],
    }
    # The square and round repairs lie on one common short end. That end is
    # screen-left of the blue facade and screen-right of the red facade.
    if not keys["round_short"]["pixel"][0] < keys["square_short"]["pixel"][0]:
        raise ValueError("The short-face order of the two physical repairs changed.")
    return {
        "geometry": [
            width["amount"],
            depth["amount"],
            top["amount"],
            blue["u"],
            blue["z"],
            width["amount"] - red["u"],
            red["z"],
        ],
        "inlays": low["inlays"] | high["inlays"],
        "fit": {str(k): v["fit"] for k, v in views.items()},
        "studs": {"blue": blue, "red": red},
        "width": width,
        "depth": depth,
        "crest": top,
        "corner_repairs": keys,
        "assumptions": [
            "The rectangular stone block has planar sides and a flat crest. The floor lies outside the admissible surface.",
            "The square and round repair keys identify the same short end from both facade surveys. Rear horizontal direction reverses against the engraved front chart.",
            "The selected grout and rake marks are readable at the same numbered square course pitch. All coordinates and intervals refer to the measured frame.",
        ],
    }

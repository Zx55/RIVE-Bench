"""Read signed contours and two-face aperture bounds from native RGB captures."""

from fractions import Fraction
from itertools import groupby
from math import ceil, floor
from pathlib import Path

import numpy as np
from numpy.typing import NDArray
from PIL import Image
from scipy.ndimage import find_objects, label

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.archives.archived_case_004_board_guide.layout import (
    FILMS,
    LETTERS,
)
from spatial_benchmark.dataset.packets.originals import original_images

Array = NDArray[np.int16]
Mask = NDArray[np.bool_]
PAINT = {"teal": (43, 100, 102), "walnut": (113, 62, 37), "beech": (171, 140, 93)}
GOLD = (204, 155, 72)
BLUE = (63, 120, 159)
STATES = ("base", "omit_1", "omit_2", "omit_3")
UNIT = 1000
RATIO = 1000
PAD = 3


def picture(path: Path) -> Array:
    return np.asarray(Image.open(path).convert("RGB"), dtype=np.int16)


def close_to(rgb: Array, sample: tuple[int, int, int], tolerance: int = 14) -> Mask:
    return np.max(np.abs(rgb - np.asarray(sample)), axis=-1) <= tolerance


def runs(mask: Mask, minimum: int) -> list[tuple[int, int]]:
    spans = []
    for selected, entries in groupby(enumerate(mask), key=lambda pair: pair[1]):
        if selected:
            group = [index for index, _ in entries]
            if len(group) >= minimum:
                spans.append((group[0], group[-1] + 1))
    return spans


def board_at(rgb: Array, x: int, y: int) -> str:
    patch = rgb[y - 5 : y + 6, x - 5 : x + 6]
    colors = [
        name for name, paint in PAINT.items() if close_to(patch, paint).mean() > 0.88
    ]
    if len(colors) > 1:
        raise ValueError("Two board finishes alias in the contour sample.")
    return next(iter(colors), "background")


def front(rgb: Array, view: int) -> Record:
    wide, tall = FILMS[view]
    scale = rgb.shape[1] / (wide[1] - wide[0])
    high_row = round((tall[1] - 520) * scale)
    walnut_spans = runs(close_to(rgb[high_row], PAINT["walnut"]), 120)
    if len(walnut_spans) != 1:
        raise ValueError("The walnut silhouette above the contour is not visible.")
    is_left = view == 1
    short = "teal" if is_left else "beech"
    sign = -1 if is_left else 1
    edge_x = walnut_spans[0][0 if is_left else 1]
    short_x = edge_x + sign * 28
    inside_x = edge_x - sign * 28
    top, bottom = runs(close_to(rgb[:, short_x], PAINT[short]), 90)[0]
    dy = 26
    winner = board_at(rgb, inside_x, top + dy)
    result = [
        board_at(rgb, short_x, top - dy),
        board_at(rgb, inside_x, top - dy),
        board_at(rgb, short_x, top + dy),
        winner,
    ]
    if result[:3] != ["background", "walnut", short] or winner not in (short, "walnut"):
        raise ValueError(f"RGB patches do not show a full signed T-junction: {result}")
    grooved_front = {"teal": 0, "walnut": 1, "beech": 2}
    behind = short if winner == "walnut" else "walnut"
    wash_y = round((tall[1] - 248) * scale)
    for x in (-87, 97):
        wash = round((x - wide[0]) * scale)
        if not close_to(
            rgb[wash_y - 3 : wash_y + 4, wash - 3 : wash + 4], (55, 59, 62)
        ).all():
            raise ValueError("The two fixed customer-side screws fail the RGB match.")
    return {
        "signed_pair": [grooved_front[winner], grooved_front[behind]],
        "winner": winner,
        "rgb_quadrants": result,
        "junction_px": [edge_x, top],
        "short_edge_usable_height_px": bottom - top,
    }


def components(mask: Mask) -> list[tuple[float, float, int]]:
    labeled, _ = label(mask)
    marks = []
    for i, limits in enumerate(find_objects(labeled), 1):
        ys, xs = limits
        row, col = np.nonzero(labeled[limits] == i)
        if len(row) > 60:
            marks.append(
                (
                    xs.start + float(col.mean()) + 0.5,
                    ys.start + float(row.mean()) + 0.5,
                    len(row),
                )
            )
    return marks


def extent(x: float, base: int, pad: int) -> list[int]:
    origin = (float(x) / 1.2 + base) * UNIT
    spread = (pad / 1.2) * UNIT
    return [floor(origin - spread), ceil(origin + spread)]


def subtract(b: list[int], a: list[int]) -> list[int]:
    return [b[0] - a[1], b[1] - a[0]]


def ratio(face: list[int], pin: list[int], dimple: list[int]) -> list[int]:
    a, b = subtract(face, pin), subtract(dimple, pin)
    if not 0 < a[0] <= a[1] < b[0]:
        raise ValueError(
            "The photographed slab is not definitely between the brass marks."
        )
    return [floor(Fraction(a[0], b[1]) * RATIO), ceil(Fraction(a[1], b[0]) * RATIO)]


def read_plan(raw: Array, pad: int) -> Record:
    rgb = raw[:, ::-1]
    if rgb.shape[:2] != (1140, 1248):
        raise ValueError(
            "The overhead photo no longer uses the calibrated plan camera."
        )
    x_min, y_min = FILMS[3][0][0], FILMS[3][1][0]
    marks = components(close_to(rgb, GOLD, 12))
    if len(marks) != 4:
        raise ValueError(f"The plan requires four connected brass witnesses: {marks}")
    pin, *others = sorted(marks, key=lambda item: item[2], reverse=True)
    dimples = sorted(others, key=lambda item: item[1])
    if (
        pin[2] < 4 * max(d[2] for d in dimples)
        or max(d[0] for d in dimples) - min(d[0] for d in dimples) > 2
    ):
        raise ValueError(
            "Cannot separate the large brass pin and three collinear dimples."
        )
    dark = np.max(rgb[:, 298:341], axis=-1) <= 12
    grooves = runs(dark.mean(axis=1) > 0.95, 24)
    if len(grooves) != 3 or not all(
        y0 < y < y1 for (_, y, _), (y0, y1) in zip(dimples, grooves, strict=True)
    ):
        raise ValueError("Each dimple must occupy one visible parallel groove.")
    blue = close_to(rgb, BLUE, 13)
    cross_slabs = runs(blue.sum(axis=0) > 40, 30)
    if len(cross_slabs) != 1:
        raise ValueError(
            "Missing a single rectangular area across the guide's thickness."
        )
    c0, c1 = cross_slabs[0]
    separate_faces = [
        runs(blue[:, col : col + 3].mean(axis=1) > 0.8, 7) for col in (c0 + 2, c1 - 5)
    ]
    if any(len(ranges) != 5 for ranges in separate_faces):
        raise ValueError(
            f"Both guide faces require five solid blocks: {separate_faces}"
        )
    apertures = {}
    labels = {}
    for i, letter in enumerate(LETTERS):
        lower = [pair[i][1] for pair in separate_faces]
        upper = [pair[i + 1][0] for pair in separate_faces]
        if max(lower) - min(lower) > 2 or max(upper) - min(upper) > 2:
            raise ValueError(f"Opening {letter} changes span within the guide.")
        center = round((min(lower) + max(upper)) / 2)
        patch = rgb[center - 18 : center + 18, c1 + 19 : c1 + 56]
        text = (patch[:, :, 0] > 172) & (patch[:, :, 2] > 131)
        if text.sum() < 40:
            raise ValueError(f"Missing the transcribed marked plate {letter}.")
        labels[letter] = [c1 + 19, center - 18, c1 + 56, center + 18]
        apertures[letter] = [
            [extent(min(edge), y_min, pad)[0], extent(max(edge), y_min, pad)[1]]
            for edge in (lower, upper)
        ]
    return {
        "pin": [extent(pin[0], x_min, pad), extent(pin[1], y_min, pad)],
        "dimples": [
            [extent(x, x_min, pad), extent(y, y_min, pad)] for x, y, _ in dimples
        ],
        "faces": [extent(x, x_min, pad) for x in (c0, c1)],
        "apertures": apertures,
        "observed_groove_rows_px": [list(span) for span in grooves],
        "observed_block_rows_at_both_faces_px": [
            [list(span) for span in face] for face in separate_faces
        ],
        "transcribed_label_regions_in_mirrored_px": labels,
    }


def options(plan: Record, rank: int) -> Record:
    pin_x, pin_y = plan["pin"]
    dimple_x, dimple_y = plan["dimples"][rank]
    relative = subtract(dimple_y, pin_y)
    if relative[0] <= 0:
        raise ValueError("Expected the dimple to lie deeper than the fixed pin.")
    ratios = [ratio(face, pin_x, dimple_x) for face in plan["faces"]]
    crossed = [
        [
            pin_y[0] + floor(Fraction(u0 * relative[0], RATIO)),
            pin_y[1] + ceil(Fraction(u1 * relative[1], RATIO)),
        ]
        for u0, u1 in ratios
    ]
    outcomes = {}
    for letter, (lo, hi) in plan["apertures"].items():
        lower = min(band[0] - lo[1] for band in crossed)
        upper = min(hi[0] - band[1] for band in crossed)
        if min(lower, upper) > 0:
            outcomes[letter] = {"passes": True, "margin_mm": min(lower, upper) / UNIT}
            continue
        rejections = [
            (lo[0] - band[1], index, "below") for index, band in enumerate(crossed)
        ] + [(band[0] - hi[1], index, "above") for index, band in enumerate(crossed)]
        margin, i, side = max(rejections)
        if margin <= 0:
            raise ValueError(f"Photo intervals leave opening {letter} undecided.")
        outcomes[letter] = {
            "passes": False,
            "margin_mm": margin / UNIT,
            "face": i,
            "side": side,
        }
    selected = [letter for letter, value in outcomes.items() if value["passes"]]
    if len(selected) != 1:
        raise ValueError(f"The visible passage is not unique: {selected}.")
    return {
        "pin_y": pin_y,
        "delta_y": relative,
        "crossings_y": crossed,
        "ratios": ratios,
        "answer": selected[0],
        "options": outcomes,
    }


def compare(a: Array, b: Array) -> Record:
    diff = np.max(np.abs(a - b), axis=2)
    return {
        "peak": int(diff.max()),
        "changed": int((diff > 0).sum()),
        "mean": float(diff.mean()),
        "above_8": int((diff > 8).sum()),
    }


def source(root: Path, layout: Record, world: Record) -> Record:
    from itertools import permutations

    captures = {(row["variant"], row["view"]): row for row in world["captures"]}
    chosen = original_images(root)
    images, readings = {}, {}
    for state in STATES:
        records = []
        if state in ("base", "omit_1"):
            key = "base" if state == "base" else "twin"
            for view, item in enumerate(chosen[key], 1):
                if item["view"] != view:
                    raise ValueError(
                        "Originals must be both front crops followed by the guide."
                    )
                records.append((root / item["path"], captures[key, view]["sha256"]))
        else:
            for view in range(1, 4):
                item = captures["base", int(state[-1]) * 10 + view]
                records.append((root / item["path"], item["sha256"]))
        for path, digest in records:
            if sha(path.read_bytes()) != digest:
                raise ValueError(
                    f"Native pixels at {path.name} disagree with their receipt."
                )
        one, two, three = images[state] = [picture(path) for path, _ in records]
        first, second = front(one, 1), front(two, 2)
        ordering = [first["signed_pair"], second["signed_pair"]]
        ranks = {
            order.index(1)
            for order in permutations(range(3))
            if all(order.index(front) < order.index(back) for front, back in ordering)
        }
        if len(ranks) != 1:
            raise ValueError(
                f"The signed RGB contours give several walnut ranks: {ranks}"
            )
        rank = next(iter(ranks))
        plan = read_plan(three, PAD)
        verdict = options(plan, rank)
        if verdict["answer"] != layout["worlds"][state]["answer"]:
            raise ValueError("RGB-only trace and exact geometry disagree.")
        readings[state] = {
            "signs": [first, second],
            "plan": plan,
            "rank": rank,
            **verdict,
            "sha256": [digest for _, digest in records],
        }
    controls = {}
    for state in STATES[1:]:
        controls[state] = [
            compare(a, b) for a, b in zip(images["base"], images[state], strict=True)
        ]
        for role, row in enumerate(controls[state], 1):
            if role == int(state[-1]):
                if row["above_8"] < 900:
                    raise ValueError(
                        f"Role {role} lacks a visible physical intervention."
                    )
            elif row["peak"]:
                raise ValueError(
                    f"Role {role} changed in retained control {state}: {row}"
                )
    return {
        "readings": readings,
        "native_matched_controls": controls,
        "scope": "Signed RGB T-junctions, same customer side, parallel solid rack geometry, an orthographic bare-guide chart, and ±3 px box uncertainty.",
    }

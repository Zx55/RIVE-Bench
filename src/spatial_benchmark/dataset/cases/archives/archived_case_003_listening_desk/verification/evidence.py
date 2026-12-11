"""Read clip correspondences, continuous jackets, and distances from the selected RGBs."""

from math import ceil, floor, sqrt
from pathlib import Path

import numpy as np
from numpy.typing import NDArray
from PIL import Image
from scipy import ndimage

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.archives.archived_case_003_listening_desk.layout import (
    SIZE,
    SOURCE,
)
from spatial_benchmark.dataset.packets.originals import VARIANTS, original_images


Pixels = NDArray[np.uint8]
Mask = NDArray[np.bool_]
XY = tuple[float, float]
Rect = tuple[int, int, int, int]
RGB = tuple[int, int, int]
BOX_PX = 3
INKS = {
    "yellow": (185, 149, 27),
    "teal": (29, 119, 131),
    "red": (162, 39, 33),
    "cream": (184, 168, 129),
    "green": (29, 121, 83),
    "blue": (31, 83, 160),
    "ivory": (184, 177, 158),
    "copper": (161, 89, 42),
}


def load(root: Path, record: Record) -> Pixels:
    path = root / record["path"]
    if sha(path.read_bytes()) != record["sha256"]:
        raise ValueError(f"Unexpected original bytes for {path}.")
    with Image.open(path) as image:
        if image.size != SIZE:
            raise ValueError(f"Unexpected image shape for {path}.")
        return np.array(image.convert("RGB"), dtype=np.uint8)


def spots(image: Pixels, ink: str, box: Rect, count: int = 1) -> list[XY]:
    x0, y0, x1, y1 = box
    photo = image[y0:y1, x0:x1].astype(np.int16)
    mask = np.max(np.abs(photo - INKS[ink]), axis=2) <= 9
    groups, _ = ndimage.label(mask)
    pixels = np.bincount(groups.ravel())
    retained = np.flatnonzero(pixels[1:] >= 13) + 1
    if len(retained) != count:
        raise ValueError(
            f"Expected {count} {ink} spots in {box}, found {len(retained)}."
        )
    centers = ndimage.center_of_mass(mask, groups, retained)
    return [(float(x + x0 + 0.5), float(y + y0 + 0.5)) for y, x in centers]


def two(image: Pixels, names: tuple[str, str], box: Rect) -> list[XY]:
    return [spots(image, name, box)[0] for name in names]


def jacket(image: Pixels) -> Mask:
    return np.max(image, axis=2) <= 44


def connected(
    mask: Mask,
    start: int,
    stop: int,
    intervals: tuple[int, int],
    origin: list[float],
    end: list[float],
) -> tuple[list[int], Record]:
    low, high = intervals
    pixels = mask[low:high, start : stop + 1]
    labels, _ = ndimage.label(pixels, np.ones((3, 3)))
    start_ids = set(labels[:, 0]) - {0}
    end_ids = set(labels[:, -1]) - {0}
    components = start_ids & end_ids
    paths = []
    for identifier in components:
        a = np.flatnonzero(labels[:, 0] == identifier)
        b = np.flatnonzero(labels[:, -1] == identifier)
        if min(len(a), len(b)) >= 8:
            paths.append(
                (np.mean(a) + low + 0.5, np.mean(b) + low + 0.5, labels == identifier)
            )
    visits = []
    for anchor in origin:
        candidates = [
            i for i, (begin, _, _) in enumerate(paths) if abs(anchor - begin) <= 61
        ]
        if len(candidates) != 1:
            raise ValueError(
                f"Cannot uniquely register visible lead from {anchor}: {[(a, b) for a, b, _ in paths]}."
            )
        visits.append(candidates[0])
    target = []
    for index in visits:
        last = paths[index][1]
        candidates = [i for i, anchor in enumerate(end) if abs(anchor - last) <= 61]
        if len(candidates) != 1:
            raise ValueError(f"Cannot uniquely register visible lead to {last}: {end}.")
        target.append(candidates[0])
    if len(set(visits)) != 2 or sorted(target) != [0, 1]:
        raise ValueError(
            "The image does not establish two disjoint continuous jackets."
        )

    first_mask, second_mask = (paths[i][2] for i in visits)
    gaps = []
    for a, b in zip(first_mask.T, second_mask.T, strict=True):
        # Each selected component spans the full declared axis range.
        first, second = np.flatnonzero(a), np.flatnonzero(b)
        if not len(first) or not len(second):
            raise ValueError("A full jacket witness has a missing slice.")
        gaps.append(max(second[0] - first[-1], first[0] - second[-1]) - 1)
    if min(gaps) < 46:
        raise ValueError(
            f"Jackets approach the pixel uncertainty in the routing view: {min(gaps)}."
        )
    return target, {
        "viewshed_slices": stop - start + 1,
        "native_gap_px": int(min(gaps)),
    }


def order_y(marks: list[XY]) -> int:
    return round(sum(y for _, y in marks) / len(marks) - 0.5)


def order_x(marks: list[XY]) -> int:
    return round(sum(x for x, _ in marks) / len(marks) - 0.5)


def reading(images: list[Pixels], rows: list[Record]) -> Record:
    a, b, c = images
    hits = two(a, ("red", "cream"), (255, 605, 875, 679))
    yellow = spots(a, "yellow", (340, 140, 865, 240))[0]
    # Controller bodies have centered exits. The other body is visible in teal.
    controller_colors = ("yellow", "teal")
    controls = [yellow[0], spots(a, controller_colors[1], (340, 140, 865, 240))[0][0]]
    inlet_pair, first = connected(
        jacket(a).T, 310, order_y(hits), (225, 960), controls, [x for x, _ in hits]
    )
    inlet = inlet_pair[0]

    incoming = two(b, ("red", "cream"), (102, 12, 152, 652))
    outgoing = two(b, ("green", "blue"), (1067, 12, 1121, 652))
    pairing, middle = connected(
        jacket(b),
        order_x(incoming),
        order_x(outgoing),
        (12, 680),
        [y for _, y in incoming],
        [y for _, y in outgoing],
    )

    exit_badges = two(c, ("green", "blue"), (255, 69, 873, 134))
    ivory = sorted(spots(c, "ivory", (281, 454, 931, 509), count=2))
    end_pair, last = connected(
        jacket(c).T,
        order_y(exit_badges),
        order_y(ivory) - 63,
        (225, 964),
        [x for x, _ in exit_badges],
        [x for x, _ in ivory],
    )
    plugs = [ivory[index] for index in end_pair]
    marks = sorted(spots(c, "copper", (210, 506, 1116, 692), count=4))
    # The upright native letters below the four copper disks read C, B, D, A from left to right.
    dots = dict(zip("CBDA", marks, strict=True))
    plug_boxes = [box_of(center) for center in plugs]
    marker_boxes = {letter: box_of(center) for letter, center in dots.items()}
    captured_plug = plug_boxes[pairing[inlet]]
    distances = {
        name: distance_sq(captured_plug, box) for name, box in marker_boxes.items()
    }
    answer = min(distances, key=lambda name: distances[name][1])
    closest = min(lo for name, (lo, _) in distances.items() if name != answer)
    margin = sqrt(closest) - sqrt(distances[answer][1])
    if margin <= 0:
        raise ValueError(
            f"Nearest label remains ambiguous at ±{BOX_PX} px: {distances}."
        )
    return {
        "images": [row["sha256"] for row in rows],
        "target_entry": inlet,
        "crossed": pairing == [1, 0],
        "plug_boxes_tenth_px": plug_boxes,
        "marker_boxes_tenth_px": marker_boxes,
        "points_px": {
            "yellow": list(yellow),
            "first_clip_bank": list(map(list, hits)),
            "middle_in": list(map(list, incoming)),
            "middle_out": list(map(list, outgoing)),
            "last_clip_bank": list(map(list, exit_badges)),
            "plugs": list(map(list, plugs)),
            "labels": {name: list(point) for name, point in dots.items()},
        },
        "visible_jackets": [first, middle, last],
        "answer": answer,
        "squared_distance_bounds": {
            name: list(band) for name, band in distances.items()
        },
        "margin_px": margin / 10,
    }


def box_of(center: XY) -> list[list[int]]:
    return [[floor(10 * (x - BOX_PX)), ceil(10 * (x + BOX_PX))] for x in center]


def distance_sq(a: list[list[int]], b: list[list[int]]) -> tuple[int, int]:
    differences = [(x[0] - y[1], x[1] - y[0]) for x, y in zip(a, b, strict=True)]
    bounds = [
        (0 if lo <= 0 <= hi else min(lo**2, hi**2), max(lo**2, hi**2))
        for lo, hi in differences
    ]
    return sum(lo for lo, _ in bounds), sum(hi for _, hi in bounds)


def compare(base: Pixels, alt: Pixels, changed: bool) -> Record:
    delta = np.max(np.abs(base.astype(np.int16) - alt), axis=2)
    peak = int(delta.max())
    mean = float(delta.mean())
    counter = int(np.count_nonzero(delta > 8))
    if changed and counter < 350:
        raise ValueError(
            f"The changed role has only {counter} pixels of visible evidence."
        )
    if not changed and (peak > 8 or mean > 0.21):
        raise ValueError(
            f"Leaking retained native image: peak {peak}, mean {mean}, changed {counter}."
        )
    return {
        "pixel_exact": peak == 0,
        "peak_channel_delta": peak,
        "mean_max_delta": mean,
        "pixels_over_eight": counter,
    }


def source(root: Path, _geometry: Record, world: Record) -> Record:
    capture_rows = {(row["variant"], row["view"]): row for row in world["captures"]}
    originals = original_images(root)
    readings = {}
    photographs = {}
    for key in VARIANTS:
        rows = originals[key]
        if tuple(row["view"] for row in rows) != SOURCE:
            raise ValueError(f"The originals for {key} are out of source order.")
        for row, role in zip(rows, SOURCE, strict=True):
            record = capture_rows[key, role]
            if (row["path"], row["sha256"]) != (record["path"], record["sha256"]):
                raise ValueError(
                    "A selected original differs from the inspected native capture."
                )
        pixels = [load(root, row) for row in rows]
        photographs[key] = pixels
        readings[key] = reading(pixels, rows)
    controls = {}
    for missing in SOURCE:
        name = f"omit_{missing}"
        rows = [capture_rows["base", 10 * missing + role] for role in SOURCE]
        pixels = [load(root, row) for row in rows]
        readings[name] = reading(pixels, rows)
        controls[name] = {
            str(role): compare(first, second, role == missing)
            for role, first, second in zip(
                SOURCE, photographs["base"], pixels, strict=True
            )
        }
    return {
        "readings": readings,
        "native_omission_controls": controls,
        "point_radius_px": BOX_PX,
        "assumptions": [
            "Both jackets are continuous, separate, unspliced leads.",
            "Shared colored marks refer to fixed clips in adjacent cameras.",
            "The top-mounted plug dots and mat dots share an orthographic top chart.",
        ],
    }

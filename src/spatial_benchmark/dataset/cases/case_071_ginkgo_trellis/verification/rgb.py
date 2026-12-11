"""Read tagged colors and bound projected route segments from pixel annotations."""

from fractions import Fraction
from itertools import product
from pathlib import Path

import numpy as np
from PIL import Image

from spatial_benchmark.dataset.artifacts import read_json, sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.packets.originals import image_path, original_images

from ..layout import CORE

Band = list[int]


def color_at(array: np.ndarray, patch: list[int]) -> bool:
    x0, y0, x1, y1 = patch
    red, green, blue = array[y0:y1, x0:x1].astype(float).mean(axis=(0, 1))
    if green > red * 1.18 and green > blue * 1.14:
        return True
    if red > green * 1.32 and red > blue * 1.35:
        return False
    raise ValueError(
        f"No clear pot glaze in source patch {patch}: {red}, {green}, {blue}."
    )


def bow_at(array: np.ndarray, patch: list[int]) -> None:
    x0, y0, x1, y1 = patch
    red, green, blue = array[y0:y1, x0:x1].astype(float).transpose(2, 0, 1)
    count = np.count_nonzero((red > 78) & (red > green * 3) & (red > blue * 3))
    if count < 100:
        raise ValueError("The selected upper lintel patch does not show the bow.")


def route_band(start: list[Band], finish: list[Band], rows: Band) -> Band:
    values = []
    for sx, sy, fx, fy, row in product(*start, *finish, rows):
        if not fy < row < sy:
            raise ValueError("A bed falls outside the complete segment in the chart.")
        position = Fraction(sx * (row - fy) + fx * (sy - row), sy - fy)
        values.append(position)

    low, high = min(values), max(values)
    return [low.numerator // low.denominator, -(-high.numerator // high.denominator)]


def route_finding(start: list[Band], finish: list[Band], bed: Record) -> Record:
    border, rows = bed["outer_x"], bed["outer_y"]
    envelope = route_band(start, finish, rows)
    if envelope[1] < border[0]:
        return {"kind": "left", "route": envelope, "bed_x": border, "bed_y": rows}
    if border[1] < envelope[0]:
        return {"kind": "right", "route": envelope, "bed_x": border, "bed_y": rows}

    row = bed["witness_y"]
    interior = bed["inner_x"]
    envelope = route_band(start, finish, [row, row])
    if interior[0] <= envelope[0] <= envelope[1] <= interior[1]:
        return {"kind": "hit", "row": row, "route": envelope, "bed_x": interior}

    raise ValueError(
        f"Projected obstruction is unresolved: {start}, {finish}, {bed}, {envelope}."
    )


def load_rgb(path: Path) -> np.ndarray:
    with Image.open(path) as picture:
        return np.asarray(picture.convert("RGB"))


def bounds_contain(bounds: list[Band], point: list[float]) -> bool:
    return all(a <= p <= b for (a, b), p in zip(bounds, point, strict=True))


def cross_at(corners: list[list[float]], row: int) -> list[float]:
    common = []
    for first, second in zip(corners, [*corners[1:], corners[0]], strict=True):
        x0, y0 = first
        x1, y1 = second
        if min(y0, y1) < row < max(y0, y1):
            common.append(x0 + (x1 - x0) * (row - y0) / (y1 - y0))
    return sorted(common)


def check_projection(reported: Record, annotations: Record) -> None:
    for field, key in (
        ("start_centers", "bench_centers"),
        ("finish_centers", "arch_centers"),
    ):
        if not all(
            bounds_contain(band, point)
            for band, point in zip(annotations[key], reported[field], strict=True)
        ):
            raise ValueError(
                f"A reviewed RGB center does not contain the scene projection for {field}."
            )

    for corners, bed in zip(reported["bed_corners"], annotations["beds"], strict=True):
        if not all(
            bounds_contain([bed["outer_x"], bed["outer_y"]], corner)
            for corner in corners
        ):
            raise ValueError(
                "The reviewed projected outer envelope cannot cover the bed."
            )
        lo, hi = cross_at(corners, bed["witness_y"])
        if not lo <= bed["inner_x"][0] <= bed["inner_x"][1] <= hi:
            raise ValueError(
                "The reviewed crossing interior extends outside the physical bed."
            )


def source(root: Path, _layout: Record, world: Record) -> Record:
    annotations = read_json(root / "observations.json")
    if annotations["selected_manifest_sha256"] != sha(
        (root / "inputs.json").read_bytes()
    ):
        raise ValueError("Pixel marks do not bind the selected original manifest.")
    measured = {}
    captures = {(c["variant"], c["view"]): c for c in world["captures"]}
    for variant, selected in original_images(root).items():
        if [image["view"] for image in selected] != list(CORE):
            raise ValueError(
                "The sufficiency proof requires the two bow crops and the intervening overview."
            )
        pictures = {i["view"]: load_rgb(image_path(root, i["path"])) for i in selected}
        shots = annotations["rgb"]
        left = color_at(pictures[1], shots["left_pot"])
        right = color_at(pictures[4], shots["right_pot"])
        bow_at(pictures[1], shots["left_bow"])
        bow_at(pictures[4], shots["right_bow"])
        codes = [
            [color_at(pictures[3], patch) for patch in pair]
            for pair in shots["overview_pots"]
        ]
        (active,) = [i for i, code in enumerate(codes) if code == [left, right]]
        findings = [
            [
                route_finding(start, annotations["arch_centers"][active], bed)
                for bed in annotations["beds"]
            ]
            for start in annotations["bench_centers"]
        ]
        check_projection(captures[variant, 3]["overview"], annotations)
        measured[variant] = {
            "target": active,
            "left": left,
            "right": right,
            "codes": codes,
            "findings": findings,
            "answer": "".join(
                label
                for label, rows in zip("ABCD", findings, strict=True)
                if all(r["kind"] != "hit" for r in rows)
            ),
            "originals": [row["sha256"] for row in selected],
        }

    return {"variants": measured, "annotations": annotations}


def source_annotations(selected_manifest: Path) -> Record:
    return {
        "selected_manifest_sha256": sha(selected_manifest.read_bytes()),
        "coordinate_system": "Native pixels of each original. The raised-bed, arch, and bench marks are in the overhead image's ground-plane chart.",
        "rgb": {
            "left_pot": [83, 855, 137, 907],
            "right_pot": [746, 855, 797, 907],
            "left_bow": [637, 26, 778, 147],
            "right_bow": [103, 26, 244, 147],
            "overview_pots": [
                [[x - 7, 309, x + 7, 324] for x in pair]
                for pair in [(159, 335), (387, 564), (616, 792), (845, 1021)]
            ],
        },
        "bench_centers": [[[x - 4, x + 4], [725, 734]] for x in (124, 435, 745, 1056)],
        "arch_centers": [[[x - 5, x + 5], [308, 316]] for x in (255, 478, 702, 925)],
        "beds": [
            {
                "name": "west",
                "outer_x": [482, 586],
                "outer_y": [381, 453],
                "inner_x": [499, 572],
                "witness_y": 418,
            },
            {
                "name": "east",
                "outer_x": [687, 759],
                "outer_y": [444, 532],
                "inner_x": [699, 745],
                "witness_y": 488,
            },
        ],
        "landmarks": {
            "bench_centers": "Midline of each colored seat's front edge, downward to the ground at the near end of the front supports. Start bands include the visible projected front-foot offset.",
            "arch_centers": "Midpoint of the gap between each pair of front post feet, touching the courtyard floor.",
            "beds": "Outer bounds encompass the bottom edges of raised masonry. The rear corners sit beneath the exposed rim thickness. The interior scan line is above the ground projection of the near edge and lies well within the two sides.",
        },
    }

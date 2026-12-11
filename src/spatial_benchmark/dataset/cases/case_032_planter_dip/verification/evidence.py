"""Calibrate independent native landmarks and interval-check the socket verdicts."""

from dataclasses import dataclass
from fractions import Fraction
from itertools import product
from math import ceil, floor
from pathlib import Path
from statistics import median
from typing import Self

import numpy as np
from numpy.typing import NDArray
from PIL import Image

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_032_planter_dip.layout import (
    OPTIONS,
    SOURCE,
    WORLDS,
)
from spatial_benchmark.dataset.packets.originals import original_images

UNIT = 1000
NATIVE_PAD = 3
COLORS = {
    "A": (166, 136, 98),
    "B": (97, 151, 135),
    "C": (197, 139, 99),
    "D": (97, 141, 184),
}
RGB = NDArray[np.int16]
Mask = NDArray[np.bool_]


@dataclass(frozen=True)
class Band:
    lo: Fraction
    hi: Fraction

    def __add__(self: Self, other: Self) -> Self:
        return Band(self.lo + other.lo, self.hi + other.hi)

    def __sub__(self: Self, other: Self) -> Self:
        return Band(self.lo - other.hi, self.hi - other.lo)

    def __mul__(self: Self, other: Self) -> Self:
        values = tuple(
            a * b for a, b in product((self.lo, self.hi), (other.lo, other.hi))
        )
        return Band(min(values), max(values))

    def __truediv__(self: Self, other: Self) -> Self:
        if other.lo <= 0:
            raise ValueError(
                "The image ruler or observed dimension has no positive lower bound."
            )
        return self * Band(1 / other.hi, 1 / other.lo)

    def tight(self: Self, another: Self) -> Self:
        lower = max(self.lo, another.lo)
        upper = min(self.hi, another.hi)
        if lower > upper:
            raise ValueError(
                "Two photographed rulers disagree under the orthographic setup."
            )
        return Band(lower, upper)

    def ints(self: Self) -> list[int]:
        return [floor(self.lo * UNIT), ceil(self.hi * UNIT)]

    def values(self: Self) -> list[float]:
        return list(map(float, (self.lo, self.hi)))


def band(point: Fraction, radius: int) -> Band:
    return Band(point - radius, point + radius)


def rgb(path: Path) -> RGB:
    return np.asarray(Image.open(path).convert("RGB"), dtype=np.int16)


def match(img: RGB, color: tuple[int, int, int], radius: int) -> Mask:
    return np.max(np.abs(img - np.array(color)), axis=-1) <= radius


def extent(mask: Mask, origin: int) -> tuple[Fraction, Fraction]:
    at = np.flatnonzero(mask) + origin
    if not at.size:
        raise ValueError("No photographed interior or solid face span.")
    return Fraction(2 * int(at[0]) - 1, 2), Fraction(2 * int(at[-1]) + 1, 2)


def ticks(line: RGB, origin: int, expected: int) -> list[Fraction]:
    dark = (line[:, 0] < 100) & (line[:, 1] < 106) & (line[:, 2] < 105)
    x = np.flatnonzero(dark) + origin
    runs = np.split(x, np.where(np.diff(x) > 1)[0] + 1)
    marks = [Fraction(int(v[0] + v[-1]), 2) for v in runs if len(v)]
    if len(marks) != expected:
        raise ValueError(
            f"Expected {expected} separated numbered five-centimetre marks: {marks}."
        )
    return marks


def scale(marks: list[Fraction], radius: int) -> Band:
    width = band(marks[-1], radius) - band(marks[0], radius)
    spacing = Fraction(50 * (len(marks) - 1))
    return width / Band(spacing, spacing)


def tank_marks(img: RGB) -> Record:
    horizontal = ticks(img[876, 141:1225], 141, 10)
    vertical = ticks(img[115:846, 1262], 115, 7)
    floor_pixels = match(img[100:860, 125:1240], (118, 138, 130), 0)
    left, right = extent(np.sum(floor_pixels, axis=0) > 410, 125)
    far, near = extent(np.sum(floor_pixels, axis=1) > 950, 100)
    return {
        "horizontal": horizontal,
        "vertical": vertical,
        "edges": [left, right, far, near],
    }


def liquid_mark(img: RGB) -> Record:
    fixed = ticks(img[90:805, 907], 90, 4)
    crop = img[120:910, 535:820]
    water = crop[..., 2] - crop[..., 0] > 43
    read = np.flatnonzero(np.sum(water, axis=1) > water.shape[1] * 0.75) + 120
    if len(read) == 0 or np.any(np.diff(read) > 1) or not 170 < read[0] < 735:
        raise ValueError(
            "Cannot locate the one continuous wet/dry boundary in the central glass."
        )
    vs = []
    for column in range(5, water.shape[1] - 5, 13):
        local_wet = np.flatnonzero(water[:, column]) + 120
        if len(local_wet) == 0:
            raise ValueError("A central glass column does not show the same boundary.")
        vs.append(int(local_wet[0]))
    if max(vs) - min(vs) > 2 or abs(median(vs) - read[0]) > 1:
        raise ValueError("Wet/dry edge is not a single stable horizontal meniscus.")
    return {
        "vertical": fixed,
        "meniscus": Fraction(2 * int(read[0]) - 1, 2),
        "central_column_edge_spread_px": max(vs) - min(vs),
    }


def stone_mark(img: RGB) -> Record:
    horizontal = ticks(img[766, 157:1412], 157, 8)
    vertical = ticks(img[:730, 105], 0, 5)
    crop = img[160:735, 150:1250]
    r, g, b = np.moveaxis(crop, 2, 0)
    face = (r - g >= 4) & (r - g < 17) & (g - b >= 6) & (g - b < 20) & (b > 108)
    x0, x1 = extent(np.sum(face[190:340], axis=0) > 120, 150)
    y0, y1 = extent(np.sum(face[:, 185:475], axis=1) > 230, 160)
    return {
        "horizontal": horizontal,
        "vertical": vertical,
        "edges": [x0, x1, y0, y1],
    }


def board_mark(img: RGB) -> Record:
    # The fence hides the left half of the zero mark. The four full numbered marks fix the scale.
    ruler_ticks = ticks(img[703, 420:1200], 420, 4)
    exact = match(img[190:350, 64:195], (164, 121, 76), 0)
    _, edge = extent(np.sum(exact, axis=0) > 148, 64)
    crop = img[465:534, 233:830]
    located = {}
    for letter, target_color in COLORS.items():
        shell = match(crop, target_color, 0)
        if shell.sum() < 1300:
            raise ValueError(f"Socket {letter} has no large visible ring.")
        x0, x1 = extent(shell.any(axis=0), 233)
        y0, y1 = extent(shell.any(axis=1), 465)
        if abs((x1 - x0) - (y1 - y0)) > 2:
            raise ValueError(f"Socket {letter} is not an unoccluded circular ring.")
        located[letter] = [(x0 + x1) / 2, (y0 + y1) / 2]
    heights = [y for _, y in located.values()]
    if max(heights) - min(heights) > 1:
        raise ValueError(
            "The fixture's measured socket centers do not agree on the same row."
        )
    return {"horizontal": ruler_ticks, "fence": edge, "centers": located}


def dimensions(row: Record, radius: int) -> tuple[Band, Band]:
    left, right, top, bottom = [band(value, radius) for value in row["edges"]]
    common_scale = scale(row["horizontal"], radius).tight(
        scale(row["vertical"], radius)
    )
    return (right - left) / common_scale, (bottom - top) / common_scale


def source_bands(marks: tuple[Record, ...], allowance: int) -> Record:
    tank, before, after, stone, board = marks
    tank_ld = dimensions(tank, allowance)
    stone_lh = dimensions(stone, allowance)
    fixed_scale = scale(before["vertical"], allowance).tight(
        scale(after["vertical"], allowance)
    )
    # Measured from the common camera; the fitted origin cancels from this difference.
    rise = (
        band(before["meniscus"], allowance) - band(after["meniscus"], allowance)
    ) / fixed_scale
    ruler = scale(board["horizontal"], allowance)
    pads = {
        key: (band(x, allowance) - band(board["fence"], allowance)) / ruler
        for key, (x, _) in board["centers"].items()
    }
    lengths = (*tank_ld, rise, *stone_lh)
    rounded = [entry.ints() for entry in lengths]
    # The kernel receives outward-rounded integer bands, so report margins on those same bands.
    lng, dep, delta, w, h = [
        Band(Fraction(lo, UNIT), Fraction(hi, UNIT)) for lo, hi in rounded
    ]
    solid = (lng * dep * delta) / (w * h)
    center = solid / Band(Fraction(2), Fraction(2))
    pads = {
        key: Band(Fraction(v.ints()[0], UNIT), Fraction(v.ints()[1], UNIT))
        for key, v in pads.items()
    }
    verdicts = nearest(center, pads)
    return {
        "readings_in_1000ths_mm": rounded,
        "socket_bands_in_1000ths_mm": [pads[key].ints() for key in OPTIONS],
        "center_offset_mm": center.values(),
        "hidden_stone_depth_mm": solid.values(),
        "option_margins_mm": verdicts,
        "answer": "".join(key for key, margin in verdicts.items() if margin > 0),
        "coordinate_allowance_px": allowance,
    }


def nearest(center: Band, pads: dict[str, Band]) -> dict[str, float]:
    results = {}
    two = Band(Fraction(2), Fraction(2))
    for key, pos in pads.items():
        gaps = []
        for label_code, rival in pads.items():
            if label_code == key:
                continue
            mid = (pos + rival) / two
            if pos.hi < rival.lo:
                gaps.append(mid - center)
            elif rival.hi < pos.lo:
                gaps.append(center - mid)
            else:
                raise ValueError("The uncertainties overlap at two different sockets.")
        minimum, excluded = min(v.lo for v in gaps), min(v.hi for v in gaps)
        if minimum <= 0 <= excluded:
            raise ValueError(f"Native marks do not resolve the {key} center.")
        results[key] = float(minimum if minimum > 0 else excluded)
    return results


def read_native(img: list[RGB]) -> tuple[Record, ...]:
    first, before, after, face, board = img
    return (
        tank_marks(first),
        liquid_mark(before),
        liquid_mark(after),
        stone_mark(face),
        board_mark(board),
    )


def serializable(value: object) -> object:
    if isinstance(value, Fraction):
        return float(value)
    if isinstance(value, dict):
        return {key: serializable(item) for key, item in value.items()}
    if isinstance(value, list):
        return [serializable(item) for item in value]
    return value


def compare(a: RGB, b: RGB) -> Record:
    delta = np.max(np.abs(a - b), axis=2)
    return {
        "peak": int(delta.max()),
        "changed_pixels": int(np.count_nonzero(delta)),
        "pixels_over_8": int(np.count_nonzero(delta > 8)),
        "mean_max_channel_delta": float(delta.mean()),
    }


def source(root: Path, layout: Record, world: Record) -> Record:
    originals = original_images(root)
    rendered = {(row["variant"], row["view"]): row for row in world["captures"]}
    reports: dict[str, Record] = {}
    base: list[RGB] = []
    base_marks: tuple[Record, ...] = ()
    for index, state in enumerate(WORLDS):
        frames = []
        hashes = []
        for role in SOURCE:
            if index == 0:
                item = originals["base"][role - 1]
                receipt = rendered["base", role]
                if item["view"] != role or item["sha256"] != receipt["sha256"]:
                    raise ValueError(
                        "The selected original order differs from the checked camera roles."
                    )
            else:
                receipt = rendered["base", 10 * index + role]
            path = root / receipt["path"]
            digest = sha(path.read_bytes())
            if digest != receipt["sha256"]:
                raise ValueError(f"Source raster changed since the render: {path}")
            frames.append(rgb(path))
            hashes.append(digest)

        pixels = read_native(frames)
        if index == 0:
            base = frames
            base_marks = pixels
        diffs = [compare(a, b) for a, b in zip(base, frames, strict=True)]
        if index:
            check_retained(
                index, frames, pixels, base_marks, diffs, rendered, root, originals
            )
        read = source_bands(pixels, NATIVE_PAD)
        wider = source_bands(pixels, NATIVE_PAD + 1)
        if (
            read["answer"] != layout["worlds"][state.name]["answer"]
            or read["answer"] != wider["answer"]
        ):
            raise ValueError(
                f"Native and exact displacement verdict differ in {state.name}: {read}."
            )
        reports[state.name] = {
            "reading": read,
            "wider": wider,
            "physical_role_hashes": hashes,
            "pixel_picks": [serializable(row) for row in pixels],
            "rgb_control": diffs,
        }
    return {"mode": "physical_volume", "unit_per_mm": UNIT, "states": reports}


def check_retained(
    index: int,
    frames: list[RGB],
    current: tuple[Record, ...],
    base: tuple[Record, ...],
    diffs: list[Record],
    rendered: dict[tuple[str, int], Record],
    root: Path,
    originals: dict[str, list[Record]],
) -> None:
    if diffs[index - 1]["pixels_over_8"] < 3500:
        raise ValueError(
            f"The omission {index} control does not change its measured role visibly."
        )
    for role, delta in enumerate(diffs, 1):
        if role != index and (
            current[role - 1] != base[role - 1] or delta["pixels_over_8"] > 8
        ):
            raise ValueError(
                f"Retained image {role} changed for completion {index}: {delta}."
            )
    if index == 3:
        for role, (image, item) in enumerate(
            zip(frames, originals["twin"], strict=True), 1
        ):
            receipt = rendered["twin", role]
            candidate = root / item["path"]
            if item["view"] != role or sha(candidate.read_bytes()) != receipt["sha256"]:
                raise ValueError(
                    "The selected alternate inputs differ from the fully rendered completion."
                )
            if not np.array_equal(image, rgb(candidate)):
                raise ValueError(
                    f"Alternate role {role} differs across separately rendered pools."
                )

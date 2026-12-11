"""Calibrate elevation bands from the original RGB marks and matched rack rails."""

from colorsys import rgb_to_hsv
from fractions import Fraction
from itertools import product
from math import ceil, floor
from pathlib import Path
from statistics import median

from PIL import Image

from spatial_benchmark.dataset.artifacts import read_json
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.archives.archived_case_006_water_transfer_bench.layout import (
    LETTERS,
    ORIGINALS,
)
from spatial_benchmark.dataset.packets.originals import original_images

Band = list[int]
TAGS = ("triangle", "ring")
RAIL_ERROR = 2
LEVEL_ERROR = 4
RIM_ERROR = 3
HEIGHT_ALLOWANCE_MM = 8
CAP_HUES = {
    "A": (0.0, 0.058),
    "B": (0.22, 0.48),
    "C": (0.49, 0.72),
    "D": (0.065, 0.195),
}


def corners(center: int, error: int) -> tuple[int, int]:
    return center - error, center + error


def band_at_y(pixel: int, error: int, datums: list[int], heights: list[int]) -> Band:
    lower_y, upper_y = datums
    lower_z, upper_z = heights
    if lower_y - upper_y <= 2 * RAIL_ERROR:
        raise ValueError("The marked rack rails leave no common elevation scale.")
    samples = [
        lower_z + Fraction((bottom - y) * (upper_z - lower_z), bottom - top)
        for bottom, top, y in product(
            corners(lower_y, RAIL_ERROR),
            corners(upper_y, RAIL_ERROR),
            corners(pixel, error),
        )
    ]
    return [
        floor(min(samples)) - HEIGHT_ALLOWANCE_MM,
        ceil(max(samples)) + HEIGHT_ALLOWANCE_MM,
    ]


def bound_rim(
    limits: dict[str, list[int]], datums: list[int], heights: list[int]
) -> Band:
    pixels = max(bottom - top for top, bottom in limits.values()) + 2 * RIM_ERROR
    min_span = datums[0] - datums[1] - 2 * RAIL_ERROR
    return [0, ceil(Fraction(pixels * (heights[1] - heights[0]), 2 * min_span))]


def check_mark_support(image: Image.Image, row: Record, shown: Record) -> None:
    if image.mode != "RGB" or tuple(shown["native_size"]) != image.size:
        raise ValueError("The annotations must describe the native RGB image.")
    if not row["support"].strip():
        raise ValueError("Each view requires a visible evidence description.")
    marks = row["marks"]
    view = row["view"]
    if not marks or any(
        max(abs(u - v) for u, v in zip(mark, shown["marks"][name], strict=True)) > 6
        for name, mark in marks.items()
    ):
        raise ValueError(
            "A raw mark does not register to the visible evaluated feature."
        )
    if view != 2:
        for name, (x, y) in marks.items():
            if not name.startswith("rail_"):
                continue
            strip = [sum(image.getpixel((x + u, y))) for u in range(-8, 9)]
            shoulder = [sum(image.getpixel((x + u, y + 6))) for u in range(-8, 9)]
            if median(strip) - median(shoulder) < 12:
                raise ValueError(
                    "A claimed datum seam is not visible against its rail."
                )
    if view == 1:
        for tag in TAGS:
            x, y = marks[tag]
            above = [image.getpixel((x + u, y - 14)) for u in range(-20, 21)]
            below = [image.getpixel((x + u, y + 14)) for u in range(-20, 21)]
            above_color = median(green - red for red, green, _ in above)
            below_color = median(green - red for red, green, _ in below)
            if below_color - above_color < 8:
                raise ValueError("The observed liquid transition is not visible.")
    elif view == 2:
        active = row.get("connected_feed")
        if active not in TAGS:
            raise ValueError("A visibly seated tagged hose must identify its supply.")
        spare = "ring" if active == "triangle" else "triangle"
        for tag in (*TAGS, "receiver"):
            x, y = marks[tag]
            pixels = [
                image.getpixel((x + u, y + v))
                for u in range(-4, 5)
                for v in range(-2, 3)
            ]
            tone = median(red - blue for red, _, blue in pixels)
            if (tag == spare and tone < 26) or (tag != spare and abs(tone) > 24):
                raise ValueError(
                    "The recorded socket colors do not distinguish both collars from the copper cap."
                )
    elif view == 3:
        for letter in LETTERS:
            x, y = marks[letter]
            hue, saturation, _ = rgb_to_hsv(
                *(component / 255 for component in image.getpixel((x, y)))
            )
            lo, hi = CAP_HUES[letter]
            if saturation < 0.12 or not lo <= hue <= hi:
                raise ValueError("A marked outlet lacks its recorded colored cap.")


def selected_bands(rows: dict[int, Record], heights: list[int]) -> Record:
    first, hose, last = (rows[i] for i in ORIGINALS)
    clear, caps = first["marks"], last["marks"]
    first_datum = [clear[f"rail_{height}"][1] for height in heights]
    last_datum = [caps[f"rail_{height}"][1] for height in heights]
    water = {
        tag: band_at_y(clear[tag][1], LEVEL_ERROR, first_datum, heights) for tag in TAGS
    }
    port = {
        label: band_at_y(caps[label][1], RIM_ERROR, last_datum, heights)
        for label in LETTERS
    }
    rim = {
        label: [caps[f"{label}_top"][1], caps[f"{label}_bottom"][1]]
        for label in LETTERS
    }
    radius = bound_rim(rim, last_datum, heights)
    connected = hose["connected_feed"]
    level = water[connected]
    wet = {p: level[0] - port[p][1] - radius[1] for p in LETTERS}
    unwet = {p: port[p][0] + radius[0] - level[1] for p in LETTERS}
    candidates = [
        p
        for p in LETTERS
        if wet[p] > 0
        and all(q == p or unwet[q] >= 0 or port[q][1] < port[p][0] for q in LETTERS)
    ]
    if len(candidates) != 1:
        raise ValueError(
            "The marked outlets and waterlines do not determine one answer."
        )
    return {
        "connected": connected,
        "water_bands_mm": water,
        "port_center_bands_mm": port,
        "opening_radius_band_mm": radius,
        "wet_margin_by_option_mm": wet,
        "unwet_margin_by_option_mm": unwet,
        "answer": candidates[0],
    }


def source(root: Path, geometry: Record, world: Record) -> Record:
    observations = read_json(root / "observations.json")
    if (
        not observations["common_frame"].strip()
        or not observations["public_hydraulics"].strip()
    ):
        raise ValueError("Missing the shared vertical or public fluid premises.")
    native = {(row["variant"], row["view"]): row for row in world["captures_inspected"]}
    measurements = {}
    for variant, images in original_images(root).items():
        if tuple(image["view"] for image in images) != ORIGINALS:
            raise ValueError(
                "The three source roles must occur in their released order."
            )
        rows = {}
        for image, row in zip(images, observations["frames"][variant], strict=True):
            view = image["view"]
            rendered = native[variant, view]
            if (
                row["view"] != view
                or row["sha256"] != image["sha256"]
                or rendered["sha256"] != image["sha256"]
            ):
                raise ValueError(
                    "The RGB annotation belongs to different source bytes."
                )
            shown = rendered["findings"]
            with Image.open(root / image["path"]) as raster:
                check_mark_support(raster, row, shown)
            rows[view] = row
        measurements[variant] = selected_bands(rows, geometry["rack_reference_heights"])
    return observations | {"bench_metrology": measurements}

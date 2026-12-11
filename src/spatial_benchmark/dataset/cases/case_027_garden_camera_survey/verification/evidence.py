"""Measure native opaque meshes in the selected RGBs and check matched controls."""

import json
from fractions import Fraction as F
from itertools import product
from math import ceil, floor
from pathlib import Path

import numpy as np
from PIL import Image

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_027_garden_camera_survey.layout import (
    OPTIONS,
    SOURCE,
    crossing,
)
from spatial_benchmark.dataset.packets.originals import VARIANTS, original_images

Raster = np.ndarray
Span = tuple[int, int]
XYBands = tuple[Span, Span]
Anchor = tuple[F, int]

ANCHOR_PAD = 1
FEATURE_PAD = 3
FULL_FACE = (-100, 100)
CENTER_FACE = (0, 0)
ROLE_MARKS = (
    "rim_east_endpoint_px",
    "rim_north_endpoint_px",
    "camera_center_px",
    "jamb_x_px",
)


def rgb(path: Path, expected: str) -> Raster:
    if sha(path.read_bytes()) != expected:
        raise ValueError(f"Survey frame hash changed: {path}.")
    with Image.open(path) as image:
        return np.asarray(image.convert("RGB"), dtype=np.int16)


def runs(mask: Raster, at_least: int) -> list[Span]:
    ids = np.flatnonzero(mask)
    return [
        (int(group[0]), int(group[-1]))
        for group in np.split(ids, np.flatnonzero(np.diff(ids) > 1) + 1)
        if len(group) >= at_least
    ]


def paint_tags(scan: Raster) -> Raster:
    r, g, b = scan.T
    return (
        (145 < r)
        & (r < 180)
        & (137 < g)
        & (g < 165)
        & (110 < b)
        & (b < 137)
        & (r - g < 15)
    )


def calibration(
    scan: Raster, coordinates: tuple[int, ...], min_width: int = 16
) -> tuple[Anchor, Anchor]:
    markers = runs(paint_tags(scan), min_width)
    if len(markers) != len(coordinates):
        raise ValueError(
            f"Expected {len(coordinates)} visible datum plates: {markers}."
        )
    origins = [F(left + right + 1, 2) for left, right in markers]
    first, last = (origins[0], coordinates[0]), (origins[-1], coordinates[-1])
    for mark, position in zip(origins[1:-1], coordinates[1:-1], strict=True):
        projected = first[0] + (last[0] - first[0]) * F(
            position - first[1], last[1] - first[1]
        )
        if abs(mark - projected) > 1.5:
            raise ValueError(
                "An intervening surveyed square fails the calibration fit."
            )
    return first, last


def coordinate(point: F, a: Anchor, b: Anchor) -> Span:
    candidate = []
    for origin, other, px in product(
        (a[0] - ANCHOR_PAD, a[0] + ANCHOR_PAD),
        (b[0] - ANCHOR_PAD, b[0] + ANCHOR_PAD),
        (point - FEATURE_PAD, point + FEATURE_PAD),
    ):
        candidate.append(a[1] + (b[1] - a[1]) * (px - origin) / (other - origin))

    return floor(min(candidate)), ceil(max(candidate))


def profile(image: Raster, role: int) -> tuple[list[F], XYBands]:
    scan = image[245].copy()
    coordinates = tuple(range(0, 10001, 1000))
    if role == 2:
        scan[:238] = 0
        coordinates = tuple(range(1000, 8001, 1000))
    frame = calibration(scan, coordinates)

    candidates = np.zeros(image.shape[1], dtype=np.int16)
    for y in range(204, 211):
        r, g, b = image[y].T
        candidates += (r > g + 24) & (g > b + 14)
    outline = runs(candidates >= 4, 100)
    if len(outline) != 1:
        raise ValueError(f"The isolated rim endpoints are not readable in view {role}.")
    left, right = outline[0]
    pixels = [F(left), F(right + 1)]
    return pixels, (coordinate(pixels[0], *frame), coordinate(pixels[1], *frame))


def mount_placement(image: Raster) -> tuple[list[list[F]], list[XYBands]]:
    x_frame = calibration(image[5], tuple(range(0, 10001, 1000)))
    y_scan = image[:, 87].copy()
    y_scan[:30] = 0
    y_scan[440:] = 0
    y_frame = calibration(y_scan, (-1000, -2000, -3000, -4000), 10)

    r, g, b = np.moveaxis(image, 2, 0)
    cap = (r > 161) & (r - g > 25) & (g - b > 56)
    cap[:, :120] = False
    cap[:, 1200:] = False
    cap[:30, :] = False
    spots = runs(np.any(cap, axis=0), 8)
    if len(spots) != 4:
        raise ValueError(f"Four distinct gold centers are needed: {spots}.")
    centers = []
    bounds = []
    for left, right in spots:
        rows, columns = np.where(cap[:, left : right + 1])
        u = F(left) + F(int(sum(columns)), len(columns)) + F(1, 2)
        v = F(int(sum(rows)), len(rows)) + F(1, 2)
        centers.append([u, v])
        bounds.append((coordinate(u, *x_frame), coordinate(v, *y_frame)))

    # The physical A, B, C, and D stamps are independently legible in this order
    # in every retained chart. Their offset below the gold caps is not used.
    return centers, bounds


def opening_edges(image: Raster) -> tuple[list[F], list[XYBands]]:
    frame = calibration(image[275], tuple(range(0, 10001, 1000)))
    tint_votes = np.zeros(image.shape[1], dtype=np.int16)
    for y in range(200, 213):
        r, g, b = image[y].T
        tint_votes += (r + 24 < g) & (r + 28 < b)
    tint_votes[:30] = 0
    tint_votes[-30:] = 0
    jambs = runs(tint_votes > 8, 3)
    if len(jambs) != 4:
        raise ValueError(f"Failed to isolate the four measured jamb faces: {jambs}.")
    vertices = []
    bounds = []
    for a, b in zip(jambs[::2], jambs[1::2], strict=True):
        left, right = F(a[1] + 1), F(b[0])
        vertices.extend([left, right])
        bounds.append((coordinate(left, *frame), coordinate(right, *frame)))
    return vertices, bounds


def project_corner(camera: XYBands, x: Span, y: Span, face: Span) -> Span:
    values = [
        crossing((cx, cy), (px, py), section)
        for cx, cy, px, py, section in product(*camera, x, y, face)
    ]
    return floor(min(values)), ceil(max(values))


def signs(
    full: list[Span], mid: list[Span], gap: XYBands
) -> tuple[Span, list[int | bool]]:
    left, right = gap
    inside = min(
        min(lo for lo, _ in full) - left[1],
        right[0] - max(hi for _, hi in full),
    )
    separation, i, beyond_right = max(
        (delta, corner, edge)
        for corner, (lo, hi) in enumerate(mid)
        for delta, edge in ((left[0] - hi, False), (lo - right[1], True))
    )
    return (inside, -separation), [i, beyond_right]


def certificate(
    east: XYBands, north: XYBands, mount_bands: list[XYBands], gaps: list[XYBands]
) -> tuple[str, Record]:
    readings = {}
    keep = []
    for option, mount in zip(OPTIONS, mount_bands, strict=True):
        through = [
            project_corner(mount, x, y, FULL_FACE) for x, y in product(east, north)
        ]
        at_center = [
            project_corner(mount, x, y, CENTER_FACE) for x, y in product(east, north)
        ]
        margins, witnesses = zip(*(signs(through, at_center, gap) for gap in gaps))
        if any(lo > 0 for lo, _ in margins):
            keep.append(option)
        elif any(hi >= 0 for _, hi in margins):
            raise ValueError(
                f"View evidence does not decide option {option}: {margins}."
            )
        readings[option] = {
            "margin_by_opening": list(margins),
            "rejection_witnesses": list(witnesses),
            "full_slab_corner_bands_mm": through,
            "center_section_corner_bands_mm": at_center,
        }
    return "".join(keep), readings


def check_readback(
    rim_x: list[F],
    rim_y: list[F],
    centers: list[list[F]],
    jambs: list[F],
    rows: list[Record],
) -> None:
    measured = [
        rim_x,
        rim_y,
        [v for point in centers for v in point],
        jambs,
    ]
    rendered = [
        [v[0] for v in rows[0]["findings"]["rim_edges_px"]],
        [v[0] for v in rows[1]["findings"]["rim_edges_px"]],
        [q for p in rows[2]["findings"]["mount_centers_px"] for q in p[:2]],
        [v[0] for v in rows[3]["findings"]["jamb_edges_px"]],
    ]
    for marks, expected in zip(measured, rendered, strict=True):
        if any(
            abs(float(v) - w) > FEATURE_PAD
            for v, w in zip(marks, expected, strict=True)
        ):
            raise ValueError(
                f"Independent RGB trace disagrees with render witness: {marks} versus {expected}."
            )


def read_packet(images: list[Raster], rows: list[Record]) -> Record:
    rim_x, east = profile(images[0], 1)
    rim_y, north = profile(images[1], 2)
    centers, mounts = mount_placement(images[2])
    jambs, gaps = opening_edges(images[3])
    answer, options = certificate(east, north, mounts, gaps)
    check_readback(rim_x, rim_y, centers, jambs, rows)

    return {
        "answer": answer,
        "original_sha256": [row["sha256"] for row in rows],
        "rim_east_endpoint_px": list(map(float, rim_x)),
        "rim_north_endpoint_px": list(map(float, rim_y)),
        "camera_center_px": [list(map(float, p)) for p in centers],
        "jamb_x_px": list(map(float, jambs)),
        "rim_east_endpoint_bands_mm": east,
        "rim_north_endpoint_bands_mm": north,
        "mount_center_bands_mm": mounts,
        "opening_side_bands_mm": gaps,
        "options": options,
    }


def rgb_residual(original: Raster, alternate: Raster) -> Record:
    if original.shape != alternate.shape:
        raise ValueError("A matched control changed camera dimensions.")
    pixels = np.abs(original - alternate).max(axis=2)
    return {
        "decoded_rgb_equal": not bool(np.any(pixels)),
        "peak_rgb_delta": int(pixels.max()),
        "mean_max_channel_delta": round(float(pixels.mean()), 8),
        "pixels_delta_at_least_10": int(np.count_nonzero(pixels >= 10)),
    }


def bind_selection(
    root: Path, receipt: dict[tuple[str, int], Record], variant: str
) -> list[Record]:
    selected = original_images(root)[variant]
    if [row["view"] for row in selected] != list(SOURCE):
        raise ValueError("Preserve the registered original order.")
    rows = [receipt[variant, i] for i in SOURCE]
    if any(
        (a["sha256"], a["path"]) != (b["sha256"], b["path"])
        for a, b in zip(rows, selected, strict=True)
    ):
        raise ValueError(
            "The public selected photographs differ from the render inspection."
        )
    return rows


def source(root: Path, _layout: Record, world: Record) -> Record:
    rows = {(r["variant"], r["view"]): r for r in world["captures"]}

    def decode(selected: list[Record]) -> list[Raster]:
        return [rgb(root / row["path"], row["sha256"]) for row in selected]

    readings = {}
    public = {}
    for variant in VARIANTS:
        selected = bind_selection(root, rows, variant)
        public[variant] = decode(selected)
        readings[variant] = read_packet(public[variant], selected)

    controls = {}
    for missing in SOURCE:
        alternate = [rows["base", missing * 4 + i] for i in SOURCE]
        images = decode(alternate)
        readings[f"omit-{missing}"] = reading = read_packet(images, alternate)
        differences = {}
        for role, base, other in zip(SOURCE, public["base"], images, strict=True):
            report = rgb_residual(base, other)
            changed = role == missing
            if (
                (changed and report["pixels_delta_at_least_10"] < 1500)
                or (not changed and report["peak_rgb_delta"] > 6)
                or (not changed and report["mean_max_channel_delta"] > 0.16)
            ):
                raise ValueError(
                    f"Unsupported retained or omitted role {missing}/{role}: {report}."
                )
            marks = ROLE_MARKS[role - 1]
            reference = np.asarray(readings["base"][marks])
            revised = np.asarray(reading[marks])
            drift = float(np.abs(reference - revised).max())
            if not changed and drift > 0.75:
                raise ValueError(
                    f"Retained source marks drifted in {missing}/{role}: {drift}px."
                )
            differences[str(role)] = report | {"source_mark_drift_px": drift}
        if reading["answer"] == readings["base"]["answer"]:
            raise ValueError("A kept view no longer has an answer-changing omission.")
        controls[str(missing)] = {
            "changed_answer": reading["answer"],
            "image_sha256": reading["original_sha256"],
            "comparison": differences,
        }

    evidence = {
        "method": "Native RGB palette boundaries and position marks in four independent survey charts.",
        "raster_error_px": {"anchor": ANCHOR_PAD, "feature": FEATURE_PAD},
        "screen_depth_envelope_mm": list(FULL_FACE),
        "public_premises": [
            "The two horizontal survey silhouettes are rectified and share the tagged grid with the mount and gate surveys.",
            "The rim is a horizontal, axis-aligned rectangle and the four target markers are 50 mm above its outer corners.",
            "The mount lens and all four target markers have the same height.",
            "The permanent opaque trellis runs within 100 mm of Y0 on either side, with both gaps straight through.",
        ],
        "readings": readings,
        "minimum_packet_audit": controls,
    }
    return json.loads(json.dumps(evidence))

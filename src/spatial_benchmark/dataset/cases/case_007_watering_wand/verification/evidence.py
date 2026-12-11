"""Bind checked native captures, optical interventions, and independent readings."""

from itertools import combinations
from json import dumps, loads
from math import ceil, floor
from fractions import Fraction
from pathlib import Path

import numpy as np

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_007_watering_wand.layout import (
    CHART_SIZE,
    OPT_SIZE,
    SOURCE,
    decode,
)
from spatial_benchmark.dataset.cases.case_007_watering_wand.verification.bounds import (
    LABELS,
    bead_positions,
    pixels,
    reading,
)
from spatial_benchmark.dataset.packets.originals import VARIANTS, original_images

SCALE = 10**6
Interval = tuple[int, int]
Plane = tuple[int, int, int, int]
FOCUS = dict(zip(SOURCE, "ADADB", strict=True))


def interval(bounds: Record, scale: int = 1000) -> Interval:
    return floor(bounds["lo"] * scale), ceil(bounds["hi"] * scale)


def quantized_rays(read: Record) -> list[Plane]:
    first, second = read["return_bands"]
    x0, y0 = map(interval, first["virtual_origin"])
    x1, y1 = map(interval, second["virtual_origin"])
    a, b = (interval(row["horizontal_slope"], SCALE) for row in (first, second))
    va, vb = (interval(row["vertical_slope"], SCALE) for row in (first, second))
    assert 0 < min(a[0], b[0], va[0], vb[0])
    z0 = 1500 * SCALE
    return [
        (-SCALE, -a[0], 0, -(SCALE * x0[0] + a[0] * y0[0])),
        (SCALE, a[1], 0, SCALE * x0[1] + a[1] * y0[1]),
        (-b[0], -SCALE, 0, -(SCALE * y1[0] + b[0] * x1[0])),
        (b[1], SCALE, 0, SCALE * y1[1] + b[1] * x1[1]),
        (0, -va[0], -SCALE, -(z0 + va[0] * y0[0])),
        (0, va[1], SCALE, z0 + va[1] * y0[1]),
        (-vb[0], 0, -SCALE, -(z0 + vb[0] * x1[0])),
        (vb[1], 0, SCALE, z0 + vb[1] * x1[1]),
    ]


def enclose(planes: list[Plane]) -> list[Interval]:
    vertices = []
    side = planes[:4]
    for (a, b, _, c), (d, e, _, f) in combinations(side, 2):
        det = a * e - b * d
        if det == 0:
            continue
        x = Fraction(c * e - b * f, det)
        y = Fraction(a * f - c * d, det)
        if all(g * x + h * y <= k for g, h, _, k in side):
            vertices.append((x, y))
    if len(vertices) < 3:
        raise ValueError(
            "The independent reflected returns do not bound a nondegenerate region."
        )
    x_values, y_values = zip(*vertices, strict=True)
    x_band = floor(min(x_values)), ceil(max(x_values))
    y_band = floor(min(y_values)), ceil(max(y_values))

    lower = []
    upper = []
    for a, b, c, cap in planes[4:]:
        extrema = [a * x + b * y for x in x_band for y in y_band]
        if c > 0:
            upper.append(ceil(Fraction(cap - min(extrema), c)))
        else:
            lower.append(floor(Fraction(cap - min(extrema), c)))
    return [x_band, y_band, (max(lower), min(upper))]


def read_native(root: Path, row: Record, role: int) -> np.ndarray:
    path = root / row["path"]
    if sha(path.read_bytes()) != row["sha256"]:
        raise ValueError(f"The raw original or control bytes changed: {path}.")
    image = pixels(path)
    expected = OPT_SIZE if role < 3 else CHART_SIZE
    if (image.shape[1], image.shape[0]) != expected:
        raise ValueError(f"The source size changed: {path}.")
    return image


def differences(a: np.ndarray, b: np.ndarray, changed: bool, optical: bool) -> Record:
    diff = np.abs(a.astype(np.int16) - b.astype(np.int16)).max(axis=2)
    peak = int(diff.max())
    notable = int((diff >= 10).sum())
    average = float(diff.mean())
    record = {
        "identical_rgb": peak == 0,
        "peak": peak,
        "mean_max_channel": average,
        "pixels_at_least_ten": notable,
    }
    if changed:
        if notable < 500:
            raise ValueError(
                "The intervention does not visibly change its nominated original."
            )
        return record
    if notable > 30 or average > 0.005 or peak > 20:
        raise ValueError(f"A private intervention leaks to a retained RGB: {record}.")
    if optical:
        p, q = map(bead_positions, (a, b))
        centers = [(r.min(axis=0) + r.max(axis=0)) / 2 for r in (p, q)]
        drift = float(np.linalg.norm(centers[0] - centers[1]))
        if drift > 0.25:
            raise ValueError("A matched image exposes a second optical correction.")
        record["center_shift_px"] = drift
    return record


def quantized_read(images: list[np.ndarray]) -> Record:
    record = reading(images)
    planes = quantized_rays(record)
    record["lean"] = {
        "planes": planes,
        "target": enclose(planes),
        "eyes": {
            tag: [interval(band) for band in eye]
            for tag, eye in record["eye_bands"].items()
        },
        "length": interval(record["tether_band_m"]),
    }
    return record


def source(root: Path, _geometry: Record, rendered: Record) -> Record:
    candidates = original_images(root)
    captures = {(row["variant"], row["view"]): row for row in rendered["captures"]}
    scenes = {}
    images = {}
    for variant in VARIANTS:
        originals = candidates[variant]
        if tuple(row["view"] for row in originals) != SOURCE:
            raise ValueError("The question requires all five roles in original order.")
        for row in originals:
            matched = captures[variant, row["view"]]
            if (row["sha256"], row["path"]) != (matched["sha256"], matched["path"]):
                raise ValueError("The original is not the inspected physical frame.")
        images[variant] = [
            read_native(root, row, role)
            for row, role in zip(originals, SOURCE, strict=True)
        ]
        scenes[variant] = quantized_read(images[variant])

    audits = {}
    for omit in SOURCE:
        rows = [captures["base", 5 + (omit - 1) * 5 + role] for role in SOURCE]
        frames = [
            read_native(root, row, role) for row, role in zip(rows, SOURCE, strict=True)
        ]
        key = f"omit{omit}"
        read = quantized_read(frames)
        if read["choices"][FOCUS[omit]]["outcome"] != "yes":
            raise ValueError(
                "The changed alternative lacks a resolved positive choice."
            )
        audits[key] = {
            str(role): differences(original, other, role == omit, role < 3)
            for role, original, other in zip(
                SOURCE, images["base"], frames, strict=True
            )
        }
        scenes[key] = read

    covers = {}
    for view_id in (31, 32):
        role, _, _ = decode("base", view_id)
        record = captures["base", view_id]
        cont = read_native(root, record, role)
        count = len(bead_positions(cont, minimum=0))
        if count or len(bead_positions(images["base"][role - 1])) < 500:
            raise ValueError(
                "The independent opaque intervention did not remove its own purple return."
            )
        covers[str(role)] = {"bead_pixels": count, "sha256": record["sha256"]}
    receipt = {
        "assumptions": [
            "Both hoods and rack share the same level numbered metre grid and tiled-floor zero.",
            "Each level hood looks in the signed floor direction from its brass foot to its blue stud.",
            "Each calibrated reticle measures the indicated horizontal and vertical offsets.",
            "The optical return uses the visible, flat reflecting face in the relevant surveyed plane.",
            "The source target is the shared violet bead center beyond each physical mirror return.",
            "The tether can use the full straight path from each marked eye to that center.",
        ],
        "readings": scenes,
        "matched_rgb": audits,
        "independent_opaque_covers": covers,
        "source_labels_sha256": sha(LABELS.read_bytes()),
    }

    return loads(dumps(receipt))

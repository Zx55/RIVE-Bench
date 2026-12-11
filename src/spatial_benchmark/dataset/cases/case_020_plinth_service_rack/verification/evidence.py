"""Bind native contact and chart readings and audit the four omission worlds."""

from pathlib import Path

import numpy as np
from PIL import Image

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_020_plinth_service_rack.layout import SOURCES
from spatial_benchmark.dataset.cases.case_020_plinth_service_rack.model import (
    BADGES,
    CHOICES,
)
from spatial_benchmark.dataset.cases.case_020_plinth_service_rack.verification.chart_reading import (
    POINT_READ_ERROR,
    chart,
    gauge_fit,
)
from spatial_benchmark.dataset.cases.case_020_plinth_service_rack.verification.contact_reading import (
    contacts,
)
from spatial_benchmark.dataset.packets.originals import VARIANTS, original_images


def image_data(root: Path, row: Record) -> np.ndarray:
    path = root / row["path"]
    if sha(path.read_bytes()) != row["sha256"]:
        raise ValueError(f"Selected frame or omission has changed: {path}.")
    with Image.open(path) as picture:
        if picture.mode != "RGB" or list(picture.size) != row["findings"]["image_size"]:
            raise ValueError(
                "Verification expects the native unannotated RGB camera output."
            )
        return np.asarray(picture, dtype=np.int16)


def badge(image: np.ndarray, point: list[float], radius: int) -> Record:
    x, y = map(round, point)
    patch = image[y - radius : y + radius + 1, x - radius : x + radius + 1].mean(axis=2)
    brightness = float(np.percentile(patch, 93))
    difference = brightness - float(np.percentile(patch, 12))
    if difference < 11:
        raise ValueError(
            f"Low visibility for a permanent equipment identifier at {point}."
        )
    return {
        "center_px": [x, y],
        "patch_radius": radius,
        "p93_minus_p12": round(difference, 3),
    }


def image_reading(root: Path, full: Record) -> Record:
    data = image_data(root, full)
    found = full["findings"]
    role = found["original"]
    if role <= 2:
        witness = {"contacts": contacts(data, found, role)}
        badges = [
            {
                **badge(
                    data, item["px"], 7 if item["mesh"].startswith("Roman") else 12
                ),
                "id": item["id"],
                "name": item["mesh"],
            }
            for item in found["badges"]
        ]
    else:
        witness = {"charts": chart(data, found, role == 4)}
        badges = [
            {
                **badge(data, row["badge_px"], 23),
                "id": i,
                "name": CHOICES[i] if role == 4 else BADGES[i],
            }
            for i, row in enumerate(found["charts"])
        ]
    return {
        "view": role,
        "sha256": full["sha256"],
        "badges": badges,
        "inspected_geometry": found,
        **witness,
    }


def only_selected(rows: list[Record]) -> int:
    choices = [row["index"] for row in rows if row["seated"]]
    if len(choices) != 1:
        raise ValueError(
            "A contact chain needs a uniquely visible seated member at each stage."
        )
    return choices[0]


def resolve_frames(frames: list[Record], world: Record) -> Record:
    top, lower, plates, gauges = frames
    support = only_selected(top["contacts"])
    shoe = only_selected(lower["contacts"][2 * support : 2 * support + 2])
    inspect = plates["charts"][shoe]
    options = {
        letter: gauge_fit(inspect, gauge)
        for letter, gauge in zip(CHOICES, gauges["charts"], strict=True)
    }
    verdicts = {letter: row["fits"] for letter, row in options.items()}
    if verdicts != world["verdicts"] or shoe != world["reached"]:
        raise ValueError(
            "Independent RGB contacts and fit intervals disagree with exact world truth."
        )
    return {
        "images": frames,
        "reached": shoe,
        "reached_badge": BADGES[shoe],
        "upper_pedestal_tag": "II" if support == 0 else "I",
        "options": options,
        "answer": "".join(letter for letter in CHOICES if verdicts[letter]),
    }


def compare(first: np.ndarray, second: np.ndarray) -> Record:
    delta = np.abs(first - second)
    pixel_delta = delta.max(axis=2)
    coords = np.argwhere(pixel_delta > 2)
    return {
        "max_channel_delta": int(pixel_delta.max()),
        "mean_abs_rgb": round(float(delta.mean()), 8),
        "changed_pixels": int(np.count_nonzero(pixel_delta)),
        "pixels_over_two": int(np.count_nonzero(pixel_delta > 2)),
        "pixels_over_six": int(np.count_nonzero(pixel_delta > 6)),
        "bbox_over_two_xyxy": [
            int(coords[:, 1].min()),
            int(coords[:, 0].min()),
            int(coords[:, 1].max()),
            int(coords[:, 0].max()),
        ]
        if coords.size
        else None,
    }


def audit_control(
    root: Path, original: list[Record], alternate: list[Record], omitted: int
) -> list[Record]:
    outputs = []
    for i, a, b in zip(SOURCES, original, alternate, strict=True):
        if a["camera"] != b["camera"]:
            # Names differ between the pool's view roster and private views.
            keys = {
                "matrix_world",
                "ortho_scale",
                "projection",
                "resolution",
                "intrinsics",
            }
            if any(a["camera"].get(k) != b["camera"].get(k) for k in keys):
                raise ValueError("Omission camera does not match its base photograph.")
        delta = compare(image_data(root, a), image_data(root, b))
        retained = i != omitted
        if retained and (
            delta["max_channel_delta"] > 6 or delta["mean_abs_rgb"] > 0.025
        ):
            raise ValueError(
                f"Retained visual evidence leaked at omit-{omitted} view {i}: {delta}."
            )
        if not retained and delta["pixels_over_six"] < 500:
            raise ValueError(f"Missing observable change in the omitted original {i}.")
        outputs.append(
            delta
            | {
                "view": i,
                "retained": retained,
                "original_sha256": a["sha256"],
                "control_sha256": b["sha256"],
            }
        )
    return outputs


def source(root: Path, geometry: Record, archive: Record) -> Record:
    rows = {(row["variant"], row["view"]): row for row in archive["captures_inspected"]}
    images = original_images(root)
    full = {}
    readings = {}
    for variant in VARIANTS:
        full[variant] = [rows[variant, i] for i in SOURCES]
        if [row["view"] for row in images[variant]] != list(SOURCES):
            raise ValueError(
                "Expected the selected four observations in fixed question order."
            )
        for manifest, raw in zip(images[variant], full[variant], strict=True):
            if manifest["sha256"] != raw["sha256"] or manifest["path"] != raw["path"]:
                raise ValueError("RGB source and evaluated mesh receipts disagree.")
        state = geometry["worlds"]["base" if variant == "base" else "omit-2"]
        readings[variant] = resolve_frames(
            [image_reading(root, row) for row in full[variant]], state
        )

    omissions = {}
    for i in SOURCES:
        key = f"omit-{i}"
        state = geometry["worlds"][key]
        alternate = [rows["base", 10 * i + j] for j in SOURCES]
        pairs = audit_control(root, full["base"], alternate, i)
        alternate_reading = resolve_frames(
            [image_reading(root, row) for row in alternate], state
        )
        if alternate_reading["answer"] == readings["base"]["answer"]:
            raise ValueError(
                "Each omitted original must allow a physically different answer."
            )
        omissions[key] = {"pairs": pairs, **alternate_reading}
    return {
        "state_model": "Binary native-profile gap intervals and calibrated signed planar charts.",
        "semantics": "The public depth and outside-body clearance premise is checked against the modelled hardware.",
        "point_coordinate_pixel_error": POINT_READ_ERROR,
        "readings": readings,
        "omission_worlds": omissions,
    }

"""Measure native RGB parts before transferring the face through the paired fasteners."""

from math import ceil, floor, pi, sqrt
from pathlib import Path

import numpy as np
from numpy.typing import NDArray
from PIL import Image
from scipy.ndimage import find_objects, label, maximum_filter1d, minimum_filter1d

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_024_print_jig.layout import (
    EXPECTED,
    SOURCE,
)
from spatial_benchmark.dataset.packets.originals import original_images

Array = NDArray[np.int16]
Mask = NDArray[np.bool_]
Box = tuple[int, int, int, int]
UNIT = 29_000
PAD = 3
ANCHOR_PAINT = ((197, 157, 69), (157, 175, 182))
PAD_COLORS = {
    "A": (111, 139, 81),
    "B": (168, 66, 57),
    "C": (63, 116, 154),
    "D": (190, 153, 90),
}


def rgb(path: Path) -> Array:
    return np.asarray(Image.open(path).convert("RGB"), dtype=np.int16)


def near_color(img: Array, value: tuple[int, int, int], tolerance: int = 9) -> Mask:
    return np.max(np.abs(img - np.array(value)), axis=-1) <= tolerance


def regions(mask: Mask, minimum: int) -> list[Box]:
    marked, _ = label(mask)
    boxes = []
    for index, extent in enumerate(find_objects(marked), 1):
        if extent is None or np.count_nonzero(marked[extent] == index) < minimum:
            continue
        ys, xs = extent
        boxes.append((xs.start, xs.stop, ys.start, ys.stop))
    return boxes


def identify(img: Array, box: Box, color: tuple[int, int, int], minimum: int) -> Box:
    x0, x1, y0, y1 = box
    candidates = regions(near_color(img[y0:y1, x0:x1], color), minimum)
    if len(candidates) != 1:
        raise ValueError(
            f"Expected one large connected cue of color {color}: {candidates}."
        )
    a, b, c, d = candidates[0]
    return (x0 + a, x0 + b, y0 + c, y0 + d)


def center(box: Box) -> complex:
    x0, x1, y0, y1 = box
    return complex((x0 + x1) / 2, -(y0 + y1) / 2)


def complex_pair(z: complex) -> list[float]:
    return [z.real, z.imag]


def crank(img: Array) -> Record:
    axle = center(identify(img, (218, 398, 395, 552), (148, 157, 156), 13_000))
    grip = center(identify(img, (572, 681, 413, 539), ANCHOR_PAINT[0], 3_000))
    arm = grip - axle
    fan = {}
    for sign in (-1, 1):
        matches = []
        for turn in (pi / 6, pi / 4, pi / 3):
            mark = axle + arm * np.exp(1j * sign * turn)
            x, y = round(mark.real), round(-mark.imag)
            patch = img[y - 7 : y + 8, x - 7 : x + 8]
            matches.append(float((patch.max(axis=-1) < 65).mean()))
        fan[sign] = matches
    active = [sign for sign, visible in fan.items() if min(visible) > 0.94]
    if len(active) != 1 or max(fan[-active[0]]) > 0.03:
        raise ValueError(f"The dark open slot does not isolate one signed turn: {fan}.")
    return {
        "ccw_above": active[0] == 1,
        "drive_axis_px": complex_pair(axle),
        "handle_px": complex_pair(grip),
        "arc_dark_support": fan[1],
        "opposed_arc_dark_support": fan[-1],
    }


def read_tooth_count(img: Array, box: Box, color: tuple[int, int, int]) -> int:
    x0, x1, y0, y1 = box
    p = center(box)
    r = ((x1 - x0) + (y1 - y0)) / 4 - 6
    theta = np.linspace(0, 2 * pi, 1800, endpoint=False)
    xs = np.floor(p.real + r * np.cos(theta)).astype(int)
    ys = np.floor(-p.imag + r * np.sin(theta)).astype(int)
    found = near_color(img[ys, xs], color)
    # Ignore short antialias islands and gaps along a sampled tooth flank.
    closed = minimum_filter1d(maximum_filter1d(found, 7, mode="wrap"), 7, mode="wrap")
    stable = maximum_filter1d(minimum_filter1d(closed, 9, mode="wrap"), 9, mode="wrap")
    spectrum = abs(np.fft.rfft(stable.astype(float)))[20:55]
    greatest = int(np.argmax(spectrum))
    competitors = spectrum[np.arange(20, 55) % (20 + greatest) != 0]
    if spectrum[greatest] < 2 * competitors.max():
        raise ValueError("The photographed gear has no single stable tooth period.")
    return 20 + greatest


def drivetrain(img: Array) -> Record:
    gear_tones = ((181, 144, 79), (148, 157, 156))
    colored = []
    for color in gear_tones:
        mask = near_color(img, color)
        mask[:170, :] = False
        mask[890:, :] = False
        boxes = regions(mask, 15_000)
        colored.extend((box, color) for box in boxes)
    colored.sort(key=lambda item: center(item[0]).real)
    if len(colored) not in (3, 4) or [c == gear_tones[0] for _, c in colored] != [
        i in (0, len(colored) - 1) for i in range(len(colored))
    ]:
        raise ValueError(f"The train lacks two distinctive end gears: {colored}.")
    counts = [read_tooth_count(img, b, c) for b, c in colored]
    if not all(20 <= teeth <= 50 for teeth in counts) or counts[0] != counts[-1]:
        raise ValueError(
            f"Cannot confirm equal end gears from the exposed teeth: {counts}."
        )
    cap = max(
        abs(center(a).imag - center(b).imag)
        for (a, _), (b, _) in zip(colored[:-1], colored[1:], strict=True)
    )
    if cap > 3:
        raise ValueError("The accepted one-axis tooth train is no longer visible.")
    for (a, _), (b, _) in zip(colored[:-1], colored[1:], strict=True):
        if not 15 < a[1] - b[0] < 38:
            raise ValueError(
                "Adjacent visible tooth envelopes fail the engagement check."
            )
    return {
        "tooth_counts": counts,
        "external_meshes": len(counts) - 1,
        "gear_body_boxes": [list(b) for b, _ in colored],
    }


def anchors(img: Array, part: int) -> tuple[complex, complex]:
    windows = (
        ((110, 235, 55, 175), (1110, 1220, 855, 980))
        if part == 3
        else ((1130, 1260, 895, 1010), (140, 260, 85, 208))
    )
    first, second = (
        center(identify(img, window, color, 1400))
        for window, color in zip(windows, ANCHOR_PAINT, strict=True)
    )
    return first, second


def raised_arm(img: Array) -> Record:
    screw_pair = anchors(img, 3)
    axle = center(identify(img, (640, 735, 482, 591), (148, 157, 156), 900))
    face_box = identify(img, (850, 1150, 168, 605), (168, 90, 65), 900)
    x0, x1, y0, y1 = face_box
    if abs((x1 - x0) - (y1 - y0)) > 2:
        raise ValueError("RGB does not protect the full circular face envelope.")
    return {
        "anchors": list(map(complex_pair, screw_pair)),
        "axis": complex_pair(axle),
        "tip": complex_pair(center(face_box)),
        "horizontal_radius_px": (x1 - x0) / 2,
        "vertical_radius_px": (y1 - y0) / 2,
    }


def fixture(img: Array) -> Record:
    screw_pair = anchors(img, 4)
    boundaries = {}
    for name, color in PAD_COLORS.items():
        boxes = regions(near_color(img, color), 22_000)
        if len(boxes) != 1:
            raise ValueError(
                f"Cannot bind the footprint of physical pad {name}: {boxes}."
            )
        x0, x1, y0, y1 = boxes[0]
        boundaries[name] = [x0, x1, -y1, -y0]
    return {"anchors": list(map(complex_pair, screw_pair)), "pads": boundaries}


def enclose(value: float, error: float) -> list[int]:
    return [floor((value - error) * UNIT), ceil((value + error) * UNIT)]


def bounds(arm: Record, plate: Record, tolerance: int) -> Record:
    """Allow arbitrary orientation within the two photographed mark boxes."""
    u, v = (complex(*raw) for raw in arm["anchors"])
    a, b = (complex(*raw) for raw in plate["anchors"])
    pivot, tip = (complex(*arm[name]) for name in ("axis", "tip"))
    eps = sqrt(2) * tolerance
    assert abs(v - u) > 2 * eps
    ratio = (b - a) / (v - u)
    ratio_err = 2 * eps * (1 + abs(ratio)) / (abs(v - u) - 2 * eps)
    initial_offset = ratio * (tip - pivot)

    # Two marks determine the planar similarity. Center inference may use the closer
    # mark because either mark and the same ratio describe the same exact transform.
    shift = a + ratio * (pivot - u)
    pivot_err = (
        eps
        + 2 * eps * abs(ratio)
        + ratio_err * (min(abs(pivot - u), abs(pivot - v)) + 2 * eps)
    )
    offset_err = 2 * eps * abs(ratio) + ratio_err * (abs(tip - pivot) + 2 * eps)
    radius = (arm["horizontal_radius_px"] + arm["vertical_radius_px"]) / 2
    radius_err = abs(ratio) * tolerance + ratio_err * (radius + tolerance)
    # Chord displacement from a possible two-degree end-stop/gear play deviation.
    end_err = (abs(initial_offset) + offset_err) * pi / 90
    pad_boxes = {}
    for name, sides in plate["pads"].items():
        pad_boxes[name] = [enclose(value, tolerance) for value in sides]
    return {
        "axis_x": enclose(shift.real, pivot_err),
        "axis_y": enclose(shift.imag, pivot_err),
        "start_dx": enclose(initial_offset.real, offset_err),
        "start_dy": enclose(initial_offset.imag, offset_err),
        "radius": enclose(radius * abs(ratio), radius_err),
        "stop_dx": enclose(0, end_err),
        "stop_dy": enclose(0, end_err),
        "pad_edges": pad_boxes,
        "similarity": complex_pair(ratio),
        "per_coordinate_px": tolerance,
    }


def endpoint(e: Record, output_ccw: bool) -> tuple[list[int], list[int]]:
    x, y, dx, dy = (e[key] for key in ("axis_x", "axis_y", "start_dx", "start_dy"))
    first, second = ([-dy[1], -dy[0]], dx) if output_ccw else (dy, [-dx[1], -dx[0]])
    return (
        [sum(values) for values in zip(x, first, e["stop_dx"], strict=True)],
        [sum(values) for values in zip(y, second, e["stop_dy"], strict=True)],
    )


def choices(e: Record, ccw: bool) -> Record:
    x, y = endpoint(e, ccw)
    rhi = e["radius"][1]
    answer = []
    ordered = {}
    for name, pads in e["pad_edges"].items():
        left, right, low, high = pads
        includes = [
            x[0] - rhi - left[1],
            right[0] - x[1] - rhi,
            y[0] - rhi - low[1],
            high[0] - y[1] - rhi,
        ]
        excludes = [
            left[0] - x[1] - rhi,
            x[0] - rhi - right[1],
            low[0] - y[1] - rhi,
            y[0] - rhi - high[1],
        ]
        if min(includes) > 0:
            answer.append(name)
        elif max(excludes) <= 0:
            raise ValueError(f"Cannot separate the stamped face and pad {name}.")
        ordered[name] = {
            "fully_inside": min(includes) > 0,
            "minimum_containment_units": min(includes),
            "separating_axis_clearance_units": max(excludes),
        }
    if len(answer) != 1:
        raise ValueError(f"No unique containment verdict: {ordered}.")
    return {"answer": answer[0], "option_intervals": ordered, "end_xy": [x, y]}


def compare(a: Array, b: Array) -> Record:
    delta = np.max(np.abs(a - b), axis=2)
    return {"max": int(delta.max()), "pixels_over_8": int(np.count_nonzero(delta > 8))}


def source(root: Path, layout: Record, world: Record) -> Record:
    chosen = original_images(root)
    row_by_view = {(row["variant"], row["view"]): row for row in world["captures"]}
    results = {}
    comparison = {}
    ordinary_images: list[Array] = []
    for index, name in enumerate(EXPECTED):
        selected = "base" if index == 0 else "twin"
        records = []
        for role in SOURCE:
            if index < 2:
                item = chosen[selected][role - 1]
                if item["view"] != role:
                    raise ValueError(
                        "Drive, gear, raised arm and pad plate order changed."
                    )
                receipt = row_by_view[selected, role]
                path = root / item["path"]
            else:
                receipt = row_by_view["base", 10 * index + role]
                path = root / receipt["path"]
            if sha(path.read_bytes()) != receipt["sha256"]:
                raise ValueError(f"Capture {path} does not match its original bytes.")
            records.append((path, receipt["sha256"]))

        images = [rgb(path) for path, _ in records]
        if index == 0:
            ordinary_images = images
        else:
            rows = [compare(a, b) for a, b in zip(ordinary_images, images, strict=True)]
            for role, row in enumerate(rows, 1):
                if role == index and row["pixels_over_8"] < 1500:
                    raise ValueError(f"Replacement lacks a readable change in {name}.")
                if role != index and row["max"] > 1:
                    raise ValueError(
                        f"Retained image {role} changes under {name}: {row}."
                    )
            comparison[name] = rows

        a, b, arm, pads = (
            crank(images[0]),
            drivetrain(images[1]),
            raised_arm(images[2]),
            fixture(images[3]),
        )
        ccw = a["ccw_above"] == (b["external_meshes"] % 2 == 0)
        declared = bounds(arm, pads, PAD)
        result = choices(declared, ccw)
        wider = choices(bounds(arm, pads, PAD + 1), ccw)
        if (
            result["answer"] != wider["answer"]
            or result["answer"] != layout["worlds"][name]["answer"]
        ):
            raise ValueError(
                f"Exact and observed full footprint verdicts differ for {name}."
            )
        results[name] = {
            "crank": a,
            "drive": b,
            "arm": arm,
            "plate": pads,
            "view_sha256": [digest for _, digest in records],
            "envelope": declared,
            "nominal_output_ccw": ccw,
            **result,
            "extra_pixel": wider,
        }

    return {
        "readings": results,
        "matched_controls": comparison,
        "scope": "Above the bench, an external gear train with equal end wheels, direct keyed mounting, observed stop polarity, two fixed fasteners per view, per-mark ±3 px and ±2° drive drift, one rigid circular face and the entire photographed pad boundaries.",
    }

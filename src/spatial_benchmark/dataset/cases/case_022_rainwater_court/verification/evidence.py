"""Digest-bound native RGB metrology and physically matched omission checks."""

from fractions import Fraction
from itertools import product
import json
from math import ceil, floor
from pathlib import Path

import numpy as np
from numpy.typing import NDArray
from PIL import Image
from scipy import ndimage

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_022_rainwater_court.layout import (
    COLLARS,
    OPTIONS,
    ORIGINALS,
    PALETTE,
    SIZE,
    STAGES,
)
from spatial_benchmark.dataset.packets.originals import VARIANTS, original_images

Pixels = NDArray[np.uint8]
Mask = NDArray[np.bool_]
XY = list[float]
Band = list[int]
COLLECTED = tuple(f"omit_{i}" for i in ORIGINALS)


def load(root: Path, record: Record) -> Pixels:
    path = root / record["path"]
    if sha(path.read_bytes()) != record["sha256"]:
        raise ValueError(f"The native original digest differs at {path}.")
    with Image.open(path) as image:
        if image.size != SIZE:
            raise ValueError(f"Unexpected native shape at {path}.")
        return np.array(image.convert("RGB"), dtype=np.uint8)


def matches(image: Pixels, paint: str, tolerance: int = 8) -> Mask:
    expected = tuple(int(PALETTE[paint][i : i + 2], 16) for i in (0, 2, 4))
    return np.max(np.abs(image.astype(np.int16) - expected), axis=2) <= tolerance


def particles(image: Pixels, paint: str, minimum: int = 30) -> list[tuple[XY, int]]:
    mask = matches(image, paint, 15 if paint == "lower" else 8)
    ids, _ = ndimage.label(mask, np.ones((3, 3)))
    counts = np.bincount(ids.ravel())
    keep = np.flatnonzero(counts[1:] >= minimum) + 1
    centers = ndimage.center_of_mass(mask, ids, keep)
    return [
        ([x + 0.5, y + 0.5], int(counts[i]))
        for (y, x), i in zip(centers, keep, strict=True)
    ]


def center(image: Pixels, paint: str) -> XY:
    marks = particles(image, paint)
    if not marks:
        raise ValueError(f"Missing painted survey witness {paint}.")
    strongest, weights = zip(*marks, strict=True)
    return [
        float(np.average([mark[i] for mark in strongest], weights=weights))
        for i in (0, 1)
    ]


def gauge(image: Pixels) -> tuple[float, list[XY]]:
    selected = [
        entry[0]
        for entry in sorted(
            particles(image, "gauge"), key=lambda part: part[1], reverse=True
        )[:2]
    ]
    if (
        len(selected) != 2
        or abs(selected[0][0] - selected[1][0]) > 3
        or abs(selected[0][1] - selected[1][1]) < 150
    ):
        raise ValueError(f"Invalid one-metre mark pair: {selected}.")
    return abs(selected[0][1] - selected[1][1]), selected


def bands(low: float, high: float, pitch: float, pad: int) -> Band:
    numerator = Fraction(str(low - high))
    divisor = Fraction(str(pitch))
    r = [
        1000 * (numerator + e) / (divisor + d)
        for e, d in product((-2 * pad, 2 * pad), repeat=2)
    ]
    return [floor(min(r)), ceil(max(r))]


def top_edges(
    image: Pixels, paint: str, anchors: tuple[str, ...], minimum: int
) -> dict[str, XY]:
    mask = matches(image, paint)
    groups, _ = ndimage.label(mask, np.ones((3, 3)))
    widths = np.bincount(groups.ravel())
    candidates = np.flatnonzero(widths[1:] >= minimum) + 1
    if len(candidates) != len(anchors):
        raise ValueError(
            f"Expected {len(anchors)} separate {paint} strokes, found {len(candidates)}."
        )
    native = []
    for identifier in candidates:
        y, x = np.where(groups == identifier)
        if (x.max() - x.min()) < 16:
            raise ValueError(f"Too narrow {paint} observation.")
        # The color exposed through the circular aperture reaches its inner top.
        if paint == "opening":
            support_at_top = x[y <= y.min() + 2]
            if len(support_at_top) < 4:
                raise ValueError("Inner rim edge only has isolated pixels.")
        native.append([float(np.median(x)) + 0.5, float(y.min()) + 0.5])
    return dict(zip(anchors, sorted(native), strict=True))


def stripe_binding(image: Pixels, stage: int) -> Record:
    incoming, outgoing = STAGES[stage]
    starts = {name: center(image, name) for name in incoming}
    ends = {name: center(image, name) for name in outgoing}
    begin = round(max(x for x, _ in starts.values()) + 23)
    finish = round(min(x for x, _ in ends.values()) - 23)
    low = floor(min(y for _, y in (*starts.values(), *ends.values())) - 16)
    high = ceil(max(y for _, y in (*starts.values(), *ends.values())) + 16)
    region = matches(image[low:high, begin : finish + 1], "trace", 11)
    components, _ = ndimage.label(region, np.ones((3, 3)))
    leads = (set(components[:, 0]) & set(components[:, -1])) - {0}
    if len(leads) != 1 or finish - begin < 550:
        raise ValueError(
            f"Stage {stage + 1} lacks one main foreground stripe across the frame."
        )
    cord = components == next(iter(leads))
    broad = [int(np.count_nonzero(column)) for column in cord.T]
    if min(broad) <= 1:
        raise ValueError(
            "The connected native route is supported by fewer than two pixels per column."
        )
    medians = [
        float(np.median(np.where(cord[:, column])[0])) + low + 0.5
        for column in (0, cord.shape[1] - 1)
    ]
    picked = []
    guard = []
    for where, expected in zip(medians, (starts, ends), strict=True):
        d = sorted((abs(where - y), name) for name, (_, y) in expected.items())
        if d[0][0] > 13 or d[1][0] - d[0][0] < 100:
            raise ValueError(
                "The visible stripe does not meet the expected observed end tag."
            )
        picked.append(d[0][1])
        guard.append(d[1][0] - d[0][0])
    before, after = picked
    other_in = incoming[1 - incoming.index(before)]
    other_out = outgoing[1 - outgoing.index(after)]
    return {
        "inlet_tags_px": starts,
        "outlet_tags_px": ends,
        "visible_stripe_columns": len(broad),
        "narrowest_stripe_width_px": min(broad),
        "end_tag_separation_px": min(guard),
        "pipe_bijection": {before: after, other_in: other_out},
        "swapped": incoming.index(before) != outgoing.index(after),
    }


def covered_binding(wide: Pixels, detail: Pixels) -> Record:
    incoming, outgoing = STAGES[1]
    starts = {tag: center(wide, tag) for tag in incoming}
    ends = {tag: center(wide, tag) for tag in outgoing}
    left = sorted(starts, key=lambda tag: starts[tag][1])
    right = sorted(ends, key=lambda tag: ends[tag][1])
    x = round(sum(mark[0] for mark in (*starts.values(), *ends.values())) / 4)
    top = floor(min(mark[1] for mark in (*starts.values(), *ends.values()))) - 12
    bottom = ceil(max(mark[1] for mark in (*starts.values(), *ends.values()))) + 12
    if matches(wide[top:bottom, x - 24 : x + 24], "trace", 11).any():
        raise ValueError("The covered bank exposes a tracer through the guard.")
    width = detail.shape[1]
    begin, end = round(0.10 * width), round(0.90 * width)
    height = detail.shape[0]
    y0, y1 = round(0.25 * height), round(0.75 * height)
    native = matches(detail[y0:y1, begin : end + 1], "trace", 11)
    labels, _ = ndimage.label(native, np.ones((3, 3)))
    leads = (set(labels[:, 0]) & set(labels[:, -1])) - {0}
    if not 1 <= len(leads) <= 2:
        raise ValueError("The uncovered pipe chart lacks a spanning stripe.")

    link = {}
    for lead in leads:
        cord = labels == lead
        if cord.sum(axis=0).min() < 2:
            raise ValueError("The uncovered stripe is not continuously readable.")
        ranks = []
        for column in (0, labels.shape[1] - 1):
            stripe_centers = sorted(
                float(np.median(np.where(labels[:, column] == run)[0]))
                for run in set(labels[:, column]) - {0}
            )
            if len(stripe_centers) != 2 or stripe_centers[1] - stripe_centers[0] < 160:
                raise ValueError("The close-up does not separate the two pipe levels.")
            component = float(np.median(np.where(cord[:, column])[0]))
            ranks.append(stripe_centers.index(component))
        link[left[ranks[0]]] = right[ranks[1]]
    if len(link) == 1:
        start, end_tag = next(iter(link.items()))
        link[next(tag for tag in left if tag != start)] = next(
            tag for tag in right if tag != end_tag
        )
    if set(link) != set(incoming) or set(link.values()) != set(outgoing):
        raise ValueError("The near survey and covered bank do not give a bijection.")
    return {
        "inlet_tags_px": starts,
        "outlet_tags_px": ends,
        "uncovered_detail_columns": [begin, end],
        "pipe_bijection": link,
        "swapped": link[incoming[0]] == outgoing[1],
    }


def water_bounds(images: list[Pixels], allowance: int) -> Record:
    water = top_edges(images[0], "water", ("red", "cream"), 1200)
    upper = center(images[0], "upper")
    reference_pitch, reference_ticks = gauge(images[0])
    suppliers = {
        name: bands(upper[1], mark[1], reference_pitch, allowance)
        for name, mark in water.items()
    }
    height_ref = images[4]
    terrace_upper, terrace_lower = (
        center(height_ref, "upper"),
        center(height_ref, "lower"),
    )
    transfer_pitch, transfer_ticks = gauge(height_ref)
    interval = bands(terrace_lower[1], terrace_upper[1], transfer_pitch, allowance)
    return {
        "sources": suppliers,
        "offset": interval,
        "water_marks_px": water,
        "upper_sill_px": upper,
        "source_ticks_px": reference_ticks,
        "terrace_sills_px": [terrace_upper, terrace_lower],
        "terrace_ticks_px": transfer_ticks,
    }


def rim_bounds(images: list[Pixels], allowance: int) -> Record:
    rims, bounds_all, rim_cues = {}, {}, {}
    for image, name in zip(images[5:7], COLLARS, strict=True):
        mark = center(image, "lower")
        pitch, ticks = gauge(image)
        native = top_edges(image, "opening", tuple(COLLARS[name]), 1000)
        rims.update(native)
        bounds_all.update(
            {
                letter: bands(mark[1], point[1], pitch, allowance)
                for letter, point in native.items()
            }
        )
        rim_cues[name] = {"datum_px": mark, "ruler_px": ticks}
    return {
        "mouth_tops": bounds_all,
        "opening_tops_px": rims,
        "sill_chart_px": rim_cues,
    }


def reading(images: list[Pixels], allowance: int, topology: list[Record]) -> Record:
    water, openings = water_bounds(images, allowance), rim_bounds(images, allowance)
    delta = water["offset"]
    surfaces = {}
    for name, interval in water["sources"].items():
        endpoint = name
        for stage in topology:
            endpoint = stage["pipe_bijection"][endpoint]
        surfaces[endpoint] = [a + b for a, b in zip(delta, interval, strict=True)]
    verdicts = {}
    for name, letters in COLLARS.items():
        for letter in letters:
            h_lo, h_hi = surfaces[name]
            lo, hi = openings["mouth_tops"][letter]
            if h_lo > hi:
                verdicts[letter] = {"true": True, "margin_mm": h_lo - hi}
            elif h_hi < lo:
                verdicts[letter] = {"true": False, "margin_mm": lo - h_hi}
            else:
                raise ValueError(
                    f"{letter} is unresolved at ±{allowance} px: {surfaces[name]} / {[lo, hi]}."
                )
    return (
        water
        | openings
        | {
            "pad_px": allowance,
            "swaps": [stage["swapped"] for stage in topology],
            "native_topology": topology,
            "surfaces_mm": surfaces,
            "choices": verdicts,
            "answer": "".join(letter for letter in OPTIONS if verdicts[letter]["true"]),
        }
    )


def native_controls(
    root: Path, initial: list[Pixels], rows: dict[tuple[str, int], Record]
) -> tuple[dict[str, list[Pixels]], Record]:
    groups = {}
    reports = {}
    count = len(ORIGINALS)
    for omit in ORIGINALS:
        records = [
            rows["base", (omit - 1) * count + count + role] for role in ORIGINALS
        ]
        altered = [load(root, rec) for rec in records]
        outcome = []
        for role, (base, changed) in enumerate(zip(initial, altered, strict=True), 1):
            image_delta = np.max(
                np.abs(base.astype(np.int16) - changed.astype(np.int16)), axis=2
            )
            high_count = int(np.count_nonzero(image_delta > 8))
            maximum, mean = int(image_delta.max()), float(image_delta.mean())
            if role == omit:
                if high_count < (250 if omit == 3 else 1000):
                    raise ValueError(
                        f"Omission {omit} did not visibly change its own source cue."
                    )
            elif high_count > 110 or mean > 0.35:
                raise ValueError(
                    f"Omission {omit} leaks into {role}: {maximum}/{mean}/{high_count}."
                )
            outcome.append(
                {
                    "role": role,
                    "exact": maximum == 0,
                    "max_channel": maximum,
                    "mean_max_channel": mean,
                    "pixels_gt_8": high_count,
                }
            )
        tag = f"omit_{omit}"
        groups[tag] = altered
        reports[tag] = {
            "comparisons": outcome,
            "control_sha256": [rec["sha256"] for rec in records],
        }
    return groups, reports


def mesh_witness(root: Path, rendered: Record) -> Record:
    raw = (root / "private/mesh-witness.json").read_bytes()
    audit = json.loads(raw)
    states = audit["states"]
    if audit["geometry"] != rendered["authored_layout"] or set(states) != {
        "base",
        *COLLECTED,
    }:
        raise ValueError("The native circuit mesh witness uses a different world.")
    for name, row in states.items():
        if (
            set(row["open_atmospheric_vents"]) != {"red", "cream", "arbor", "potting"}
            or min(row["open_atmospheric_vents"].values()) < 3
            or set(row["foreground_stripes"]) != {"1", "2", "3"}
            or set(row["original_maintained_mouth_rims"]) != set(OPTIONS)
            or set(row["sight_tubes"]) != {"red", "cream"}
            or len(row["circuit_center_checks"]) != 2
            or min(
                circuit["tested_axis_segments"]
                for circuit in row["circuit_center_checks"]
            )
            < 2_000
        ):
            raise ValueError(
                f"The mesh audit omits a required physical check in {name}."
            )
    return {"sha256": sha(raw), "states": states}


def retained_cues(baseline: Record, alternative: Record, omitted: int) -> None:
    def same_bands(old: list[Band], new: list[Band]) -> bool:
        return all(
            abs(a - b) <= 2
            for left, right in zip(old, new, strict=True)
            for a, b in zip(left, right, strict=True)
        )

    for stage, (old, new) in enumerate(
        zip(baseline["swaps"], alternative["swaps"], strict=True), 2
    ):
        omitted_stage = 3 if omitted == 8 else omitted
        if stage != omitted_stage and old != new:
            raise ValueError(f"Omitting {omitted} changes a retained pipe routing.")

    parts = {
        1: ("sources", ("red", "cream")),
        6: ("mouth_tops", "AD"),
        7: ("mouth_tops", "BC"),
    }
    for role, (key, marks) in parts.items():
        if role != omitted and not same_bands(
            [baseline[key][mark] for mark in marks],
            [alternative[key][mark] for mark in marks],
        ):
            raise ValueError(f"Omitting {omitted} changes retained chart {role}.")
    if omitted != 5 and not same_bands([baseline["offset"]], [alternative["offset"]]):
        raise ValueError(f"Omitting {omitted} changes the retained sill transfer.")


def source(root: Path, _geometry: Record, rendered: Record) -> Record:
    packets = original_images(root)
    rows = {(row["variant"], row["view"]): row for row in rendered["captures"]}
    public = {}
    for variant, packet in packets.items():
        if [rec["view"] for rec in packet] != list(ORIGINALS):
            raise ValueError(
                "The source view order and extent differ from the nominated pool."
            )
        if any(rows[variant, rec["view"]]["sha256"] != rec["sha256"] for rec in packet):
            raise ValueError("A selected image is stale relative to its world capture.")
        public[variant] = [load(root, rec) for rec in packet]
    private, audit = native_controls(root, public["base"], rows)
    states = public | private
    results = {}
    for key, images in states.items():
        topology = [
            stripe_binding(images[1], 0),
            covered_binding(images[2], images[7]),
            stripe_binding(images[3], 2),
        ]
        standard = reading(images, 2, topology)
        wide = reading(images, 3, topology)
        if standard["answer"] != wide["answer"]:
            raise ValueError(
                "The native image result changes under its uncertainty sensitivity."
            )
        results[key] = standard | {"plus_one": wide}
    for role in ORIGINALS:
        retained_cues(results["base"], results[f"omit_{role}"], role)
        audit[f"omit_{role}"]["retained_cues_preserved"] = True
    return {
        "variants": {
            key: {"status": "conditional", "answer": r["answer"]}
            for key, r in results.items()
            if key in VARIANTS
        },
        "readings": results,
        "native_comparisons": audit,
        "native_mesh": mesh_witness(root, rendered),
    }

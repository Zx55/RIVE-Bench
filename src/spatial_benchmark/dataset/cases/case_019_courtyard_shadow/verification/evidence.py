"""Measure the five matched observations in their local paving frames."""

from math import ceil, floor, isfinite
from pathlib import Path

from PIL import Image

from spatial_benchmark.dataset.artifacts import read_json
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_019_courtyard_shadow.case import CASE
from spatial_benchmark.dataset.packets.originals import original_images
from spatial_benchmark.verification.evidence.floor_bounds import (
    Band,
    FloorBounds,
    add,
    divide,
    subtract,
)

MARKS = {
    1: {"foot", "tip_shadow"},
    2: {"shadow_center"},
    3: {"tick_2m", "tick_3m", "tick_2_5m", "ring_center"},
    4: {
        "band",
        "drain_south",
        "drain_north",
        "anchor_1",
        "anchor_2",
        "anchor_3",
        "anchor_4",
        "plate_1_lo",
        "plate_1_hi",
        "plate_2_lo",
        "plate_2_hi",
    },
    5: {"band", "screen_foot"},
}


def rectangle(u: float, v: float, radius: float, size: tuple[int, int]) -> bool:
    width, height = size
    return (
        all(type(h) in (int, float) and isfinite(h) for h in (u, v, radius))
        and 0 < radius <= 8
        and 0 <= u - radius < u + radius < width
        and 0 <= v - radius < v + radius < height
    )


def mm(pair: Band) -> list[int]:
    return [floor(pair[0] * 1000 - 1e-5), ceil(pair[1] * 1000 + 1e-5)]


def calibration(frame: Record, size: tuple[int, int]) -> FloorBounds:
    grid, radius = frame["grid"], frame["grid_radius_px"]
    if len(grid) < 12 or len({(x, y) for _, _, x, y in grid}) != len(grid):
        raise ValueError(
            "Floor registration requires distinct observed grout intersections."
        )
    for u, v, x, y in grid:
        if not rectangle(u, v, radius, size) or any(
            value * 2 != round(value * 2) for value in (x, y)
        ):
            raise ValueError(
                "A paving registration mark is outside the source frame or its 0.5 m lattice."
            )
    return FloorBounds.fit(grid, [radius] * len(grid))


def ground(fit: FloorBounds, frame: Record, feature: str) -> tuple[Band, Band]:
    u, v, radius = frame["marks"][feature]
    x, y = fit.ground_band([u, v], radius)
    ox, oy = fit.tile_origin
    return add(x, (ox, ox)), add(y, (oy, oy))


def height(frame: Record) -> Band:
    def vertical(feature: str) -> Band:
        _, v, r = frame["marks"][feature]
        return v - r, v + r

    low, high, middle, ring = (
        vertical(name) for name in ("tick_2m", "tick_3m", "tick_2_5m", "ring_center")
    )
    delta = divide(subtract(middle, ring), subtract(low, high))
    # Bound scale/cable depth offset after matching their horizontal mounting datum.
    return add((2.485, 2.515), delta)


def metrology(frames: list[Record], sizes: list[tuple[int, int]]) -> Record:
    fit = {i: calibration(frames[i - 1], sizes[i - 1]) for i in (1, 2, 4, 5)}
    post, shadow, spare, query, bridge = frames
    foot = ground(fit[1], post, "foot")
    tip = ground(fit[1], post, "tip_shadow")
    # The marked straight post is one metre tall. Allow 5 mm tolerance for its cap.
    drift = [
        divide(subtract(t, b), (0.995, 1.005)) for t, b in zip(tip, foot, strict=True)
    ]
    cast = ground(fit[2], shadow, "shadow_center")
    h = height(spare)
    band5 = ground(fit[5], bridge, "band")[1]
    footing = ground(fit[5], bridge, "screen_foot")[1]
    if footing[0] < -0.02 or footing[1] > 0.14:
        raise ValueError(
            "The cross-screen grouted row assignment disagrees with the observed footing."
        )
    band4 = ground(fit[4], query, "band")[1]
    offset = subtract(band5, band4)

    def registered(mark: str) -> Band:
        return add(ground(fit[4], query, mark)[1], offset)

    def drain_edge(name: str) -> Band:
        # The band midpoint and both drain edges are marked at their crossings
        # with the center of the terracotta stripe. Their 2D displacement has
        # only a y component in the paving frame.
        first = query["marks"]["band"]
        second = query["marks"][name]
        lo, hi = fit[4].aligned_span(first[:2], second[:2], 1, max(first[2], second[2]))
        return add(band5, (lo / 1000, hi / 1000))

    anchor_names = [f"anchor_{i}" for i in range(1, 5)]
    anchor_rows = [registered(name) for name in anchor_names]
    anchor_y = max(a[0] for a in anchor_rows), min(a[1] for a in anchor_rows)
    if anchor_y[0] > anchor_y[1]:
        raise ValueError("The four anchors disagree on their visible transverse row.")
    return {
        "castX": mm(cast[0]),
        "castY": mm(cast[1]),
        "driftX": mm(drift[0]),
        "driftY": mm(drift[1]),
        "height": mm(h),
        "south": mm(drain_edge("drain_south")),
        "north": mm(drain_edge("drain_north")),
        "anchorY": mm(anchor_y),
        "anchorX": [mm(ground(fit[4], query, name)[0]) for name in anchor_names],
        "lowEdge": [mm(ground(fit[4], query, f"plate_{i}_lo")[0]) for i in (1, 2)],
        "highEdge": [mm(ground(fit[4], query, f"plate_{i}_hi")[0]) for i in (1, 2)],
        "screen_footing_y_mm": mm(footing),
        "bronze_band_y_mm": mm(band5),
        "local_query_y_offset_mm": mm(offset),
    }


def source(root: Path, layout: Record, world: Record) -> Record:
    if read_json(root / "inputs.json")["question"] != CASE.question:
        raise ValueError(
            "The courtyard's projection and string premises differ from the checked item."
        )
    annotations = read_json(root / "observations.json")
    alignment = annotations["registration"]
    if set(alignment) != {"x", "screen", "query", "height"} or any(
        not text.strip() for text in alignment.values()
    ):
        raise ValueError(
            "The source packet needs explicit paving, cross-screen, and height registrations."
        )
    measurements = {}
    for variant, items in original_images(root).items():
        frames = annotations["frames"][variant]
        if [item["view"] for item in items] != list(MARKS) or len(frames) != len(MARKS):
            raise ValueError(
                "The courtyard proof needs the five reviewed originals in image order."
            )
        sizes = []
        for item, frame in zip(items, frames, strict=True):
            view, digest = item["view"], item["sha256"]
            if (
                frame["view"] != view
                or frame["sha256"] != digest
                or set(frame["marks"]) != MARKS[view]
            ):
                raise ValueError(
                    "An observation differs from its reviewed source image or marks."
                )
            camera = world["source_capture_checks"][digest]
            if not camera["direct_ring_excluded"]:
                raise ValueError(
                    "The hidden installed ring must be outside every selected source frame."
                )
            with Image.open(root / item["path"]) as image:
                if any(
                    not rectangle(*mark, image.size) for mark in frame["marks"].values()
                ):
                    raise ValueError(
                        "A source observation lies outside its original frame."
                    )
                sizes.append(image.size)
        measurements[variant] = metrology(frames, sizes)
    return annotations | {"observed_mm": measurements}

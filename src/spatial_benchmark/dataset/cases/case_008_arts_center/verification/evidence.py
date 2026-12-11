"""Read native stair features and height bands from hashes bound to one rendered world."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from math import ceil, floor
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import binary_dilation, binary_erosion, find_objects, label

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_008_arts_center.layout import (
    MARKS,
    OPTIONS,
    RISE_MM,
    SOURCE,
)
from spatial_benchmark.dataset.packets.originals import VARIANTS, original_images

LABELS = tuple(OPTIONS)
NOSING, MUSTARD, TEAL, EDGE = (MARKS[key] for key in ("nose", "circle", "teal", "edge"))
LAND, CANOPY, MORTAR, PLINTH, SILL = (
    MARKS[key] for key in ("deck", "canopy", "mortar", "datum", "sill")
)

RGB = tuple[int, int, int]


@dataclass(frozen=True)
class Bounds:
    lo: float
    hi: float


@dataclass(frozen=True)
class Blob:
    x0: int
    y0: int
    x1: int
    y1: int
    area: int

    @property
    def x(self) -> float:
        return (self.x0 + self.x1) / 2

    @property
    def y(self) -> float:
        return (self.y0 + self.y1) / 2


def pixels(path: Path) -> np.ndarray:
    with Image.open(path) as image:
        return np.asarray(image.convert("RGB"))


def select(image: np.ndarray, color: RGB) -> np.ndarray:
    return np.all(np.abs(image.astype(np.int16) - np.asarray(color)) <= 3, axis=-1)


def components(mask: np.ndarray, min_area: int = 35) -> list[Blob]:
    regions, _ = label(mask, structure=np.ones((3, 3), dtype=int))
    sizes = np.bincount(regions.ravel())
    objects = find_objects(regions)
    blobs = []
    for index, obj in enumerate(objects, 1):
        if obj is None or sizes[index] < min_area:
            continue
        y, x = obj
        blobs.append(Blob(x.start, y.start, x.stop, y.stop, int(sizes[index])))
    return sorted(blobs, key=lambda entry: entry.x)


def risers(image: np.ndarray, side: str) -> list[Blob]:
    mask = select(image, NOSING)
    middle = mask.shape[1] // 2
    if side == "left":
        mask[:, middle:] = False
    elif side == "right":
        mask[:, :middle] = False
    observed = components(mask)
    alternatives = (components(binary_erosion(mask)), components(binary_dilation(mask)))
    if not observed or any(len(other) != len(observed) for other in alternatives):
        raise ValueError(
            f"A one-pixel boundary perturbation changes the step count on {side}"
        )
    if any(
        v.x0 < 5 or v.y0 < 5 or v.x1 > mask.shape[1] - 5 or v.y1 > mask.shape[0] - 5
        for v in observed
    ):
        raise ValueError("An exposed step nosing reaches the image border")
    return observed


def plaque_keys(image: np.ndarray, expected: int) -> list[int]:
    discs = components(select(image, MUSTARD))
    strips = components(select(image, TEAL))
    edges = components(select(image, EDGE))
    if len(discs) != expected or len(edges) != 2 * expected:
        raise ValueError("The view must expose a disc and two edge tiles per plaque.")

    keys = []
    for disc in discs:
        centered = [stripe for stripe in strips if abs(stripe.x - disc.x) < 23]
        pair = [
            edge
            for edge in edges
            if min(discs, key=lambda v: abs(v.x - edge.x)) == disc
        ]
        if (
            len(centered) != 1
            or centered[0].y - disc.y <= 12
            or len(pair) != 2
            or not pair[0].x < disc.x < pair[1].x
        ):
            raise ValueError(
                "Repeated disc-and-stripe motif has an ambiguous edge pair."
            )

        height = [edge.y1 - edge.y0 for edge in pair]
        if max(height) - min(height) < 8 or max(height) < 1.6 * min(height):
            raise ValueError("Neither side carries a uniquely longer edge tile.")
        keys.append(int(height[1] > height[0]))
    return keys


def has_twin_bar(image: np.ndarray) -> bool:
    bars = components(select(image, TEAL))
    return any(
        abs(a.x - b.x) < 3 and a.y1 < b.y0 and 6 <= b.y0 - a.y1 < 36
        for a in bars
        for b in bars
        if a != b
    )


def facade_chart(
    image: np.ndarray, pad: float
) -> tuple[float, Bounds, dict[str, object]]:
    stripe = np.flatnonzero(select(image, PLINTH).mean(axis=1) >= 0.88)
    if len(stripe) < 12:
        raise ValueError("Continuous plinth datum missing")
    # A central vertical strip excludes terrace projections and crop-edge landscaping.
    middle = image.shape[1] // 2
    line = select(image[:, middle - 64 : middle + 64], MORTAR).mean(axis=1) > 0.74
    raw = np.flatnonzero(line & (np.arange(image.shape[0]) < stripe[0] - 5))
    groups = np.split(raw, np.flatnonzero(np.diff(raw) > 1) + 1)
    courses = sorted(
        [float(np.mean(group)) for group in groups if group.size], reverse=True
    )
    origin = int(stripe[0])
    if len(courses) < 40 or not 14 <= origin - courses[0] <= 23:
        raise ValueError("Course grid does not extend from the plinth")
    # Read the pitch, then index the visible strokes. A shutter's silhouette can
    # cover one or two strokes without changing the photographed periodic grid.
    deltas = np.abs(np.diff(courses))
    elementary = deltas[(15 <= deltas) & (deltas <= 21)]
    if len(elementary) < 36:
        raise ValueError("Too few direct adjacent mortar intervals")
    pitch = float(np.median(elementary))
    indices = [round((origin - v) / pitch) for v in courses]
    count, anchor = next(
        (idx, v) for idx, v in zip(indices, courses, strict=True) if idx >= 40
    )
    measured = (origin - anchor) / count
    if (
        len(set(indices)) != len(indices)
        or max(
            abs(origin - v - i * measured)
            for i, v in zip(indices, courses, strict=True)
        )
        > 1.6
    ):
        raise ValueError(
            "Visible mortar grid is inconsistent with a uniform course chart"
        )
    scale = Bounds(
        (origin - anchor - 2 * pad) / count,
        (origin - anchor + 2 * pad) / count,
    )
    return (
        origin,
        scale,
        {
            "datum_row": origin,
            "anchor_row": anchor,
            "anchor_course": count,
            "pixels_per_course": asdict(scale),
        },
    )


def region_height(edge: int, origin: float, scale: Bounds, pad: float) -> Bounds:
    d = origin - edge
    if d < 2 * pad:
        raise ValueError(
            "This arithmetic requires the feature to be visibly above datum"
        )
    return Bounds((d - 2 * pad) / scale.hi, (d + 2 * pad) / scale.lo)


def window_verdicts(
    windows: dict[str, Bounds], floor_band: Bounds, top_band: Bounds, pad: float
) -> Record:
    verdicts = {}
    for name, sill in windows.items():
        positive = min(sill.lo - floor_band.hi, top_band.lo - sill.hi)
        negative = max(floor_band.lo - sill.hi, sill.lo - top_band.hi)
        if positive <= 0 and negative <= 0:
            raise ValueError(f"Option {name} is unresolved at pad {pad}")
        verdicts[name] = {
            "sill_band_courses": asdict(sill),
            "inside": positive > 0,
            "side": "inside"
            if positive > 0
            else "above"
            if sill.lo > top_band.hi
            else "below",
            "margin_mm": round(max(positive, negative) * RISE_MM, 3),
        }
    return {
        "answer": "".join(name for name in LABELS if verdicts[name]["inside"]),
        "options": verdicts,
    }


def recover(images: list[np.ndarray], pad: float) -> dict[str, object]:
    appro = risers(images[0], "all")
    split = [risers(images[1], side) for side in ("left", "right")]
    loop = risers(images[2], "all")
    identities = plaque_keys(images[1], 2)
    if not (has_twin_bar(images[0]) and has_twin_bar(images[1])):
        raise ValueError(
            "The paired-bar motif does not match the first upper and split lower landings"
        )
    target_identity = plaque_keys(images[2], 1)[0]
    if len(set(identities)) != 2 or target_identity not in identities:
        raise ValueError(
            "Upper landing edge handedness does not disambiguate the branch."
        )
    branch = identities.index(target_identity)
    expected_course = len(appro) + len(split[branch]) + len(loop)

    origin, scale, chart4 = facade_chart(images[3], pad)
    floors = components(select(images[3], LAND))
    tops = components(select(images[3], CANOPY))
    if (
        len(floors) != 2
        or len(tops) != 2
        or not all(
            abs(base_edge.x - top.x) < 14
            for base_edge, top in zip(floors, tops, strict=True)
        )
    ):
        raise ValueError(
            "Both candidate terrace floors and soffits must match side-by-side"
        )
    floor_bands = [region_height(b.y0, origin, scale, pad) for b in floors]
    top_bands = [region_height(b.y1, origin, scale, pad) for b in tops]
    exit_indices = [
        i for i, b in enumerate(floor_bands) if b.lo <= expected_course <= b.hi
    ]
    if len(exit_indices) != 1:
        raise ValueError(
            "Recovered path height does not uniquely bind an observed terrace"
        )
    chosen = exit_indices[0]
    floor_band, top_band = floor_bands[chosen], top_bands[chosen]
    rejected = floor_bands[1 - chosen]
    exit_alias_gap = min(abs(expected_course - x) for x in (rejected.lo, rejected.hi))

    windows = {}
    records = []
    for image, names in zip(images[4:], ("AC", "BD"), strict=True):
        origin, scale, chart = facade_chart(image, pad)
        sills = components(select(image, SILL))
        for name, sill in zip(names, sills, strict=True):
            windows[name] = region_height(sill.y0, origin, scale, pad)
        records.append(chart)

    return window_verdicts(windows, floor_band, top_band, pad) | {
        "point_pad_px": pad,
        "exit_index": chosen,
        "approach_nosing_boxes": [asdict(b) for b in appro],
        "split_nosing_boxes": [[asdict(b) for b in g] for g in split],
        "return_nosing_boxes": [asdict(b) for b in loop],
        "landing_edge_keys": identities,
        "return_edge_key": target_identity,
        "matched_branch_index": branch,
        "expected_exit_course": expected_course,
        "candidate_floor_bands_courses": [asdict(b) for b in floor_bands],
        "candidate_top_bands_courses": [asdict(b) for b in top_bands],
        "rejected_exit_separation_mm": round(exit_alias_gap * RISE_MM, 3),
        "terrace_chart": chart4,
        "wing_charts": records,
    }


def outward(band: Record) -> list[int]:
    return [floor(band["lo"] * RISE_MM), ceil(band["hi"] * RISE_MM)]


def native(root: Path, capture: Record) -> np.ndarray:
    relative = Path(capture["path"])
    if relative.is_absolute() or ".." in relative.parts:
        raise ValueError("Expected an in-packet image path")
    path = root / relative
    if sha(path.read_bytes()) != capture["sha256"]:
        raise ValueError(f"Source hash no longer matches {path}.")
    image = pixels(path)
    if tuple(reversed(image.shape[:2])) != tuple(capture["findings"]["size"]):
        raise ValueError(f"The native capture size changed at {path}.")
    return image


def fit_reading(images: list[np.ndarray]) -> Record:
    standard = recover(images, 2.0)
    wider = recover(images, 3.0)
    if wider["answer"] != standard["answer"]:
        raise ValueError("The one-pixel sensitivity changes the verdict.")
    return standard | {
        "floor_mm": [outward(b) for b in standard["candidate_floor_bands_courses"]],
        "canopy_mm": [outward(b) for b in standard["candidate_top_bands_courses"]],
        "sill_mm": {
            letter: outward(v["sill_band_courses"])
            for letter, v in standard["options"].items()
        },
        "plus_one_px": wider,
    }


def stable_cues(first: np.ndarray, second: np.ndarray, role: int) -> float:
    palette = {
        1: (NOSING, TEAL),
        2: (NOSING, TEAL, MUSTARD, EDGE),
        3: (NOSING, TEAL, MUSTARD, EDGE),
        4: (PLINTH, LAND, CANOPY),
        5: (PLINTH, SILL),
        6: (PLINTH, SILL),
    }
    shift = 0.0
    for color in palette[role]:
        a, b = (components(select(image, color)) for image in (first, second))
        for lobe, other in zip(a, b, strict=True):
            shift = max(
                shift,
                abs(lobe.x0 - other.x0),
                abs(lobe.x1 - other.x1),
                abs(lobe.y0 - other.y0),
                abs(lobe.y1 - other.y1),
            )
    return shift


def compare(first: np.ndarray, second: np.ndarray, role: int, critical: bool) -> Record:
    delta = np.abs(first.astype(np.int16) - second.astype(np.int16)).max(axis=-1)
    peak = int(delta.max())
    mean = round(float(delta.mean()), 8)
    over = int(np.count_nonzero(delta > 8))
    if critical and over < 1100:
        raise ValueError(f"The omitted role changed only {over} pixels.")
    drift = None if critical else stable_cues(first, second, role)
    regions, _ = label(delta > 8)
    counts = np.bincount(regions.ravel())[1:]
    largest = int(counts.max()) if len(counts) else 0
    if not critical and (over > 300 or mean > 0.025 or largest > 65 or drift > 1.0):
        raise ValueError(
            f"A retained original leaks a changed role. Peak={peak}, mean={mean}, over8={over}."
        )
    return {
        "pixel_identical": peak == 0,
        "max_channel_delta": peak,
        "mean_max_delta": mean,
        "pixels_over_eight": over,
        "largest_residual_island_over_eight": largest,
        "max_retained_mark_drift_px": drift,
    }


def source(root: Path, _geometry: Record, world: Record) -> Record:
    captures = {(row["variant"], row["view"]): row for row in world["captures"]}
    ordered = original_images(root)
    captured = {}
    readings = {}
    for system in VARIANTS:
        supplied = ordered[system]
        if tuple(item["view"] for item in supplied) != SOURCE:
            raise ValueError("The question requires all six ordered roles")
        ready = [captures[system, view] for view in SOURCE]
        if any(
            (p["path"], p["sha256"]) != (r["path"], r["sha256"])
            for p, r in zip(supplied, ready, strict=True)
        ):
            raise ValueError("The originals differ from the inspected capture pool")
        images = [native(root, cap) for cap in ready]
        readings[system] = fit_reading(images)
        captured[system] = images

    base = readings["base"]["plus_one_px"]
    floors = tuple(Bounds(**band) for band in base["candidate_floor_bands_courses"])
    low_index = min(range(len(floors)), key=lambda index: floors[index].hi)
    if floors[low_index].hi >= floors[1 - low_index].lo:
        raise ValueError("The photographed terrace floor bands overlap.")
    low = window_verdicts(
        {
            letter: Bounds(**rating["sill_band_courses"])
            for letter, rating in base["options"].items()
        },
        floors[low_index],
        Bounds(**base["candidate_top_bands_courses"][low_index]),
        base["point_pad_px"],
    )
    if low["answer"] == base["answer"]:
        raise ValueError("The lower-terrace shortcut preserves the answer.")

    compared = {}
    for omitted in SOURCE:
        name = f"omit_{omitted}"
        rendered = [captures["base", len(SOURCE) * omitted + role] for role in SOURCE]
        altered = [native(root, row) for row in rendered]
        readings[name] = fit_reading(altered)
        compared[name] = {
            str(role): compare(a, b, role, role == omitted)
            for role, a, b in zip(SOURCE, captured["base"], altered, strict=True)
        }
    return {
        "readings": readings,
        "controls": compared,
        "lower_terrace_shortcut_plus_one_px": low,
        "assumptions": [
            "The photographed flights cover each rise of the selected path, each equal to one outside masonry course, and the connecting paths are level.",
            "The central disc and stripe are shared. The left or right placement of the longer edge tile disambiguates the passage when the panels are viewed face-on.",
            "The images identify a unique exit height in the common plinth and mortar-course chart. The sill letters are independently read in the native frame.",
            "The stated front-on elevation marks are read at the exposed face edges without a depth correction.",
        ],
    }

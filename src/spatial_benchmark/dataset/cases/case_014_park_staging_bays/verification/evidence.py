"""Read routed RGB, a repeated crossing, and the two independent bay tests."""

from collections.abc import Callable
from itertools import groupby, pairwise
from json import dumps
from math import ceil, floor, hypot
from pathlib import Path
from statistics import mean

import numpy as np
from PIL import Image
from scipy.ndimage import uniform_filter

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_014_park_staging_bays.layout import (
    BANK_ROUTE,
    ORIGINALS,
    ROUTE,
    TRAVERSAL_ORDER,
    VIEWS,
    samples,
)
from spatial_benchmark.dataset.packets.originals import original_images

Pixel = tuple[int, int, int]
Mark = list[int]
RgbTest = Callable[[int, int, int], bool]
READING_PX = 2


def rounded(mark: list[float]) -> Mark:
    return [round(value) for value in mark]


def copper(r: int, g: int, b: int) -> bool:
    return r > 65 and r - g >= 13 and g - b >= 20


def iron(r: int, g: int, b: int) -> bool:
    return max(r, g, b) < 112 and -1 <= g - r < 34 and abs(b - g) < 24


def yellow(r: int, g: int, b: int) -> bool:
    return r > 80 and r >= g and 40 <= g - b


def color_sample(rgb: np.ndarray, pixel: Mark, test: RgbTest, radius: int = 2) -> bool:
    x, y = pixel
    crop = rgb[y - radius : y + radius + 1, x - radius : x + radius + 1]
    return any(test(*map(int, row)) for row in crop.reshape(-1, 3))


def crossing_positions(rgb: np.ndarray, scene_features: Record) -> dict[str, Record]:
    observed = {}
    for identity, entry in scene_features.items():
        marks = {key: rounded(pixel) for key, pixel in entry["marks"].items()}
        if not color_sample(rgb, marks["crossing"], iron) or any(
            not color_sample(rgb, marks[key], copper) for key in ("before", "after")
        ):
            raise ValueError(
                f"No photographed transverse encounter at the proposed crossing {identity}."
            )
        observed[identity] = marks
    return observed


def read_trace(rgb: np.ndarray, geometric: list[list[object]]) -> dict[int, list[str]]:
    readings = {}
    for number, x, y, ray, _ in geometric:
        if ray == "anchor":
            readings[number] = ["terminal"]
            continue
        pixel = rounded((x, y))
        compatible = [
            name
            for name, sample in (("inlay", copper), ("drain", iron))
            if color_sample(rgb, pixel, sample, 1)
        ]
        readings[number] = compatible
    return readings


def complete_path(
    path: tuple[tuple[int, int], ...],
    tracks: list[dict[int, list[str]]],
    crossings: set[int],
) -> Record:
    points = samples(path)
    placements = {}
    for index in range(len(points)):
        readings = {value for trace in tracks for value in trace.get(index, [])}
        if not readings:
            raise ValueError(
                f"The complete inlay has no RGB support for ground chart sample {index}, {points[index]}."
            )
        placements[index] = readings
    drain_spans = []
    for is_drain, section in groupby(placements, lambda i: placements[i] == {"drain"}):
        if not is_drain:
            continue
        rows = tuple(section)
        if len(rows) < 2:
            raise ValueError(
                f"An isolated dark inlay sample does not establish a proper crossing: {rows}."
            )
        span = [points[rows[0]][0], points[rows[-1]][0]]
        matches = [
            value for value in crossings if span[0] - 50 <= value <= span[1] + 50
        ]
        if len(matches) != 1:
            raise ValueError(
                f"A dark span does not bind exactly one inspected crossing: {span}."
            )
        drain_spans.append({"x_band_mm": span, "registered_crossing": matches[0]})
    if {row["registered_crossing"] for row in drain_spans} != crossings or len(
        drain_spans
    ) != len(crossings):
        raise ValueError(
            "The raw stripe has an unmatched, repeated, or unseen crossing interval."
        )
    return {"covered_samples": len(points), "drain_spans": drain_spans}


def mark_variation(rgb: np.ndarray, pixel: Mark, radius: int) -> Record:
    x, y = pixel
    crop = rgb[y - radius : y + radius + 1, x - radius : x + radius + 1]
    low = np.quantile(crop, 0.08, axis=(0, 1))
    high = np.quantile(crop, 0.92, axis=(0, 1))
    return {"pixel": pixel, "contrast": float(max(high - low))}


def join_readout(rgb: np.ndarray, frame: Record) -> Record:
    output = {}
    for name, row in frame.items():
        measured = [
            mark_variation(rgb, rounded(p), 11 if name != "3-5" else 15)
            for p in row["marks"]
        ]
        if min(entry["contrast"] for entry in measured) < 3.0:
            raise ValueError(
                f"A join loses its photographed landmark at {name}: {measured}."
            )
        output[name] = {"mark_support": measured, "provenance": row["description"]}
    return output


def stud_centers(rgb: np.ndarray, marks: list[list[float]]) -> list[list[float]]:
    result = []
    for entry in marks:
        x, y = rounded(entry)
        radius = 14
        crop = rgb[y - radius : y + radius + 1, x - radius : x + radius + 1].astype(int)
        cutoff = max(150, int(np.quantile(crop.mean(axis=2), 0.68)))
        rows, cols = np.where(
            (crop.mean(axis=2) > cutoff) & (crop.max(axis=2) - crop.min(axis=2) < 36)
        )
        if len(rows) < 48:
            raise ValueError(
                "A cream fastening cannot be located from the original pixels."
            )
        result.append(
            [float(x - radius + cols.mean()), float(y - radius + rows.mean())]
        )
    return result


def read_keyed_joint(rgb: np.ndarray, feature: Record) -> Record:
    arm_candidates = [rounded(feature[key]) for key in ("negative_arm", "positive_arm")]
    occupied = [p for p in arm_candidates if color_sample(rgb, p, iron)]
    elbow = rounded(feature["elbow"])
    if len(occupied) != 1 or not color_sample(rgb, elbow, iron):
        raise ValueError(f"The paving joint needs one resolved keyed leg: {feature}")
    return {
        "stud_centers": stud_centers(rgb, feature["studs"]),
        "elbow": elbow,
        "arm": occupied[0],
    }


def repeated_cut(first: Record, third: Record) -> Record:
    overlap = set(first["crossings"]) & set(third["crossings"])
    if len(overlap) != 1:
        raise ValueError(
            "The shared stud interface must join exactly one drain encounter."
        )
    crossing = overlap.pop()
    first_key = first["repeated_joints"]["shared"]
    true_key = third["repeated_joints"]["shared"]
    false_key = third["repeated_joints"]["next_bend"]
    chart1 = np.array([p + [1] for p in first_key["stud_centers"]])
    chart3 = np.array(true_key["stud_centers"])
    largest_area = abs(float(np.linalg.det(chart1)))
    if largest_area < 900:
        raise ValueError("A shared stud triangle is too close to collinear.")
    transform = np.linalg.solve(chart1, chart3)
    discrepancies = {}
    for role in ("before", "crossing", "after"):
        predicted = np.array(first["crossings"][crossing][role] + [1]) @ transform
        current = third["crossings"][crossing][role]
        error = float(hypot(*(predicted - current)))
        if error > 13:
            raise ValueError(
                "The raw three-stud chart does not match the common grade crossing."
            )
        discrepancies[role] = round(error, 3)
    competing_transform = np.linalg.solve(chart1, false_key["stud_centers"])
    keys = {}
    for name, target, candidate in (
        ("shared", true_key, transform),
        ("next_bend", false_key, competing_transform),
    ):
        keys[name] = {
            role: round(
                float(
                    hypot(
                        *(np.asarray(first_key[role] + [1]) @ candidate - target[role])
                    )
                ),
                3,
            )
            for role in ("elbow", "arm")
        }
    if (
        any(key["elbow"] > 12 for key in keys.values())
        or keys["shared"]["arm"] > 12
        or keys["next_bend"]["arm"] < 29
    ):
        raise ValueError(
            f"The two stud joins must agree at the elbow but disagree at the keyed arm: {keys}."
        )
    return {
        "crossing_id": crossing,
        "three_stud_match_px": discrepancies,
        "paving_joint_match_px": keys,
        "view_pair": [1, 3],
    }


def color_center(rgb: np.ndarray, mark: Mark, bay: str) -> list[float]:
    x, y = mark
    crop = rgb[y - 22 : y + 23, x - 22 : x + 23].astype(int)
    r, g, b = (crop[:, :, i] for i in range(3))
    mask = {
        "A": (g - r > 18) & (g - b > 13),
        "B": (r - g > 20) & (g - b > 21),
        "C": (r - g > 22) & (r - b > 23),
        "D": (b - r > 23) & (b - g > 10),
    }[bay]
    ys, xs = np.where(mask)
    if len(xs) < 700:
        raise ValueError(f"The distinct floor bay badge {bay} is not readable.")
    return [float(x - 22 + xs.mean()), float(y - 22 + ys.mean())]


def bank_observations(
    rgb: np.ndarray, frame: Record, marks: Record, scene: Record
) -> Record:
    bays = {
        bay: color_center(rgb, rounded(row["mark"]), bay)
        for bay, row in frame.items()
        if bay.startswith("floor:")
        for bay in (bay[-1],)
    }
    scale = rgb.shape[1] / scene["width_mm"]
    # The bank camera has no roll and its positive horizontal image axis is +x.
    x_origin = VIEWS[5].center[0]
    bounds = {}
    for role, pixel in marks.items():
        x, y = pixel["crossing"]
        row = rgb[y, x - 12 : x + 13]
        dark = [dx + x - 12 for dx, colors in enumerate(row) if iron(*map(int, colors))]
        if len(dark) < 9:
            raise ValueError(f"The bank trench has no visible cross-cut at {role}.")
        center = mean((min(dark), max(dark)))
        local_x = x_origin + (center - rgb.shape[1] / 2) / scale
        bounds[role] = [floor(local_x - 62), ceil(local_x + 62)]
    centers = {}
    for bay, pixel in bays.items():
        local_x = x_origin + (pixel[0] - rgb.shape[1] / 2) / scale
        centers[bay] = [floor(local_x - 62), ceil(local_x + 62)]
    sorted_drains = sorted(bounds.values())
    before_bays = []
    for bay, band in centers.items():
        if any(lo <= band[1] and band[0] <= hi for lo, hi in sorted_drains):
            raise ValueError(
                f"The original bank ranges do not order the trench relative to bay {bay}."
            )
        before_bays.append(sum(hi < band[0] for _, hi in sorted_drains))
    return {
        "from_camera_chart_mm": {"drains": sorted_drains, "bays": centers},
        "cut_count_by_bay": dict(zip(centers, before_bays, strict=True)),
    }


def strongest_edge(rgb: np.ndarray, x: int, y: int) -> int:
    column = np.median(rgb[:, x - 3 : x + 4].astype(np.float64), axis=1)
    gradients = {
        i: float(
            abs(column[i - 3 : i].mean(axis=0) - column[i : i + 3].mean(axis=0)).sum()
        )
        for i in range(y - 5, y + 6)
    }
    low = max(gradients, key=gradients.__getitem__)
    if gradients[low] < 13:
        raise ValueError(
            f"A beam underside has no reliable RGB transition near {(x, y)}."
        )
    return low


def beam_observations(rgb: np.ndarray, frame: Record) -> Record:
    readings = {}
    scale = rgb.shape[1] / frame["width_mm"]
    for bay, cues in frame["beams"].items():
        beam = []
        for mark in cues["underside"]:
            x, y = rounded(mark)
            beam.append([x, strongest_edge(rgb, x, y)])
        tabs = []
        for mark in cues["tabs"]:
            x, y = rounded(mark)
            labels = [
                row for row in range(y - 7, y + 8) if yellow(*map(int, rgb[row, x]))
            ]
            if len(labels) < 3:
                raise ValueError(f"No frame-height yellow witness tab at {(x, y)}.")
            tabs.append([x, mean((min(labels), max(labels)))])
        low = floor(
            (
                min(value[1] for value in tabs)
                - max(value[1] for value in beam)
                - 2 * READING_PX
            )
            / scale
        )
        high = ceil(
            (
                max(value[1] for value in tabs)
                - min(value[1] for value in beam)
                + 2 * READING_PX
            )
            / scale
        )
        if low <= 0 <= high:
            raise ValueError(
                f"The native beam band for {bay} straddles the height threshold."
            )
        readings[bay] = {"edge_px": beam, "tabs_px": tabs, "above_tab_mm": [low, high]}
    return readings


def extract(rows: list[tuple[Record, Record]], root: Path) -> Record:
    if tuple(int(original["view"]) for original, _ in rows) != ORIGINALS:
        raise ValueError(
            "The park requires the selected seven originals in display order."
        )
    pictures = {}
    for original, inspected in rows:
        if inspected["sha256"] != original["sha256"]:
            raise ValueError(
                "A source original is not the ray-inspected rendered raster."
            )
        with Image.open(root / original["path"]) as image:
            if image.mode != "RGB" or list(image.size) != inspected["findings"]["size"]:
                raise ValueError(
                    "The source raster changed color mode or original dimensions."
                )
            pictures[original["view"]] = np.asarray(image)
    scenes = {original["view"]: inspected["findings"] for original, inspected in rows}
    route_frames = {}
    traces = {}
    for view, frame in scenes.items():
        if view == 7:
            continue
        rgb = pictures[view]
        marks = crossing_positions(rgb, frame["crossings"])
        traces[view] = read_trace(rgb, frame["coverage"])
        joins = join_readout(rgb, frame["joins"])
        observation = {"crossings": marks, "joins": joins}
        if view in (1, 3):
            observation["repeated_joints"] = {
                name: read_keyed_joint(rgb, detail)
                for name, detail in frame["repeated_joints"].items()
            }
        if view == 6:
            observation["bank"] = bank_observations(
                rgb, frame["features"], marks, frame
            )
        route_frames[view] = observation
    crossing_ids = {
        int(x)
        for frame in (route_frames[v] for v in TRAVERSAL_ORDER)
        for x in frame["crossings"]
    }
    competing_overlap = [
        key
        for x, y in pairwise(TRAVERSAL_ORDER)
        for key in set(route_frames[x]["crossings"]) & set(route_frames[y]["crossings"])
    ]
    repeated = repeated_cut(route_frames[1], route_frames[3])
    if competing_overlap != [repeated["crossing_id"]]:
        raise ValueError(
            "The native traces show additional unmatched duplicate events."
        )
    walk = complete_path(
        ROUTE, [traces[index] for index in TRAVERSAL_ORDER], crossing_ids
    )
    bank_crossings = {int(x) for x in route_frames[6]["crossings"]}
    bank = complete_path(BANK_ROUTE, [traces[6]], bank_crossings)
    beams = beam_observations(pictures[7], scenes[7])
    return {
        "registered_order": list(TRAVERSAL_ORDER),
        "physical_repeat": repeated,
        "unique_walkway_crossings": sorted(crossing_ids),
        "per_photo": {str(view): data for view, data in route_frames.items()},
        "native_coverage": {"walk": walk, "bank": bank},
        "bank": route_frames[6]["bank"],
        "vertical_clearance": beams,
    }


def check_control_images(root: Path, frames: dict[tuple[str, int], Record]) -> Record:
    def verified_pixels(frame: Record, path: Path) -> np.ndarray:
        pixels = path.read_bytes()
        if sha(pixels) != frame["sha256"]:
            raise ValueError(
                f"The control bytes differ from the captured raster: {path}."
            )
        with Image.open(path) as image:
            return np.asarray(image.convert("RGB"), dtype=np.int16)

    base = {
        view: verified_pixels(frames["base", view], root / "base" / f"{view:02}.png")
        for view in ORIGINALS
    }
    audit = {}
    for change in ORIGINALS:
        pairs = {}
        for view in ORIGINALS:
            control = change * 10 + view
            alternate = verified_pixels(
                frames["base", control], root / "private" / f"base-{control:02}.png"
            )
            difference = np.abs(alternate - base[view])
            channel_delta = difference.max(axis=2)
            pairs[str(view)] = {
                "peak_channel": int(difference.max()),
                "mean_channel": float(difference.mean()),
                "pixels_any": int(np.count_nonzero(channel_delta)),
                "max_local_11px_mean_channel": float(
                    uniform_filter(difference.astype(float), size=(11, 11, 1)).max()
                ),
            }
        audit[str(change)] = pairs
    return audit


def source(root: Path, geometry: Record, world: Record) -> Record:
    inspected = {(row["variant"], row["view"]): row for row in world["frames"]}
    originals = original_images(root)
    audit = check_control_images(root, inspected)
    statistics = []
    for change in ORIGINALS:
        for view in ORIGINALS:
            observed = audit[str(change)][str(view)]
            if change != view:
                if (
                    observed["peak_channel"] > 4
                    or observed["mean_channel"] > 0.001
                    or observed["max_local_11px_mean_channel"] > 0.30
                ):
                    raise ValueError(
                        "A hidden loop, clearance or staging edit has an exposed visual effect."
                    )
                statistics.append(observed)
            elif observed["peak_channel"] < 10 or observed["pixels_any"] < 500:
                raise ValueError(
                    "An omitted frame must carry a genuine visible change."
                )
    return {
        "inputs_sha256": sha((root / "inputs.json").read_bytes()),
        "public_premise": "One simple drain loop; both marked entrance thresholds start outside; the union shows the contiguous bronze route and separate bank centerline.",
        "omission_audit_sha256": sha(dumps(audit, sort_keys=True).encode()),
        "omission_controls": audit,
        "retained_comparisons": {
            "pairs": len(statistics),
            "exact": sum(row["peak_channel"] == 0 for row in statistics),
            "peak": max(row["peak_channel"] for row in statistics),
            "mean": max(row["mean_channel"] for row in statistics),
            "local_11px_mean": max(
                row["max_local_11px_mean_channel"] for row in statistics
            ),
        },
        "readings": {
            variant: extract(
                [(image, inspected[(variant, image["view"])]) for image in images], root
            )
            for variant, images in originals.items()
        },
    }

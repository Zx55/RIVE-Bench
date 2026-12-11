"""Decode native photographs independently of the authored positions."""

import json
from dataclasses import dataclass
from itertools import product
from math import ceil, floor
from pathlib import Path
from typing import Self

import numpy as np
from PIL import Image
from scipy.ndimage import binary_fill_holes, find_objects, label

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_004_exhibition_wing.layout import (
    ARROW,
    BLUE_STRIP,
    BRASS,
    GLOBE_COLOR,
    GLOBE_Z,
    MARK_INK,
    MAT_ARROW,
    MAT_COLOR,
    MOSAIC,
    NOTCH,
    PANEL,
    ROW_COLOR,
    ROW_Y,
    SOURCE,
    STATES,
    TILE_MM,
    WITNESS_HALF,
    Band,
    role_world,
    room_camera,
)
from spatial_benchmark.dataset.packets.originals import VARIANTS, original_images


def ink(rgb: np.ndarray, color: tuple[int, int, int]) -> np.ndarray:
    return np.all(np.abs(rgb.astype(np.int16) - np.asarray(color)) <= 2, axis=-1)


MARK_PAD = 2.0
VISIBILITY_ALLOWANCE = 49.0


@dataclass(frozen=True)
class Mark:
    x: float
    y: float
    box: tuple[int, int, int, int]
    area: int

    def order(self: Self) -> tuple[float, float]:
        return self.x, self.y


def load(path: Path) -> np.ndarray:
    return np.asarray(Image.open(path).convert("RGB"), dtype=np.uint8)


def marks(
    rgb: np.ndarray, color: tuple[int, int, int], minimum_area: int = 8
) -> list[Mark]:
    ids, _ = label(ink(rgb, color))
    items = []
    for index, (y, x) in enumerate(find_objects(ids), 1):
        area = int(np.sum(ids[y, x] == index))
        if area >= minimum_area:
            items.append(
                Mark(
                    (x.start + x.stop) / 2,
                    (y.start + y.stop) / 2,
                    (x.start, y.start, x.stop, y.stop),
                    area,
                )
            )
    return sorted(items, key=Mark.order)


def pad(value: float, pixels: float) -> Band:
    return value - pixels, value + pixels


def ordered_ratios(anchors: tuple[Band, Band, Band], seen: Band) -> Band:
    a, b, c = anchors
    if not (a[1] < b[0] < b[1] < c[0]):
        raise ValueError("Invalid photographic evidence: a[1] < b[0] < b[1] < c[0]")
    if not (a[1] < seen[0] <= seen[1] < c[0]):
        raise ValueError(str((anchors, seen)))
    values = []
    for left, middle, right, pixel in product(a, b, c, seen):
        ratio = (pixel - left) * (right - middle) / ((right - pixel) * (middle - left))
        values.append(8 * ratio / (1 + ratio))
    return min(values), max(values)


def silhouette(rgb: np.ndarray, error: float, role: int) -> Record:
    anchors_read = marks(rgb, ROW_COLOR, 35)
    if not (len(anchors_read) == 9):
        raise ValueError(str(anchors_read))
    anchors = tuple(pad(anchors_read[index].x, error) for index in (0, 4, 8))
    validated = {}
    for i in (1, 2, 3, 5, 6, 7):
        bound = ordered_ratios(anchors, pad(anchors_read[i].x, error))
        if not (bound[0] <= i <= bound[1]):
            raise ValueError("Invalid photographic evidence: bound[0] <= i <= bound[1]")
        validated[str(i)] = bound
    x0, y0 = round(anchors_read[0].x), round(anchors_read[0].y)
    stripe_pixels = int(
        ink(rgb[y0 - 16 : y0 + 16, x0 - 22 : x0 + 22], BLUE_STRIP).sum()
    )
    if stripe_pixels < 20:
        raise ValueError(
            "The dark blue datum does not visibly cross the first row stud."
        )
    [panel] = marks(rgb, PANEL, 50000)
    edge = float(panel.box[0] + 0.5 if role == 1 else panel.box[2] - 0.5)
    delta = -VISIBILITY_ALLOWANCE if role == 1 else VISIBILITY_ALLOWANCE
    bounds_from_edge = ordered_ratios(anchors, pad(edge + delta, error))
    y, x = np.nonzero(ink(rgb, GLOBE_COLOR))
    if len(x):
        if not (len(x) > 1000):
            raise ValueError("Invalid photographic evidence: len(x) > 1000")
        extent = int(x.max() - x.min() + 1), int(y.max() - y.min() + 1)
        if not (min(extent) > 24):
            raise ValueError("Invalid photographic evidence: min(extent) > 24")
        globe_center = (float(x.mean()) + 0.5, float(y.mean()) + 0.5)
        # A level camera makes u independent of feature height. The positive
        # control's clearly complete round globe gives the same row abscissa.
        if not (0.7 < extent[0] / extent[1] < 1.25):
            raise ValueError(
                "Invalid photographic evidence: 0.7 < extent[0] / extent[1] < 1.25"
            )
        x_range = ordered_ratios(anchors, pad(globe_center[0], error + 2.5))
    else:
        extent = None
        globe_center = None
        x_range = (
            (bounds_from_edge[0], 8.0) if role == 1 else (0.0, bounds_from_edge[1])
        )
    return {
        "blue_datum_pixels_near_first_stud": stripe_pixels,
        "row_stud_pixels": [item.order() for item in anchors_read],
        "held_out_stud_bands": validated,
        "board_edge_u_px": edge,
        "red_pixels": len(x),
        "red_extent_px": extent,
        "red_center_px": globe_center,
        "possible_lamp_x_tiles": x_range,
    }


def axis_sign(rgb: np.ndarray, tint: tuple[int, int, int]) -> int:
    mask = ink(rgb, tint)
    ys, _ = np.nonzero(mask)
    if not (len(ys) > 100):
        raise ValueError("Invalid photographic evidence: len(ys) > 100")
    widths = mask.sum(axis=1)[int(ys.min()) : int(ys.max()) + 1]
    size = len(widths)
    # The arrowhead flares on its own side of the longitudinal midpoint.
    # Comparing the width profile avoids depending on an antialiased tip row.
    top = int(widths[ceil(0.20 * size) : floor(0.49 * size)].max())
    bottom = int(widths[ceil(0.51 * size) : floor(0.80 * size)].max())
    if max(top, bottom) < 1.3 * min(top, bottom):
        raise ValueError("The arrowhead and shaft do not separate either direction.")
    return 1 if top > bottom else -1


def chart_scale(rgb: np.ndarray, error: float) -> Band:
    points = marks(rgb, BRASS, 20)
    if not (len(points) == 4):
        raise ValueError(str(points))
    outer = points[-1].x - points[0].x
    out = (outer - 2 * error) / 3, (outer + 2 * error) / 3
    for i, point in enumerate(points[1:-1], 1):
        d = point.x - points[0].x
        if not ((d - 2 * error) / out[1] < i < (d + 2 * error) / out[0]):
            raise ValueError(
                "Invalid photographic evidence: (d - 2 * error) / out[1] < i < (d + 2 * error) / out[0]"
            )
    return out


def divide_delta(value: float, scale: Band, error: float) -> Band:
    values = [n / d for n, d in product(pad(value, 2 * error), scale)]
    return min(values), max(values)


def item_marks(rgb: np.ndarray, name: str) -> list[Mark]:
    # The long embedded seam has at most thirteen pixels of width. The
    # actual mosaic spans well over forty pixels in both directions.
    candidates = [
        m
        for m in marks(rgb, MOSAIC[name], 500)
        if m.box[2] - m.box[0] >= 38 and m.box[3] - m.box[1] >= 38
    ]
    return [
        m
        for m in candidates
        if not any(
            other != m
            and other.box[0] <= m.box[0]
            and other.box[1] <= m.box[1]
            and other.box[2] >= m.box[2]
            and other.box[3] >= m.box[3]
            for other in candidates
        )
    ]


def mosaic_sign(rgb: np.ndarray, mark: Mark) -> int:
    left, top, right, bottom = mark.box
    return axis_sign(rgb[top:bottom, left:right], ARROW)


def amber_signature(rgb: np.ndarray, item: Mark, sign: int) -> int:
    a, b, c, d = item.box
    [notch] = marks(rgb[b:d, a:c], NOTCH, 20)
    offset = sign * (a + notch.x - item.x)
    if not (abs(offset) >= 7):
        raise ValueError("Invalid photographic evidence: abs(offset) >= 7")
    return 1 if offset > 0 else -1


def bridge(rgb: np.ndarray, role: int, error: float, signature: int) -> Record:
    names = (("origin", "green"), ("green", "amber"), ("amber", "blue"))[role - 3]
    [start] = item_marks(rgb, names[0])
    sign = mosaic_sign(rgb, start)
    others = item_marks(rgb, names[1])
    choices = [
        m
        for m in others
        if names[1] != "amber" or amber_signature(rgb, m, sign) == signature
    ]
    [stop] = choices
    if not (mosaic_sign(rgb, stop) == sign):
        raise ValueError(
            "Invalid photographic evidence: mosaic_sign(rgb, stop) == sign"
        )
    scale = chart_scale(rgb, error)
    dx = divide_delta(sign * (stop.x - start.x), scale, error)
    # The public setup and visible joint intersections put both inlay centers
    # on the same integer lattice. Only one integer offset fits the RGB band.
    if not (ceil(dx[0]) == floor(dx[1])):
        raise ValueError(str(dx))
    integer_dx = ceil(dx[0])
    datum = None
    if role == 3:
        [seam] = [
            m
            for m in marks(rgb, MOSAIC["origin"], 250)
            if m.box[3] - m.box[1] > 120 and m.box[2] - m.box[0] < 13
        ]
        datum = seam.x
        if abs(datum - start.x) > 1.5:
            raise ValueError(
                "The foyer seam and the first mosaic do not share a grout column."
            )
    if role == 5:
        [seam] = [
            m
            for m in marks(rgb, BLUE_STRIP, 300)
            if m.box[1] == 0 and m.box[3] - m.box[1] > 90 and m.box[2] - m.box[0] < 15
        ]
        datum = seam.x
        if abs(datum - stop.x) > 1.5:
            raise ValueError("The blue strip does not continue from the final inlay.")
    decoy = None
    if role == 4:
        [wrong] = [m for m in others if m != stop]
        decoy = divide_delta(sign * (wrong.x - start.x), scale, error)
        if not (decoy[1] < dx[0]):
            raise ValueError("Invalid photographic evidence: decoy[1] < dx[0]")
    return {
        "inlays": names,
        "continuation_axis_u": datum,
        "from_mark": start.order(),
        "to_mark": stop.order(),
        "wrong_marker_delta_x_tiles": decoy,
        "same_ochre_corner_accent_signature": signature if role in (4, 5) else None,
        "chart_north_follows_image_up": sign > 0,
        "calibrated_px_per_tile": scale,
        "raw_delta_x_tiles": dx,
        "delta_x_tiles": (integer_dx, integer_dx),
    }


def letter_read(rgb: np.ndarray) -> str:
    mask = ink(rgb, MARK_INK)
    ys, xs = np.nonzero(mask)
    if len(ys) < 35:
        raise ValueError("An observer mat lacks a legible letter")
    shape = mask[ys.min() : ys.max() + 1, xs.min() : xs.max() + 1]
    inset = binary_fill_holes(shape) & ~shape
    holes = find_objects(label(inset)[0])
    centers = [
        (y.start + y.stop) / 2 / shape.shape[0]
        for y, x in holes
        if np.count_nonzero(inset[y, x]) >= 5
    ]
    if len(centers) == 2:
        return "B"
    if len(centers) == 1:
        return "A" if centers[0] < 0.44 else "D"
    if not centers and not shape[:, -1].all():
        return "C"
    raise ValueError("The printed observer tag is ambiguous")


def mats(rgb: np.ndarray, error: float) -> dict[str, Record]:
    [seam] = [
        m for m in marks(rgb, MOSAIC["origin"], 1500) if m.box[3] - m.box[1] > 540
    ]
    sign = axis_sign(rgb, ARROW)
    scale = chart_scale(rgb, error)
    decoded = {}
    for mat in marks(rgb, MAT_COLOR, 2000):
        a, b, c, d = mat.box
        detail = rgb[b:d, a:c]
        tag = letter_read(detail)
        heading = sign * axis_sign(detail, MAT_ARROW)
        decoded[tag] = {
            "mark_x_tiles_from_foyer_seam": divide_delta(
                sign * (mat.x - seam.x), scale, error
            ),
            "label_centroid_support_px": mat.order(),
            "toward_display_end": heading == 1,
            "heading_y": heading,
        }
    if not (len(decoded) == 2):
        raise ValueError("Invalid photographic evidence: len(decoded) == 2")
    return decoded


def read_world(photos: tuple[np.ndarray, ...], error: float) -> Record:
    first = [silhouette(rgb, error, role) for role, rgb in enumerate(photos[:2], 1)]
    local = (
        max(item["possible_lamp_x_tiles"][0] for item in first),
        min(item["possible_lamp_x_tiles"][1] for item in first),
    )
    if not (local[0] < local[1]):
        raise ValueError("Invalid photographic evidence: local[0] < local[1]")
    [sample] = item_marks(photos[4], "amber")
    signature = amber_signature(photos[4], sample, mosaic_sign(photos[4], sample))
    chain = [bridge(rgb, n, error, signature) for n, rgb in enumerate(photos[2:5], 3)]
    foyer = tuple(
        local[i] + sum(edge["delta_x_tiles"][i] for edge in chain) for i in (0, 1)
    )
    queries = mats(photos[5], error) | mats(photos[6], error)
    options = {}
    for option, mat in sorted(queries.items()):
        start, end = mat["mark_x_tiles_from_foyer_seam"]
        if mat["heading_y"] == 1:
            left = start - foyer[1], end - foyer[0]
        else:
            left = foyer[0] - end, foyer[1] - start
        if not (left[0] > 0 or left[1] < 0):
            raise ValueError(str((option, left, foyer, mat)))
        options[option] = mat | {
            "signed_left_mm": tuple(x * TILE_MM for x in left),
            "left": left[0] > 0,
        }
    return {
        "opposed_views": first,
        "local_lamp_band_tiles": local,
        "room_transfers": chain,
        "foyer_lamp_band_tiles": foyer,
        "options": options,
        "answer": "".join(opt for opt, record in options.items() if record["left"]),
        "weakest_signed_margin_mm": min(
            min(map(abs, record["signed_left_mm"])) for record in options.values()
        ),
    }


def outward(band: Band) -> list[int]:
    return [floor(1000 * band[0]), ceil(1000 * band[1])]


def native(root: Path, capture: Record) -> np.ndarray:
    path = root / capture["path"]
    if capture["sha256"] != sha(path.read_bytes()):
        raise ValueError(f"Capture bytes changed at {path}.")
    rgb = load(path)
    if [rgb.shape[1], rgb.shape[0]] != capture["findings"]["size"]:
        raise ValueError(f"Capture size changed at {path}.")
    return rgb


def optical_complement(cap: Record, read: Record) -> Record:
    role, name = role_world(cap["variant"], cap["view"])
    state = STATES[name]
    camera = room_camera(state, role)
    bx, by = state.positions()["blue"]
    facts = cap["findings"]
    edge = read["board_edge_u_px"]
    if abs(edge - facts["panel_u_px"][0 if role == 1 else 1]) > 3:
        raise ValueError("The opaque board silhouette disagrees with native geometry.")
    row_delta = max(
        abs(x - v[0])
        for (x, _), v in zip(
            read["row_stud_pixels"], facts["row_projections"], strict=True
        )
    )
    if row_delta > 2.5:
        raise ValueError(
            f"Floor axes and native pixel calibration differ by {row_delta}."
        )
    if bool(read["red_pixels"]) != facts["red_expected"]:
        raise ValueError("Rendered red-globe detection disagrees with mesh visibility.")
    endpoint = read["possible_lamp_x_tiles"][0 if role == 1 else 1]
    if not facts["red_expected"]:
        xs = [
            camera.pixel((bx + endpoint + dx, by + ROW_Y, GLOBE_Z + dz))[0]
            for dx, dz in product((-WITNESS_HALF, WITNESS_HALF), repeat=2)
        ]
        margin = edge - max(xs) if role == 1 else min(xs) - edge
        if margin <= 24:
            raise ValueError(
                "The source half-space does not exclude the full bright patch."
            )
        if (
            camera.pixel((bx, by + ROW_Y, GLOBE_Z))[0]
            >= camera.pixel((bx + 8, by + ROW_Y, GLOBE_Z))[0]
        ):
            raise ValueError(
                "The proved outward half-space lacks the expected ordering."
            )
    else:
        margin = None
    if (
        not read["possible_lamp_x_tiles"][0]
        < float(state.lamp_x)
        < read["possible_lamp_x_tiles"][1]
    ):
        raise ValueError("Exact lamp position is incompatible with its RGB bounds.")
    return {
        "opaque_edge_ray_gap_px": margin,
        "max_row_witness_discrepancy_px": row_delta,
        "full_field_margin_px": facts["full_lamp_frustum_px"],
        "visible": facts["red_expected"],
    }


def fit_reading(images: list[np.ndarray], captures: list[Record]) -> Record:
    read = read_world(images, MARK_PAD)
    expanded = read_world(images, MARK_PAD + 1)
    if expanded["answer"] != read["answer"]:
        raise ValueError("One extra pixel makes a source conclusion unstable.")
    optics = [
        optical_complement(cap, seen)
        for cap, seen in zip(captures[:2], expanded["opposed_views"], strict=True)
    ]
    return read | {
        "optical_checks": optics,
        "view_bands": [
            outward(v["possible_lamp_x_tiles"]) for v in read["opposed_views"]
        ],
        "step_bands": [outward(v["raw_delta_x_tiles"]) for v in read["room_transfers"]],
        "mat_bands": {
            letter: outward(v["mark_x_tiles_from_foyer_seam"])
            for letter, v in read["options"].items()
        },
        "plus_one_px": expanded,
    }


def compare(a: np.ndarray, b: np.ndarray, held: bool) -> Record:
    delta = np.max(np.abs(a.astype(np.int16) - b.astype(np.int16)), axis=-1)
    peak = int(delta.max())
    large = delta > 8
    count = int(large.sum())
    pixels_over_two = int(np.count_nonzero(delta > 2))
    regions, _ = label(large)
    sizes = np.bincount(regions.ravel())[1:]
    maximum = int(sizes.max()) if len(sizes) else 0
    mean = float(delta.mean())
    if held and count < 1100:
        raise ValueError(f"The withheld original changes only {count} RGB pixels.")
    if not held and (count > 300 or mean > 0.025 or maximum > 65):
        raise ValueError(
            f"A retained source visibly changed; over8={count}, mean={mean}, component={maximum}."
        )
    return {
        "pixel_identical": peak == 0,
        "pixels_over_two": pixels_over_two,
        "pixels_over_eight": count,
        "mean_max_delta": mean,
        "max_channel_delta": peak,
        "largest_residual_island_over_eight": maximum,
    }


def stable_fiducials(base: Record, alternate: Record, omit: int) -> None:
    for arm, after in zip(
        base["opposed_views"], alternate["opposed_views"], strict=True
    ):
        # Both take the exact same camera-local coordinates relative to blue.
        if (
            arm["row_stud_pixels"] != after["row_stud_pixels"]
            or abs(arm["board_edge_u_px"] - after["board_edge_u_px"]) > 1
        ):
            raise ValueError(
                "An unchanged exhibition strip drifted in the matched control."
            )
    for role, (a, b) in enumerate(
        zip(base["room_transfers"], alternate["room_transfers"], strict=True), 3
    ):
        if role == omit:
            continue
        for key in ("from_mark", "to_mark"):
            if max(abs(x - y) for x, y in zip(a[key], b[key], strict=True)) > 1.0:
                raise ValueError(
                    "A retained bridge landmark differs in camera coordinates."
                )


def source(root: Path, _geometry: Record, world: Record) -> Record:
    index = {(r["variant"], r["view"]): r for r in world["captures"]}
    images: dict[str, list[np.ndarray]] = {}
    readings: Record = {}

    def load_world(key: str, captures: list[Record]) -> None:
        images[key] = [native(root, capture) for capture in captures]
        readings[key] = fit_reading(images[key], captures)

    original = original_images(root)
    for variant in VARIANTS:
        supplied = original[variant]
        expected = [index[variant, role] for role in SOURCE]
        if tuple(item["view"] for item in supplied) != SOURCE or any(
            (a["path"], a["sha256"]) != (b["path"], b["sha256"])
            for a, b in zip(supplied, expected, strict=True)
        ):
            raise ValueError("Frozen originals and the Blender capture receipt differ.")
        load_world(variant, expected)

    controls = {}
    for omit in SOURCE:
        name = f"omit_{omit}"
        load_world(name, [index["base", 10 * omit + role] for role in SOURCE])
        stable_fiducials(readings["base"], readings[name], omit)
        controls[name] = {
            str(role): compare(a, b, role == omit)
            for role, a, b in zip(SOURCE, images["base"], images[name], strict=True)
        }

    stress = {}
    for role in (1, 2):
        cap = index["base", 80 + role]
        rgb = native(root, cap)
        read = silhouette(rgb, MARK_PAD, role)
        reduced = np.asarray(
            Image.fromarray(rgb).resize((768, 576), Image.Resampling.LANCZOS)
        )
        red_fraction = np.nonzero(ink(reduced, GLOBE_COLOR))
        if len(red_fraction[0]) < 200:
            raise ValueError("A boundary witness is too small at normal model scale.")
        check = optical_complement(cap, read)
        _, key = role_world(cap["variant"], cap["view"])
        test = float(STATES[key].lamp_x)
        boundary = readings["base"]["opposed_views"][role - 1]["possible_lamp_x_tiles"]
        gap = boundary[0] - test if role == 1 else test - boundary[1]
        if not 0 < gap < 0.20:
            raise ValueError(
                f"Bright stress control is not close to source boundary: {test}, {boundary}."
            )
        stress[str(role)] = check | {
            "red_matching_pixels_at_768": len(red_fraction[0]),
            "distance_beyond_excluded_boundary_tiles": gap,
            "sha256": cap["sha256"],
        }

    evidence = {
        "readings": readings,
        "matched_controls": controls,
        "near_boundary_positive_images": stress,
        "assumptions": [
            "A level pinhole photograph puts the globe center and the floor point directly under it on the same image column.",
            "The complete lamp support fits in the two pitched frames, and evaluated mesh ray checks exclude any foreground occluder besides the opaque board.",
            "The red patch is visible for the entire source-derived exposed interval, using ordered projective interpolation and a boundary patch margin.",
            "All transfer centers lie on the visible tiled lattice. Native ivory-corner signatures are compared after applying the fixed arrow sign.",
            "A mat is left-oriented according to its own arrow, in the horizontal plane. Unknown coordinates are allowed to vary over the complete recovered interval.",
        ],
    }
    return json.loads(json.dumps(evidence))

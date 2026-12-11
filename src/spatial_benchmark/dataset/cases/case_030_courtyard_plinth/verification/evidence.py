"""Measure the former volume and four rays from original RGB feature marks."""

from colorsys import rgb_to_hsv
from fractions import Fraction
from itertools import combinations, product
from json import dumps, loads
from math import ceil, floor
from pathlib import Path
from statistics import median

from PIL import Image

from spatial_benchmark.dataset.artifacts import read_json, sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_030_courtyard_plinth.layout import (
    LETTERS,
    ORIGINALS,
    STATE_NAMES,
)
from spatial_benchmark.dataset.packets.originals import original_images
from spatial_benchmark.verification.evidence.floor_bounds import FloorBounds

Range = tuple[int, int]
Box = tuple[Range, Range]
Point = tuple[Fraction, Fraction]
TILE = 500
HUES = {
    "amber": (0.06, 0.16),
    "blue": (0.49, 0.71),
    "red": (0.0, 0.065),
    "green": (0.21, 0.47),
}


def band(points: list[Fraction]) -> Range:
    return floor(min(points)), ceil(max(points))


def vertices(point: list[int], radius: int) -> list[Point]:
    return [
        (Fraction(x), Fraction(y))
        for x, y in product(*[(v - radius, v + radius) for v in point])
    ]


def sub(p: Point, q: Point) -> Point:
    return p[0] - q[0], p[1] - q[1]


def cross(p: Point, q: Point) -> Fraction:
    return p[0] * q[1] - p[1] * q[0]


def sign_area(points: list[list[int]], radius: int) -> Range:
    return band(
        [
            cross(sub(b, a), sub(c, a))
            for a, b, c in product(*(vertices(p, radius) for p in points))
        ]
    )


def invert_floor(grid: FloorBounds, mark: list[int], radius: int) -> Box:
    return tuple(
        (floor(TILE * (a + origin)), ceil(TILE * (b + origin)))
        for origin, (a, b) in zip(
            grid.tile_origin, grid.ground_band(mark, radius), strict=True
        )
    )


def calibration(pixels: Record) -> FloorBounds:
    if len(pixels["grout"]) < 8:
        raise ValueError("Each courtyard view needs a broad grout calibration.")
    samples = [
        [*row["pixel"], *(value / TILE for value in row["court_mm"])]
        for row in pixels["grout"]
    ]
    grid = FloorBounds.fit(samples, [pixels["grout_radius_px"]] * len(samples))
    if grid.calibration_residual > 2.5:
        raise ValueError("The marked grout crossings do not share a plane chart.")
    return grid


def triangle_bands(
    mark: list[int],
    radius: int,
    shoes: list[list[int]],
    readings: list[Box],
    anchor_radius: int,
) -> Box:
    coords: tuple[list[Fraction], list[Fraction]] = ([], [])
    anchors = list(product(*(vertices(p, anchor_radius) for p in shoes)))
    determinants = [cross(sub(b, a), sub(c, a)) for a, b, c in anchors]
    if min(determinants) <= 0 <= max(determinants):
        raise ValueError("Possible degenerate support triangle in the original crop.")
    for (a, b, c), det in zip(anchors, determinants, strict=True):
        for query in vertices(mark, radius):
            q = sub(query, a)
            u, v = cross(q, sub(c, a)) / det, cross(sub(b, a), q) / det
            weights = (1 - u - v, u, v)
            for axis, values in enumerate(coords):
                contributions = [
                    sorted((w * box[axis][0], w * box[axis][1]))
                    for w, box in zip(weights, readings, strict=True)
                ]
                values.extend(sum(term[i] for term in contributions) for i in (0, 1))
    return tuple(band(axis) for axis in coords)


def intersect(boxes: list[Box]) -> Box:
    result = tuple(
        (max(box[k][0] for box in boxes), min(box[k][1] for box in boxes))
        for k in (0, 1)
    )
    if any(lo > hi for lo, hi in result):
        raise ValueError("Different identified foot triples give incompatible frames.")
    return result


def former_outline(
    under: Record, floor: Record, supports: dict[str, Box], view: Record
) -> tuple[list[Box], Record]:
    shapes = tuple(supports)
    first = sign_area([under["feet"][k] for k in shapes[:3]], under["reading_px"])
    second = sign_area([floor["feet"][k] for k in shapes[:3]], floor["reading_px"])
    if not (first[0] > 0 > second[1] or second[0] > 0 > first[1]):
        raise ValueError(
            "The image marks must force handed reversal across the pad identities."
        )
    radius = under["reading_px"] + ceil(view["shoe_to_outline_px"])
    triples = list(combinations(shapes, 3))
    corners = [
        intersect(
            [
                triangle_bands(
                    mark,
                    radius,
                    [under["feet"][k] for k in t],
                    [supports[k] for k in t],
                    under["reading_px"],
                )
                for t in triples
            ]
        )
        for mark in under["outline"]
    ]
    return corners, {
        "underside_area_px2": first,
        "floor_area_px2": second,
        "outline_pixel_radius": radius,
    }


def enclosure(corners: list[Box]) -> Record:
    inner, outer = [], []
    axes = []
    for axis in (0, 1):
        order = sorted(range(len(corners)), key=lambda i: sum(corners[i][axis]))
        axes.append(set(order[:2]))
        lo = [corners[i][axis] for i in order[:2]]
        hi = [corners[i][axis] for i in order[2:]]
        inside = max(span[1] for span in lo), min(span[0] for span in hi)
        if inside[0] >= inside[1]:
            raise ValueError(
                "Corner uncertainty does not establish opposite sides of the outline."
            )
        inner.append(inside)
        outer.append((min(span[0] for span in lo), max(span[1] for span in hi)))
    if len(axes[0] & axes[1]) != 1:
        raise ValueError(
            "The observed edge pairs do not bound a four-sided former volume."
        )
    return {"inner": inner, "outer": outer}


def ray_band(eye: Box, target: Box, x: int) -> Range:
    values = []
    for ex, ey, tx, ty in product(*eye, *target):
        if not ex < x < tx:
            raise ValueError("The eye and head boxes must flank the candidate volume.")
        values.append(ey + Fraction(x - ex, tx - ex) * (ty - ey))
    return band(values)


def visibility(eye: Box, heads: dict[str, Box], shell: Record) -> Record:
    x0, x1 = shell["outer"][0]
    lo, hi = shell["outer"][1]
    inside_lo, inside_hi = shell["inner"][1]
    witness_x = sum(shell["inner"][0]) // 2
    options = {}
    for letter, location in heads.items():
        near, far = (ray_band(eye, location, x) for x in (x0, x1))
        sweep = min(near[0], far[0]), max(near[1], far[1])
        witness = ray_band(eye, location, witness_x)
        inside_gap = min(witness[0] - inside_lo, inside_hi - witness[1])
        clear_gap = max(lo - sweep[1], sweep[0] - hi)
        if inside_gap <= 0 and clear_gap <= 0:
            raise ValueError(
                f"Option {letter} remains undecidable within raw source uncertainty."
            )
        options[letter] = {
            "witness_y": witness,
            "whole_slab_y": sweep,
            "margin_mm": max(inside_gap, clear_gap),
            "blocked": inside_gap > 0,
        }
    keys = "".join(letter for letter, row in options.items() if row["blocked"])
    if len(keys) != 1:
        raise ValueError("The raw source readout requires exactly one blocked center.")
    return {"answer": keys, "x_witness": witness_x, "choices": options}


def agrees(mark: list[int], reference: list[float], guard: float = 4) -> bool:
    return len(mark) == 2 and all(
        abs(a - b) <= guard for a, b in zip(mark, reference, strict=True)
    )


def inspected_marks(frame: Record, found: Record) -> None:
    """Reject incompatible RGB annotations after reading, without fitting to mesh coordinates."""
    view = found["view"]
    if view == 1:
        pairs = list(zip(frame["outline"], found["outline_px"], strict=True))
        pairs.extend(
            (mark, found["shoe_pixels"][name]) for name, mark in frame["feet"].items()
        )
    elif view == 2:
        pairs = [
            (mark, found["feature_px"][name]) for name, mark in frame["feet"].items()
        ]
    elif view == 3:
        pairs = [(frame["eye"], found["feature_px"]["eye"])]
    else:
        color_at = {v: k for k, v in found["target_materials"].items()}
        pairs = [
            (mark, found["target_feet_px"][color_at[color]])
            for color, mark in frame["target_bases"].items()
        ]
        pairs.extend(
            (mark, found["feature_px"][color_at[color]])
            for color, mark in frame["target_heads"].items()
        )
    if not all(agrees(mark, reference) for mark, reference in pairs):
        raise ValueError(
            f"The inspection marks do not identify the evaluated features in view {view}."
        )


def feature_colors(path: Path, frame: Record, view: int) -> None:
    if view not in (3, 4):
        return
    with Image.open(path) as original:
        if original.mode != "RGB" or list(original.size) != frame["image_size_px"]:
            raise ValueError("Use the unaltered native RGB image for source metrology.")
        if view == 3:
            u, v = frame["eye"]
            if max(original.getpixel((u, v))) > 70:
                raise ValueError("The eye mark misses the black center of the socket.")
            return
        for name, (u, v) in frame["target_heads"].items():
            lo, hi = HUES[name]
            center = original.crop((u - 2, v - 2, u + 3, v + 3))
            r, g, b = [median(channel.getdata()) / 255 for channel in center.split()]
            hue, saturation, _ = rgb_to_hsv(r, g, b)
            if saturation < 0.30 or not (
                lo <= hue <= hi or name == "red" and 0.94 <= hue
            ):
                raise ValueError(
                    f"The native target pixels do not identify the {name} head."
                )


def check_private_audits(
    root: Path, world: Record, layout: Record, images: Record, sightlines: Record
) -> None:
    world_hash = sha((root / "private/world.json").read_bytes())
    if (
        images["world_sha256"] != world_hash
        or sightlines["world_sha256"] != world_hash
        or sightlines["height_mm"] != layout["viewing_height"]
        or set(sightlines["states"]) != set(STATE_NAMES)
    ):
        raise ValueError("The omission and clutter audits must bind the dressed scene.")
    for state in sightlines["states"].values():
        if set(state) != set(LETTERS) or any(
            row["first_hit"] != f"Target head {letter}"
            or not 0 < row["distance_m"] < row["ball_center_distance_m"]
            for letter, row in state.items()
        ):
            raise ValueError("Clutter may interrupt a hypothetical eye-to-head ray.")

    captures = {(row["variant"], row["view"]): row for row in world["captures"]}
    if images["base_answer"] != world["answers"]["base"] or set(
        images["controls"]
    ) != set(map(str, ORIGINALS)):
        raise ValueError("A physical omitted-view alternative is missing.")
    for omitted in ORIGINALS:
        omission = images["controls"][str(omitted)]
        if (
            omission["answer"] != world["answers"][f"omit_{omitted}"]
            or omission["answer"] == images["base_answer"]
        ):
            raise ValueError(
                "An omitted-view alternative must change the exact answer."
            )
        for view in ORIGINALS:
            row = omission["comparison"][str(view)]
            if (
                row["base_sha256"] != captures["base", view]["sha256"]
                or row["alternate_sha256"]
                != captures["base", 10 * omitted + view]["sha256"]
                or row["retained"] != (view != omitted)
                or (
                    row["retained"]
                    and (
                        row["rgb_max"] > 2
                        or row["above_two"]
                        or row["rgb_mean"] > 0.001
                    )
                )
                or (not row["retained"] and row["rgb_exact"])
            ):
                raise ValueError(
                    "An omission image does not reproduce its held-fixed cue contract."
                )


def source(root: Path, layout: Record, world: Record) -> Record:
    provenance = root / "observations.json"
    audit = root / "private" / "omission-audit.json"
    street = root / "private" / "clutter-sightlines.json"
    notes = read_json(provenance)
    differences = read_json(audit)
    sightlines = read_json(street)
    check_private_audits(root, world, layout, differences, sightlines)
    rows = {(entry["variant"], entry["view"]): entry for entry in world["captures"]}
    render_readings = {}
    for variant, images in original_images(root).items():
        if [row["view"] for row in images] != list(ORIGINALS):
            raise ValueError("The four courtyard originals need their reviewed order.")
        captures = notes["frames"][variant]
        for picture in images:
            view = picture["view"]
            row = rows[variant, view]
            if (
                picture["sha256"] != row["sha256"]
                or picture["sha256"] != captures[str(view)]["sha256"]
            ):
                raise ValueError(
                    "Original hashes do not match the RGB marks and mesh receipt."
                )
            inspected_marks(captures[str(view)], row["findings"])
            feature_colors(root / picture["path"], captures[str(view)], view)
        before, bay, observer, rail = [captures[str(i)] for i in ORIGINALS]
        bay_fit, eye_fit, rail_fit = [
            calibration(frame) for frame in (bay, observer, rail)
        ]
        shoe_world = {
            key: invert_floor(bay_fit, p, bay["reading_px"] + 1)
            for key, p in bay["feet"].items()
        }
        corners, handed = former_outline(
            before, bay, shoe_world, rows[variant, 1]["findings"]
        )
        shell = enclosure(corners)
        eye = invert_floor(eye_fit, observer["eye"], observer["reading_px"] + 1)
        bases = {
            letter: invert_floor(
                rail_fit,
                rail["target_bases"][layout["targets"][letter]["color"]],
                rail["reading_px"]
                + ceil(rows[variant, 4]["findings"]["base_to_ground_px"]),
            )
            for letter in LETTERS
        }
        render_readings[variant] = {
            "pad_bounds_mm": shoe_world,
            "old_corners_mm": corners,
            "eye_mm": eye,
            "target_mm": bases,
            "handedness": handed,
            **shell,
            **visibility(eye, bases, shell),
        }

    return {
        "observations_sha256": sha(provenance.read_bytes()),
        "omission_audit_sha256": sha(audit.read_bytes()),
        "clutter_audit_sha256": sha(street.read_bytes()),
        "premises": notes["premises"],
        "readings": loads(dumps(render_readings)),
        "omission_audit": differences,
        "clutter_sightlines": sightlines,
    }

"""Recover the handoffs, guide assignments and contact bounds from original RGB."""

from math import ceil, floor
from pathlib import Path
from typing import Any

from PIL import Image

from spatial_benchmark.dataset.artifacts import read_json
from spatial_benchmark.dataset.cases.case_011_instrument_routes.layout import (
    FACES,
    OPTIONS,
    RIM_SCREWS,
    SIZE,
    VIEWS,
)
from spatial_benchmark.dataset.packets.originals import original_images
from spatial_benchmark.verification.evidence.floor_bounds import FloorBounds

Record = dict[str, Any]
Point = list[int]
MARK_RADIUS_PX = 2.0
CONTACT_RADIUS_MM = 12
CAMERA_AXIS_RADIUS_PX = 26.0


def marks_from_original(
    image: Image.Image, row: Record, render: Record, view: int
) -> dict[str, Point]:
    marks = row["marks"]
    projected = render["projected_marks"]
    if not marks or not row["support"].strip():
        raise ValueError(
            "A source image needs the actual landmarks behind each reading."
        )

    for tag, mark in marks.items():
        if (
            tag not in projected
            or len(mark) != 2
            or not all(
                type(coordinate) is int and 2 <= coordinate < extent - 2
                for coordinate, extent in zip(mark, image.size, strict=True)
            )
        ):
            raise ValueError(f"Bad native pixel mark in view {view}: {tag} {mark}.")
        error = max(abs(a - b) for a, b in zip(mark, projected[tag], strict=True))
        tolerance = 23 if tag.startswith("badge:") else 5
        if error > tolerance:
            raise ValueError(
                f"Raw RGB mark in view {view} differs from its surveyed physical object: "
                f"{tag} recorded {mark}, projected {projected[tag]}."
            )
    return marks


def check_dolly_indices(image: Image.Image, marks: dict[str, Point], view: int) -> None:
    axis = 0 if view == 3 else 1
    forward = 1 if view == 3 else -1
    for tag, sign in zip(FACES[2], (1, -1), strict=True):
        index = marks[f"index:{tag}"]
        origin = marks[f"index-origin:{tag}"]
        offset = forward * sign * (index[axis] - origin[axis])
        red, green, blue = image.getpixel(tuple(index))
        if offset < 7 or red < max(green, blue) + 15:
            raise ValueError(f"The signed index pin is not resolved in view {view}.")


def chart(m: dict[str, Point], key: str) -> FloorBounds:
    screws = [m[f"{key}:screw{i}"] for i in range(4)]
    fiducials = [
        [*mark, u / 1000, v / 1000]
        for mark, (u, v) in zip(screws, RIM_SCREWS, strict=True)
    ]
    if max(mark[0] for mark in screws) - min(mark[0] for mark in screws) < 160:
        raise ValueError("The image does not resolve the width of the common case rim.")
    return FloorBounds.fit(fiducials, [MARK_RADIUS_PX] * len(screws))


def box_at(
    calibration: FloorBounds, mark: Point, depth_mm: int, above_rim: bool
) -> list[list[int]]:
    bands = calibration.ground_band(mark, MARK_RADIUS_PX)
    # Each rig points nearly vertically. The reviewed pose keeps the optical
    # nadir in the central 52px box in native originals. A mark above the
    # anchor plane back-projects further away from that center than its true
    # vertical axis. A mark below the anchor plane moves the other way.
    axis = calibration.ground_band([SIZE[0] / 2, SIZE[1] / 2], CAMERA_AXIS_RADIUS_PX)
    bounded = []
    for point, foot in zip(bands, axis, strict=True):
        lo, hi = point
        lower, upper = (foot[0] - hi, foot[1] - lo)
        if not above_rim:
            lower, upper = -upper, -lower
        bounded.append(
            [
                floor(lo * 1000) - (depth_mm if lower < 0 else 0),
                ceil(hi * 1000) + (depth_mm if upper > 0 else 0),
            ]
        )
    return bounded


def read_pad(
    m: dict[str, Point], key: str, image: Image.Image, depth_mm: int
) -> list[list[int]]:
    raw = [m[f"{key}:pad{i}"] for i in range(4)]
    center = [round(sum(p[k] for p in raw) / 4) for k in (0, 1)]
    color = image.getpixel(tuple(center))
    if color[0] < color[1] + 14 or color[0] < color[2] + 23:
        raise ValueError(
            f"The marked pin area in {key} does not show the copper surface."
        )

    calibration = chart(m, key)
    corners = [box_at(calibration, p, depth_mm, False) for p in raw]
    sides = ((0, 0, 3), (0, 1, 2), (1, 0, 1), (1, 2, 3))
    bands = []
    for axis, a, b in sides:
        one, other = corners[a][axis], corners[b][axis]
        overlap = [max(one[0], other[0]), min(one[1], other[1])]
        if overlap[0] > overlap[1]:
            raise ValueError("The two marked corners do not support a common pad edge.")
        bands.append(overlap)

    if bands[0][1] >= bands[1][0] or bands[2][1] >= bands[3][0]:
        raise ValueError(
            "The copper rectangle is not resolved in the permanent case chart."
        )
    return bands


def match_couplers(m: dict[str, Point], phase: int) -> list[int]:
    donor = [m[f"badge:{tag}"] for tag in FACES[phase]]
    receiving = [m[f"badge:{tag}"] for tag in FACES[phase + 1]]
    if max(a[0] for a in donor) + 200 >= min(b[0] for b in receiving):
        raise ValueError("The two sides of the bridge are not separately visible.")

    pairs = []
    for b in receiving:
        near = [i for i, a in enumerate(donor) if abs(b[1] - a[1]) <= 35]
        if len(near) != 1:
            raise ValueError("The original does not establish the adjoining receiver.")
        pairs.append(near[0])
    if sorted(pairs) != [0, 1]:
        raise ValueError("The two loaded cases must have separate receiving carriers.")

    for row in range(2):
        a, b = m[f"coupler:{row}:0"], m[f"coupler:{row}:1"]
        station_y = sorted(point[1] for point in donor)[row]
        left = max(p[0] for p in donor)
        right = min(p[0] for p in receiving)
        if not all(left < p[0] < right for p in (a, b)):
            raise ValueError(
                "The paired coupling latches are not between the carriers."
            )
        if not min(a[1], b[1]) + 35 < station_y < max(a[1], b[1]) - 35:
            raise ValueError("A transfer tongue does not span its indexed rail row.")
    return pairs


def match_tracks(m: dict[str, Point]) -> list[int]:
    delivery = [m[f"badge:{tag}"] for tag in FACES[2]]
    gates = [m["bar:1:0"], m["bar:3:1"]]
    split_x = (gates[0][0] + gates[1][0]) / 2
    order = [
        min(range(2), key=lambda k: delivery[k][0]),
        max(range(2), key=lambda k: delivery[k][0]),
    ]
    if (
        order[0] == order[1]
        or not delivery[order[0]][0] < split_x < delivery[order[1]][0]
    ):
        raise ValueError(
            "The photographed dollies do not resolve the fork assignments."
        )
    for k, index in enumerate(order):
        start, end = delivery[index], gates[k]
        chain = [m[f"path:{k}:{n}"] for n in range(1, 4)]
        if not (
            start[1] > chain[0][1] > chain[1][1] > chain[2][1] > end[1]
            and all((p[0] < split_x) == (k == 0) for p in chain)
            and abs(end[0] - chain[2][0]) < 32
            and abs(start[0] - chain[0][0]) < 45
        ):
            raise ValueError("A marked guide is broken, switched, or visibly unbound.")
    return order


def read_originals(
    frames: list[Record],
    annotated: list[Record],
    by_view: dict[int, Record],
    root: Path,
) -> Record:
    if tuple(record["view"] for record in frames) != VIEWS:
        raise ValueError(
            "The two handoffs and the four other originals must be in order."
        )
    marks = {}
    for raw, row in zip(frames, annotated, strict=True):
        view = raw["view"]
        evaluated = by_view[view]
        if (row["view"], row["sha256"], evaluated["sha256"]) != (
            view,
            raw["sha256"],
            raw["sha256"],
        ):
            raise ValueError("The RGB observations belong to another original.")
        with Image.open(root / raw["path"]) as image:
            if image.size != SIZE or image.mode != "RGB":
                raise ValueError("Use the exact full-size RGB source originals.")
            marks[view] = marks_from_original(image, row, evaluated["findings"], view)
            if view in (3, 4):
                check_dolly_indices(image, marks[view], view)
    return marks


def local_yaw(marks: dict[str, Point]) -> int:
    key = marks["seated:key"]
    left_side = [marks["seated:screw0"], marks["seated:screw3"]]
    right_side = [marks["seated:screw1"], marks["seated:screw2"]]
    center = sum(p[0] for p in (*left_side, *right_side)) / 4
    sign = 1 if key[0] > center else -1
    if abs(key[0] - center) < 125 or any(
        sign * (right[0] - left[0]) < 160
        for left, right in zip(left_side, right_side, strict=True)
    ):
        raise ValueError(
            "The brass key does not resolve the sign of the dock orientation."
        )
    return sign


def rgb_band_support(
    root: Path, frames: list[Record], marks: Record, by_view: dict[int, Record]
) -> Record:
    readings = list(zip(("intake0", "intake1"), FACES[0], strict=True))
    pads_by_cart = []
    with Image.open(root / frames[0]["path"]) as image:
        for case_key, cart_id in readings:
            tray = marks[1]
            anchors = [tray[f"{case_key}:screw{i}"] for i in range(4)]
            x0, _ = tray[f"badge:{cart_id}"]
            y0 = tray[f"badge:{cart_id}"][1]
            if not min(x for x, _ in anchors) - 86 < x0 < min(
                x for x, _ in anchors
            ) - 8 or not min(y for _, y in anchors) < y0 < max(y for _, y in anchors):
                raise ValueError(
                    "The open pad cannot be assigned to its intake carrier."
                )
            renderer_pad = by_view[1]["findings"]["pad_to_rim_parallax_mm"]
            pads_by_cart.append(read_pad(tray, case_key, image, renderer_pad))

    # Rank the two observed footprints by their keyed axis. Both remain bound to
    # the intake cart on their own pictured platform.
    pad_order = [int(pad[0][0] > 0) for pad in pads_by_cart]
    if sorted(pad_order) != [0, 1] or any(
        pad[0][1] < 0 < pad[1][0] for pad in pads_by_cart
    ):
        raise ValueError("The open originals do not separate the two pad identities.")
    pads = [pads_by_cart[pad_order.index(i)] for i in range(2)]
    probes = {}
    yaw = []
    for k in (5, 6):
        row = marks[k]
        bay = k - 5
        for n in range(1 if bay == 0 else 3):
            if (
                abs(
                    row[f"bar:{1 if bay == 0 else 3}:{n}"][1]
                    - row[f"bar:{1 if bay == 0 else 3}:0"][1]
                )
                > 5
            ):
                raise ValueError(
                    "The threshold identification is not a common bar fitting."
                )
        yaw.append(local_yaw(row))
        chart_at_dock = chart(row, "seated")
        depth = by_view[k]["findings"]["probe_cap_to_rim_parallax_mm"]
        for letter in OPTIONS[2 * bay : 2 * bay + 2]:
            probes[letter] = box_at(chart_at_dock, row[f"probe:{letter}"], depth, True)
    return {
        "pad_order": pad_order,
        "first": match_couplers(marks[2], 0),
        "second": match_couplers(marks[3], 1),
        "fork": match_tracks(marks[4]),
        "yaw": yaw,
        "pads_mm": pads,
        "probes_case_mm": probes,
    }


def decision(evidence: Record) -> tuple[str, dict[str, int]]:
    related = evidence["pad_order"]
    for step in ("first", "second", "fork"):
        related = [related[index] for index in evidence[step]]
    margins = {}
    for i, name in enumerate(OPTIONS):
        left, right, lower, upper = evidence["pads_mm"][related[i // 2]]
        u, v = evidence["probes_case_mm"][name]
        enters = min(u[0] - left[1], right[0] - u[1], v[0] - lower[1], upper[0] - v[1])
        exits = max(left[0] - u[1], u[0] - right[1], lower[0] - v[1], v[0] - upper[1])
        if max(enters, exits) <= CONTACT_RADIUS_MM:
            raise ValueError(f"Unresolved original-derived contact at probe {name}.")
        margins[name] = enters if enters > 0 else -exits
    return "".join(name for name, value in margins.items() if value > 0), margins


def source(root: Path, geometry: Record, world: Record) -> Record:
    observed = read_json(root / "observations.json")
    if not observed["depth_assumptions"] or not observed["camera_model"]:
        raise ValueError(
            "The raw registrations need visible support and parallax allowances."
        )
    by_capture = {(row["variant"], row["view"]): row for row in world["frames"]}
    results = {}
    for name, frames in original_images(root).items():
        by_view = {view: by_capture[name, view] for view in VIEWS}
        marks = read_originals(frames, observed["rows"][name], by_view, root)
        evidence = rgb_band_support(root, frames, marks, by_view)
        chosen, margins = decision(evidence)
        results[name] = evidence | {"answer": chosen, "source_margin_mm": margins}
    return observed | {"instrument_metrology": results}

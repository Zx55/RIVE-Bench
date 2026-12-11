"""Recover the rail path and reach intervals from bound native RGB originals."""

from __future__ import annotations

from itertools import product
from json import dumps, loads
from math import ceil, floor, sqrt
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_010_rail_demonstrator.layout import (
    ANCHOR_PAINTS,
    ARM_LOCATORS,
    ARM_PIVOT,
    ARM_ELBOW,
    DRIVE_STOP,
    POST_MARK,
    ARM_TIP,
    CROWN,
    DECK_PITCH,
    DETENT,
    LOCATORS,
    PAD_PAINTS,
    SCALE_TICK,
    SOURCE,
    TARGET,
    TRACK_CENTER,
    decode,
)
from spatial_benchmark.dataset.cases.case_010_rail_demonstrator.motion import (
    STOPS,
    CONTACT_RADIUS,
    WAND_GRID_PITCH,
    WORLDS,
    World,
    complete_runs,
    verdict,
)
from spatial_benchmark.dataset.packets.originals import VARIANTS, original_images
from spatial_benchmark.verification.evidence.floor_bounds import FloorBounds
from spatial_benchmark.verification.evidence.metrology import on_floor

RGB = tuple[int, int, int]
Band = tuple[int, int]
Box = tuple[Band, Band]
REFERENCE_PAD_PX = 1.5
FEATURE_PAD_PX = 2.5
RIGID_ROLE_VIEWS = (1, 3, 4, 5)


def marks(
    image: np.ndarray,
    color: RGB,
    count: int,
    *,
    tolerance: int = 0,
    minimum_pixels: int = 11,
) -> list[list[float]]:
    mask = np.all(np.abs(image.astype(np.int16) - color) <= tolerance, axis=2)
    labels, count_found = ndimage.label(mask)
    objects = ndimage.find_objects(labels)
    points = []
    for number in range(1, count_found + 1):
        bounds = objects[number - 1]
        crop = labels[bounds] == number
        if int(crop.sum()) < minimum_pixels:
            continue
        y, x = ndimage.center_of_mass(crop)
        points.append([float(x + bounds[1].start), float(y + bounds[0].start)])
    if len(points) != count:
        raise ValueError(
            f"Expected {count} measured regions for {color}, read {points}."
        )
    return points


def pixels(path: Path) -> np.ndarray:
    with Image.open(path) as image:
        return np.asarray(image.convert("RGB"))


def calibration(image: np.ndarray, role: int) -> tuple[FloorBounds, list[list[float]]]:
    # The four colored pegs sit on measured 200 mm deck or 100 mm jig grid lines.
    chart = ARM_LOCATORS if role == 6 else LOCATORS
    grid = [
        [*marks(image, paint, 1)[0], x / 1000, y / 1000]
        for paint, (x, y) in zip(ANCHOR_PAINTS, chart, strict=True)
    ]
    fit = FloorBounds.fit(grid, [REFERENCE_PAD_PX] * 4)
    assert fit.calibration_residual < 0.001
    return fit, grid


def millimeter_band(fit: FloorBounds, mark: list[float], pad_extra: float) -> Box:
    x, y = fit.ground_band(mark, FEATURE_PAD_PX + pad_extra)

    def outward(band: tuple[float, float]) -> Band:
        return floor(1000 * band[0] - 1e-5), ceil(1000 * band[1] + 1e-5)

    origin_x, origin_y = fit.tile_origin
    return (
        outward((x[0] + origin_x, x[1] + origin_x)),
        outward((y[0] + origin_y, y[1] + origin_y)),
    )


def squared_range(first: Box, second: Box) -> Band:
    parts = []
    for (a, b), (c, d) in zip(first, second, strict=True):
        lo, hi = a - d, b - c
        parts.append(
            (0 if lo <= 0 <= hi else min(lo * lo, hi * hi), max(lo * lo, hi * hi))
        )
    return sum(v[0] for v in parts), sum(v[1] for v in parts)


def observed_pitch(image: np.ndarray, fit: FloorBounds, role: int) -> Record:
    # The small colored ticks include antialiased outlines in the frame survey.
    ticks = marks(image, SCALE_TICK, 2, tolerance=20, minimum_pixels=4)
    band = squared_range(*(millimeter_band(fit, p, 0) for p in ticks))
    pitch = WAND_GRID_PITCH if role == 6 else DECK_PITCH
    if not band[0] <= pitch**2 <= band[1]:
        raise ValueError(
            f"The physical scale ticks do not support the stated pitch in role {role}."
        )
    return {
        "tick_centers_px": ticks,
        "distance_band_mm": [floor(sqrt(band[0])), ceil(sqrt(band[1]))],
        "stated_pitch_mm": pitch,
    }


def open_chart(
    image: np.ndarray, fit: FloorBounds, pad_extra: float
) -> tuple[list[dict[str, object]], str, dict[str, object]]:
    raw = marks(image, DETENT, 8)
    pos = on_floor(np.array(raw), fit.nominal_inverse) * 1000
    rows = sorted(range(8), key=lambda i: pos[i][1])
    ordered = [
        idx for k in (0, 4) for idx in sorted(rows[k : k + 4], key=lambda i: pos[i][0])
    ]
    stops = [
        {
            "px": raw[idx],
            "center": pos[idx].tolist(),
            "box": millimeter_band(fit, raw[idx], pad_extra),
        }
        for idx in ordered
    ]
    assert max(stop["box"][1][1] for stop in stops[:4]) < min(
        stop["box"][1][0] for stop in stops[4:]
    )

    left = (stops[1]["center"][0] + stops[5]["center"][0]) / 2 + 235
    right = (stops[2]["center"][0] + stops[6]["center"][0]) / 2 - 235
    inner = np.meshgrid(np.arange(left, right, 3), np.arange(-515, 516, 3))
    plane = np.stack((*inner, np.ones(inner[0].shape) * 1000), axis=-1)
    chart_pixels = plane @ np.linalg.inv(fit.nominal_inverse).T
    chart_pixels = (
        (1000 * chart_pixels[..., :2] / chart_pixels[..., 2:]).round().astype(int)
    )
    rail = np.all(
        image[chart_pixels[..., 1], chart_pixels[..., 0]] == TRACK_CENTER, axis=2
    )
    components, _ = ndimage.label(rail)
    y_bottom = round((stops[1]["center"][1] + 515) / 3)
    y_top = round((stops[5]["center"][1] + 515) / 3)

    # Samples stay inside the smooth visible strip between the two rows of port stops.
    nw, ne = int(components[y_top, 1]), int(components[y_top, -2])
    sw, se = int(components[y_bottom, 1]), int(components[y_bottom, -2])
    assert min(nw, ne, sw, se) > 0
    if nw == ne and sw == se and nw != sw:
        connector = "through"
    elif nw == sw and ne == se and nw != ne:
        connector = "returns"
    else:
        raise ValueError(f"Unresolved track connector {nw, ne, sw, se}.")

    # Then check the two outside returns plus the four straight exterior segments.
    exterior = ((0, 1), (2, 3), (4, 5), (6, 7))
    outward = []
    for a, b in exterior:
        first, second = np.asarray(stops[a]["center"]), np.asarray(stops[b]["center"])
        projected = np.array(
            [
                np.linalg.inv(fit.nominal_inverse) @ [*m / 1000, 1]
                for m in np.linspace(first, second, 11)[1:-1]
            ]
        )
        ix, iy = (1000 * projected[:, :2] / projected[:, 2:]).round().astype(int).T
        assert np.all(image[iy, ix] == TRACK_CENTER)
        outward.append(
            {
                "stops": [a, b],
                "painted_centerline_samples_px": np.stack((ix, iy), axis=1).tolist(),
            }
        )

    for a, b, direction in ((0, 4, -1), (3, 7, 1)):
        curb_x = (stops[a]["center"][0] + stops[b]["center"][0]) / 2
        x_coordinates = curb_x + direction * np.arange(62, 283, 3)
        ys = np.arange(-515, 516, 3)
        xs, sample_y = np.meshgrid(x_coordinates, ys)
        plane = np.stack((xs, sample_y, np.full(xs.shape, 1000)), axis=-1)
        rotated = plane @ np.linalg.inv(fit.nominal_inverse).T
        sample = (1000 * rotated[..., :2] / rotated[..., 2:]).round().astype(int)
        coverage = np.all(image[sample[..., 1], sample[..., 0]] == TRACK_CENTER, axis=2)
        labels, _ = ndimage.label(coverage)
        first, second = (
            int(labels[round((stops[n]["center"][1] + 515) / 3), 1]) for n in (a, b)
        )
        assert first == second and first > 0
        outward.append({"stops": [a, b], "visible_turn_connected_component": first})

    return (
        stops,
        connector,
        {"component_ids_NW_NE_SW_SE": [nw, ne, sw, se], "exterior": outward},
    )


def read_occupancy(
    image: np.ndarray,
    fit: FloorBounds,
    stops: list[dict[str, object]],
    role: int,
    pad_extra: float,
) -> dict[str, object]:
    points = marks(image, CROWN, 2)
    hits = []
    for point in points:
        # Crown centers sit above the datum plate in the angled surveys.
        # This allows the complete 156 mm height over the largest 15-degree tilt.
        position = padded(millimeter_band(fit, point, pad_extra), 45)
        distances = [squared_range(position, stop["box"]) for stop in stops]
        chosen = [i for i, (_, hi) in enumerate(distances) if hi < 200**2]
        assert len(chosen) == 1, (role, point, position, distances)
        other_lower = min(lo for i, (lo, _) in enumerate(distances) if i not in chosen)
        assert other_lower > 420**2, (role, point, position, other_lower)
        hits.append(
            {
                "px": point,
                "position_box_mm": position,
                "stop": chosen[0],
                "assigned_error_upper_mm": sqrt(distances[chosen[0]][1]),
                "nearest_other_lower_mm": sqrt(other_lower),
            }
        )
    if role == 1:
        painted = marks(image, TARGET, 1)[0]
        selected = min(
            hits, key=lambda h: np.linalg.norm(np.asarray(h["px"]) - painted)
        )
        assert np.linalg.norm(np.asarray(selected["px"]) - painted) < 3
        hits.sort(key=lambda h: h["stop"] != selected["stop"])
    else:
        assert not np.any(np.all(image == TARGET, axis=2))
    return {"occupancy": tuple(h["stop"] for h in hits), "raw_carrier_matches": hits}


def interval_answer(
    endpoint: Box,
    pads: list[Box],
    arm: Band,
) -> dict[str, object]:
    radius = sqrt(arm[0]), sqrt(arm[1])
    lower = [squared_range(endpoint, pad) for pad in pads]
    result = {}
    for label, band in zip("ABCD", lower, strict=True):
        near, far = sqrt(band[0]), sqrt(band[1])
        if band[1] < arm[0]:
            result[label] = {
                "reachable": True,
                "distance_mm": [near, far],
                "clearance_margin_mm": radius[0] - far,
            }
        elif band[0] > arm[1]:
            result[label] = {
                "reachable": False,
                "distance_mm": [near, far],
                "clearance_margin_mm": near - radius[1],
            }
        else:
            result[label] = {"reachable": None, "distance_mm": [near, far]}
    return {
        "radius_mm": radius,
        "answer": "".join(
            label for label, state in result.items() if state["reachable"]
        ),
        "all_options_separated": all(
            state["reachable"] is not None for state in result.values()
        ),
        "verdicts": result,
    }


def diff_band(a: Band, b: Band) -> Band:
    return a[0] - b[1], a[1] - b[0]


def sweep_ray_bounds(center: Box, post: Box, target: Box) -> tuple[Band, float]:
    # Corner extrema bound the multi-affine determinant and its sign.
    trials = [
        (
            (px - cx) * (ty - cy) - (py - cy) * (tx - cx),
            sqrt((ty - cy) ** 2 + (tx - cx) ** 2),
        )
        for cx, cy, px, py, tx, ty in product(*center, *post, *target)
    ]
    crosses = [cross for cross, _ in trials]
    assert min(crosses) > 0 or max(crosses) < 0
    # With sign fixed, distance is affine in the post. At either fixed line
    # end it is a positive sine over the feasible bearings of the other end,
    # so a minimum is attained at a corner with an extreme bearing.
    return (min(crosses), max(crosses)), min(abs(x) / length for x, length in trials)


def inner_post_radius(image: np.ndarray, fit: FloorBounds, pad_extra: float) -> int:
    """Read a conservative inner radius from the connected top-cap pigment."""
    regions, _ = ndimage.label(np.all(image == POST_MARK, axis=2))
    counts = np.bincount(regions.ravel())
    counts[0] = 0
    top = regions == counts.argmax()
    chords = [np.flatnonzero(row) for row in top]
    row = max(
        (i for i, xs in enumerate(chords) if len(xs) > 1),
        key=lambda i: chords[i][-1] - chords[i][0],
    )
    ends = [[float(x), float(row)] for x in (chords[row][0], chords[row][-1])]
    diameter, _ = fit.aligned_span(*ends, 0, FEATURE_PAD_PX + pad_extra)
    return diameter // 2


def sweep_bands(
    center: Box,
    target: Box,
    post: Box,
    stalk: Band,
    inner_radius: int,
    clockwise: bool,
) -> tuple[bool, Record]:
    qy = diff_band(post[1], center[1])
    ty = diff_band(target[1], center[1])
    qnear, qfar = squared_range(center, post)
    radius_cap = max(stalk[1], sqrt(squared_range(center, target)[1]))
    if sqrt(qnear) > radius_cap + CONTACT_RADIUS:
        return True, {
            "radial_exit_margin_mm": sqrt(qnear) - radius_cap - CONTACT_RADIUS
        }
    # The signed order within the shared lower half is strict over source boxes.
    assert qy[1] < 0 and ty[1] < 0
    cross, target_gap = sweep_ray_bounds(center, post, target)
    inside = cross[1] < 0 if clockwise else cross[0] > 0
    if inside:
        margin = stalk[0] + inner_radius - sqrt(qfar)
        assert margin > 0, (center, target, post, stalk, inner_radius, margin)
        return False, {
            "incursion_radius_margin_mm": margin,
            "cross_mm2": cross,
        }

    clearance = min(-qy[1], target_gap) - CONTACT_RADIUS
    assert clearance > 0, (
        center,
        target,
        post,
        stalk,
        inner_radius,
        clockwise,
        cross,
        clearance,
    )
    return True, {"arc_clearance_margin_mm": clearance, "cross_mm2": cross}


def receipt(
    files: dict[int, Path], world: World, pad_extra: float
) -> dict[str, object]:
    images = {k: pixels(f) for k, f in files.items()}
    camera = {k: calibration(im, k) for k, im in images.items()}
    stops, connector, observed_routes = open_chart(images[2], camera[2][0], pad_extra)
    observed = {
        k: read_occupancy(images[k], camera[k][0], stops, k, pad_extra)
        for k in RIGID_ROLE_VIEWS
    }
    initial = observed[1]["occupancy"]
    stopped = tuple(observed[k]["occupancy"] for k in (3, 4, 5))
    candidate_terminals = {
        topology: sorted(
            {run[-1][0] for run in complete_runs(topology, initial, stopped)}
        )
        for topology in ("through", "returns")
    }
    inferred_runs = complete_runs(connector, initial, stopped)
    terminals = sorted({run[-1][0] for run in inferred_runs})
    assert len(terminals) == 1 and terminals[0] == world.occupancies[-1][0]
    if world == WORLDS["base"]:
        through, returns = candidate_terminals.values()
        if len(through) != 1 or len(returns) != 1 or through == returns:
            raise ValueError(
                "The opaque carrier photos must admit two distinct tracked terminals."
            )
    pitches = {k: observed_pitch(images[k], camera[k][0], k) for k in (5, 6, 7)}
    pivot, tip = (marks(images[6], p, 1)[0] for p in (ARM_PIVOT, ARM_TIP))
    arm = squared_range(
        *(millimeter_band(camera[6][0], p, pad_extra) for p in (pivot, tip))
    )
    pad_pixels = [marks(images[7], color, 1)[0] for color in PAD_PAINTS]
    pads = [padded(millimeter_band(camera[7][0], p, pad_extra), 4) for p in pad_pixels]
    center = padded(stops[terminals[0]]["box"], 1)
    answer = interval_answer(center, pads, arm)
    elbow = marks(images[6], ARM_ELBOW, 1)[0]
    fixed_stalk = tuple(
        camera[6][0].aligned_span(pivot, elbow, 0, FEATURE_PAD_PX + pad_extra)
    )
    # The height difference between the fixed flange and its marker allows 12 mm
    # of extra plan jitter; the signed flank is still far from the parked axis.
    pin = millimeter_band(
        camera[6][0], marks(images[6], DRIVE_STOP, 1)[0], pad_extra + 11
    )
    assert pin[1][0] > 0 or pin[1][1] < 0
    clockwise = pin[1][0] > 0
    assert clockwise == world.clockwise
    visible_post = marks(images[7], POST_MARK, 1)[0]
    post = padded(millimeter_band(camera[7][0], visible_post, pad_extra), 7)
    inner_radius = inner_post_radius(images[7], camera[7][0], pad_extra)
    control = {}
    for letter, target in zip("ABCD", pads, strict=True):
        info = answer["verdicts"][letter]
        if not info["reachable"]:
            info["sweep_clear"] = None
            continue
        clear, witness = sweep_bands(
            center, target, post, fixed_stalk, inner_radius, clockwise
        )
        info["sweep_clear"] = clear
        if not clear:
            info["reachable"] = False
        control[letter] = witness
    answer["answer"] = "".join(
        c for c, row in answer["verdicts"].items() if row["reachable"]
    )
    answer["sweep"] = {
        "clockwise": clockwise,
        "post_box_mm": post,
        "stalk_band_mm": fixed_stalk,
        "inner_post_radius_lower_mm": inner_radius,
        "checks": control,
    }
    assert (
        answer["all_options_separated"] and answer["answer"] == verdict(world)["answer"]
    ), (world, answer)
    return {
        "sha256": {k: sha(f.read_bytes()) for k, f in files.items()},
        "registration_px_m": {k: c[1] for k, c in camera.items()},
        "open_chart_stops": stops,
        "open_chart_connector": connector,
        "observed_routes": observed_routes,
        "observed_occupancies": observed,
        "compatible_ordered_runs": inferred_runs,
        "terminal_candidates": terminals,
        "candidate_terminals_without_service_survey": candidate_terminals,
        "observed_local_scales": pitches,
        "radius_marks_px": [pivot, tip],
        "radius_band_mm": [floor(sqrt(arm[0])), ceil(sqrt(arm[1]))],
        "target_box_mm": padded(stops[terminals[0]]["box"], 1),
        "pads_px": pad_pixels,
        "pads_boxes_mm": pads,
        **answer,
    }


def padded(box: Box, allowance: int) -> Box:
    (a, b), (c, d) = box
    return (a - allowance, b + allowance), (c - allowance, d + allowance)


def check_mark_binding(reading: Record, rows: dict[int, Record]) -> None:
    for role, marks_px_m in reading["registration_px_m"].items():
        projected = rows[role]["findings"]["marks_px"]
        for i, measured in enumerate(marks_px_m):
            witnessed = projected[f"locator_{i}"]
            if np.linalg.norm(np.asarray(measured[:2]) - witnessed) > 2:
                raise ValueError(
                    f"RGB survey peg does not agree with mesh at role {role}."
                )
    for i, stop in enumerate(reading["open_chart_stops"]):
        x, y = STOPS[i]
        (a, b), (c, d) = padded(stop["box"], 1)
        if not (a <= x <= b and c <= y <= d):
            raise ValueError("The eight read stops lost their registered positions.")


def audit_delta(base: Path, alternate: Path) -> Record:
    original = pixels(base).astype(np.int16)
    control = pixels(alternate).astype(np.int16)
    if original.shape != control.shape:
        raise ValueError("Switched camera size or color encoding.")
    delta = np.abs(original - control).max(axis=2)
    return {
        "exact_rgb": not np.any(delta),
        "max_channel_delta": int(delta.max()),
        "mean_max_channel_delta": round(float(delta.mean()), 8),
        "pixels_delta_above_8": int(np.sum(delta > 8)),
    }


def checked_path(root: Path, row: Record) -> Path:
    path = root / row["path"]
    if sha(path.read_bytes()) != row["sha256"]:
        raise ValueError(f"Private camera byte mismatch for {row['path']}.")
    return path


def source(root: Path, geometry: Record, world: Record) -> Record:
    capture_rows = {(row["variant"], row["view"]): row for row in world["captures"]}
    maps = {
        variant: {role: capture_rows[variant, role] for role in SOURCE}
        for variant in VARIANTS
    }
    inputs = original_images(root)
    for variant in VARIANTS:
        expected = [
            {k: row[k] for k in ("view", "path", "sha256")}
            for row in maps[variant].values()
        ]
        if inputs[variant] != expected:
            raise ValueError("Motion-image order or native survey image bytes changed.")
    for (variant, view), row in capture_rows.items():
        role, name = decode(view, variant)
        if view not in SOURCE:
            maps.setdefault(name, dict(maps["base"]))[role] = row

    files = {
        name: {role: checked_path(root, row) for role, row in rows.items()}
        for name, rows in maps.items()
    }
    readings = {
        name: receipt(selected, WORLDS[name], 0) for name, selected in files.items()
    }
    for name, reading in readings.items():
        check_mark_binding(reading, maps[name])
    for name, reading in readings.items():
        if reading["open_chart_connector"] != WORLDS[name].connector:
            raise ValueError(
                f"Visible connector contradicts the installed state {name}."
            )

    audit = {}
    for key, bundle in files.items():
        if not key.startswith("omit-"):
            continue
        omitted = int(key[-1])
        audit[key] = {}
        for role, alternate in bundle.items():
            difference = audit_delta(files["base"][role], alternate)
            if role == omitted:
                if difference["pixels_delta_above_8"] < 550:
                    raise ValueError(f"Intervened view {role} is barely changed.")
            elif (
                difference["max_channel_delta"] > 8
                or difference["mean_max_channel_delta"] > 0.007
            ):
                raise ValueError(
                    f"Too much retained-image change in {key}, view {role}: {difference}"
                )
            audit[key][str(role)] = difference

    sensitivity = receipt(files["base"], WORLDS["base"], 1)
    result = {
        "readings": readings,
        "retained_and_changed_rgb_audit": audit,
        "calibration_error_px": REFERENCE_PAD_PX,
        "feature_error_px": FEATURE_PAD_PX,
        "additional_crown_plan_bound_mm": 45,
        "extra_feature_pixel_base": sensitivity["verdicts"],
        "extra_feature_pixel_base_sweep": sensitivity["sweep"],
        "sweep_scope": "Lean checks the sweep in the exact fixture. The RGB sweep checks in these readings independently bound the uncertain post, fitted turning sense, stalk, pivot and pad positions.",
    }
    return loads(dumps(result))

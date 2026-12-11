"""Read native raster witnesses and propagate bounded, registered drop intervals."""

from itertools import product
from pathlib import Path

import numpy as np
from PIL import Image

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_035_bakery_transfer.layout import (
    DROP_RADIUS,
    FRAME_BOLTS,
    OPTIONS,
    SIZE,
    SOURCE,
    world_name,
)
from spatial_benchmark.dataset.cases.case_035_bakery_transfer.verification.audit import (
    check_difference,
    summarize_difference,
)
from spatial_benchmark.dataset.packets.originals import VARIANTS, original_images

MARK_PAD = 3
GATE_PAD = 4
EDGE_PAD = 6
CORNERS = np.array(list(product((-1, 1), repeat=2)), dtype=np.float64)
HUE = {"A": (125, 203), "B": (47, 125), "C": (16, 46), "D": (-9, 15)}


def rgb(path: Path, digest: str) -> np.ndarray:
    if sha(path.read_bytes()) != digest:
        raise ValueError(f"The original PNG bytes changed: {path}.")
    with Image.open(path) as image:
        if image.size != SIZE:
            raise ValueError(f"Only native RGB of size {SIZE} may supply measurements.")
        return np.array(image.convert("RGB"), dtype=np.uint8)


def window(
    image: np.ndarray, point: np.ndarray, radius: int
) -> tuple[np.ndarray, np.ndarray]:
    x, y = np.rint(point).astype(int)
    ox, oy = x - radius, y - radius
    patch = image[oy : y + radius + 1, ox : x + radius + 1]
    if patch.shape != (2 * radius + 1, 2 * radius + 1, 3):
        raise ValueError(f"Projected feature window is clipped: {point}.")
    return patch, np.array((ox, oy), dtype=np.float64)


def chroma(patch: np.ndarray) -> np.ndarray:
    return np.asarray(Image.fromarray(patch).convert("HSV"))


def color(hsv: np.ndarray, bounds: tuple[int, int], saturation: int = 35) -> np.ndarray:
    lo, hi = bounds
    hue = hsv[..., 0].astype(int)
    present = ((lo <= hue) & (hue <= hi)) | ((lo <= hue - 256) & (hue - 256 <= hi))
    return present & (hsv[..., 1] >= saturation)


def center_of(mask: np.ndarray, origin: np.ndarray, minimum: int) -> np.ndarray:
    indices = np.argwhere(mask)
    if len(indices) < minimum:
        raise ValueError(
            f"Only {len(indices)} pixels distinguish the required visual feature."
        )
    # Pixel coordinates in Blender receipts refer to pixel centers offset by half a pixel.
    return indices[:, ::-1].mean(axis=0) + origin + 0.5


def bolthead(image: np.ndarray, expected: np.ndarray) -> np.ndarray:
    patch, origin = window(image, expected, 11)
    axis = np.arange(-11, 12)
    central = axis[None, :] ** 2 + axis[:, None] ** 2 < 9**2
    observed = center_of(color(chroma(patch), (8, 47), 26) & central, origin, 16)
    if np.max(np.abs(expected - observed)) > MARK_PAD:
        raise ValueError(
            f"The observed bolt differs from the matching frame bolt at {expected}."
        )
    return observed


def dark_gate(image: np.ndarray, expected: np.ndarray, radius: float) -> np.ndarray:
    r = int(radius)
    patch, origin = window(image, expected, r + 13)
    channel = patch.astype(np.float64).mean(axis=-1)
    yy, xx = np.indices(channel.shape)
    length = np.hypot(
        xx + origin[0] + 0.5 - expected[0], yy + origin[1] + 0.5 - expected[1]
    )
    inside = float(np.median(channel[length < radius * 0.63]))
    outside = float(np.median(channel[(length > radius + 4) & (length < radius + 10)]))
    if outside - inside < 23:
        raise ValueError(
            f"The closed dark gate lacks a readable boundary at {expected}."
        )
    mask = (channel <= (inside + outside) / 2) & (length <= radius + 4)
    observed = center_of(mask, origin, r * r)
    if np.max(np.abs(expected - observed)) > GATE_PAD:
        raise ValueError(
            f"The measured shutter center disagrees with the nominal bore at {expected}."
        )
    return observed


def rail(image: np.ndarray, expected: list[list[float]]) -> float:
    samples = []
    for point in np.asarray(expected):
        patch, origin = window(image, point, 4)
        mark = center_of(color(chroma(patch), (49, 119), 23), origin, 32)
        samples.append(float(mark[0]))
    return float(np.mean(samples))


def scaled_charts(anchors: np.ndarray) -> tuple[np.ndarray, np.ndarray, float]:
    residual = float(np.max(np.abs(anchors[1] + anchors[3] - anchors[0] - anchors[2])))
    if residual > 2 * MARK_PAD:
        raise ValueError(f"Independent fourth-bolt check failed at {residual:.2f}px.")
    # Each determinant is multi-affine in the anchor coordinate errors and keeps
    # its sign. The inverse coordinates are separately fractional-linear.
    # Sampling the vertices of the uncertainty box therefore bounds both axes.
    matrices, origins, determinants = [], [], []
    for choice in product(CORNERS * MARK_PAD, repeat=3):
        p, q, r = anchors[[0, 1, 3]] + np.array(choice)
        basis = np.column_stack((q - p, r - p))
        matrices.append(np.linalg.inv(basis))
        origins.append(p)
        determinants.append(np.linalg.det(basis))
    if min(determinants) < 100_000 and max(determinants) > -100_000:
        raise ValueError("The three independent registration points could collapse.")
    return np.array(matrices), np.array(origins), residual


def point_ranges(
    points: np.ndarray, chart: tuple[np.ndarray, np.ndarray, float], pixel_pad: int
) -> tuple[np.ndarray, np.ndarray]:
    matrices, origins, _ = chart
    with_corner = points[None, :, None] + CORNERS[None, None, :] * pixel_pad
    mapped = np.einsum("ijk,ilck->ilcj", matrices, with_corner - origins[:, None, None])
    width = FRAME_BOLTS[1][0] - FRAME_BOLTS[0][0]
    span = FRAME_BOLTS[3][1] - FRAME_BOLTS[0][1]
    mapped = mapped * (width, span) + FRAME_BOLTS[0]
    return np.floor(mapped.min(axis=(0, 2))).astype(int), np.ceil(
        mapped.max(axis=(0, 2))
    ).astype(int)


def loading_rank(
    image: np.ndarray, reading: Record
) -> tuple[int, list[list[float]], list[float]]:
    rail_u = rail(image, reading["rail_px"])
    if rail_u >= SIZE[0] / 2:
        raise ValueError("The green intake edge must be on the observed left.")
    nominal = np.array(reading["intakes_px"])
    along = nominal[-1] - nominal[0]
    axis = along / np.linalg.norm(along)
    edges = np.arange(-49, 50)
    centers = []

    for p in nominal:
        # Roller metal brightens the lane interior. The strongest paired edge
        # rise/fall near its dividers bounds that lane's transverse midpoint.
        screen = np.rint(p + edges[:, None] * axis[None, :]).astype(int)
        line = image[screen[:, 1], screen[:, 0]].astype(np.float64).mean(axis=-1)
        smooth = np.convolve(line, np.ones(5) / 5, mode="same")
        delta = np.diff(smooth)
        left_index = 4 + int(np.argmax(np.abs(delta[4:21])))
        right_index = 77 + int(np.argmax(np.abs(delta[77:94])))
        if min(abs(delta[left_index]), abs(delta[right_index])) < 1:
            raise ValueError(
                f"The visible lane does not have both divider edges near {p}."
            )
        center_delta = (edges[left_index] + edges[right_index] + 1) / 2
        centers.append(p + center_delta * axis)

    patch, origin = window(image, np.asarray(reading["sled_center_px"]), 42)
    sled = center_of(color(chroma(patch), (25, 52), 35), origin, 350)
    centers_array = np.asarray(centers)
    lateral = centers_array @ axis
    distance = np.abs(lateral - sled @ axis)
    ordered = np.sort(distance)
    if ordered[0] > 14 or ordered[1] < 140 or np.any(np.diff(lateral) < 140):
        raise ValueError(
            "The yellow sled does not securely identify one of four intake ranks."
        )
    return (
        int(distance.argmin()),
        centers_array.round(3).tolist(),
        sled.round(3).tolist(),
    )


def edge_points(image: np.ndarray, corners: np.ndarray, letter: str) -> np.ndarray:
    # Measure a short central strip along each physical rim. The high rim top
    # and the shaded opening form a transition toward the mouth center. A six
    # pixel marking allowance covers the beveled transition and rasterization.
    center = corners.mean(axis=0)
    probe = np.arange(-4, 5)
    result = []
    for i, j in ((0, 3), (1, 2), (0, 1), (3, 2)):
        side = (corners[i] + corners[j]) / 2
        interior = center - side
        normal = interior / np.linalg.norm(interior)
        tangent = corners[j] - corners[i]
        s = side + np.arange(-0.26, 0.27, 0.04)[:, None] * tangent
        pp = np.rint(s[:, None] + probe[None, :, None] * normal).astype(int)
        strips = image[pp[..., 1], pp[..., 0]]
        mean_light = np.median(strips.astype(np.float64).mean(axis=-1), axis=0)
        slopes = np.diff(mean_light)
        j = int(np.argmin(slopes[1:-1])) + 1
        if slopes[j] > -0.8:
            raise ValueError(
                f"Color rim {letter} does not expose a shadow edge at {side}."
            )
        selected = (strips[:, j, :]).reshape(1, -1, 3)
        if sum(color(chroma(selected), HUE[letter], 25).flatten()) < 7:
            raise ValueError(
                f"Insufficient view of the indicated color rim {letter} at {side}."
            )
        distance = (probe[j] + probe[j + 1]) / 2
        result.append(side + normal * distance)
    return np.array(result)


def read_packet(paths: list[Path], rows: list[Record]) -> Record:
    entry, gate_image, mouth_image = [
        rgb(path, row["sha256"]) for path, row in zip(paths, rows, strict=True)
    ]
    entry_row, gate_row, mouth_row = [row["findings"] for row in rows]
    rank, entry_centers, sled = loading_rank(entry, entry_row)
    if not rail(gate_image, gate_row["green_rail_px"]) > SIZE[0] / 2:
        raise ValueError("The reversed gate image lacks its right-hand green rail.")
    if not rail(mouth_image, mouth_row["green_rail_px"]) < SIZE[0] / 2:
        raise ValueError("The receiver image lacks its left-hand green rail.")
    anchors = [
        np.array([bolthead(im, p) for p in np.asarray(row["bolt_centers_px"])])
        for im, row in ((gate_image, gate_row), (mouth_image, mouth_row))
    ]
    gates_chart, mouth_chart = map(scaled_charts, anchors)
    gates = np.array(
        [
            dark_gate(gate_image, point, gate_row["gate_radius_px"])
            for point in np.asarray(gate_row["gate_centers_px"])
        ]
    )
    glo, ghi = point_ranges(gates, gates_chart, GATE_PAD)
    if np.any(ghi[:-1, 0] >= glo[1:, 0]):
        raise ValueError(
            "The four release apertures are not in a definite transverse order."
        )
    (x0, y0), (x1, y1) = glo[rank], ghi[rank]

    bounds = {}
    clearance, separated = {}, {}
    observed_edges = {}
    for letter, reading in mouth_row["tub_mouths"].items():
        edges = edge_points(mouth_image, np.array(reading["rim_pixels"]), letter)
        e0, e1 = point_ranges(edges, mouth_chart, EDGE_PAD)
        observed_edges[letter] = edges.round(3).tolist()
        b = [[int(e0[i, a]), int(e1[i, a])] for i, a in enumerate((0, 0, 1, 1))]
        bounds[letter] = b
        left, right, near, far = b
        clearance[letter] = int(
            min(x0 - left[1], right[0] - x1, y0 - near[1], far[0] - y1)
        )
        separated[letter] = int(
            max(left[0] - x1, x0 - right[1], near[0] - y1, y0 - far[1])
        )
    winners = {letter for letter, margin in clearance.items() if margin > DROP_RADIUS}
    if len(winners) != 1:
        raise ValueError(
            f"The bounded raw readings do not give a unique tub: {clearance}."
        )
    answer = winners.pop()
    if min(gap for letter, gap in separated.items() if letter != answer) <= DROP_RADIUS:
        raise ValueError(f"A competing tub cannot be excluded: {separated}.")
    return {
        "original_sha256": [row["sha256"] for row in rows],
        "intake_centers_px_green_to_plain": entry_centers,
        "yellow_sled_center_px": sled,
        "rank_zero_based_from_green": rank,
        "bolt_centers_px_common_chart_order": [a.round(3).tolist() for a in anchors],
        "held_out_fourth_bolt_error_px": [
            round(ch[2], 3) for ch in (gates_chart, mouth_chart)
        ],
        "gate_centers_px_green_to_plain": gates.round(3).tolist(),
        "gate_coordinate_boxes_mm": np.stack((glo, ghi), -1).tolist(),
        "selected_gate_xy_bands_mm": [[int(x0), int(x1)], [int(y0), int(y1)]],
        "raw_rim_points_px_left_right_near_far": observed_edges,
        "mouth_edge_bands_mm_left_right_near_far": bounds,
        "worst_inside_margin_mm": clearance,
        "excluded_separating_gap_mm": separated,
        "full_piece_inside_margin_mm": clearance[answer] - DROP_RADIUS,
        "answer": answer,
    }


def source(root: Path, _geometry: Record, world: Record) -> Record:
    rows = {(row["variant"], row["view"]): row for row in world["captures_inspected"]}
    originals = original_images(root)
    result = {}
    for variant in VARIANTS:
        if tuple(row["view"] for row in originals[variant]) != SOURCE:
            raise ValueError(
                "Selection must preserve the minimum three pictures and their fixed order."
            )
        selected = [rows[variant, i] for i in SOURCE]
        if any(
            (actual["path"], actual["sha256"])
            != (evaluated["path"], evaluated["sha256"])
            for actual, evaluated in zip(originals[variant], selected, strict=True)
        ):
            raise ValueError(
                "Source images differ from their geometric inspection receipts."
            )
        result[variant] = read_packet(
            [root / row["path"] for row in selected], selected
        )

    audit = {
        "base_originals_sha256": result["base"]["original_sha256"],
        "omissions": {},
    }
    for role in SOURCE:
        alternate = [rows["base", role * 10 + i] for i in SOURCE]
        paths = [root / row["path"] for row in alternate]
        reading = read_packet(paths, alternate)
        if reading["answer"] == result["base"]["answer"]:
            raise ValueError(
                "The designated omitted role needs a matched answer-changing world."
            )
        differences = {}
        for pose, row, alt in zip(
            SOURCE, [rows["base", i] for i in SOURCE], alternate, strict=True
        ):
            metrics = summarize_difference(
                rgb(root / row["path"], row["sha256"]),
                rgb(root / alt["path"], alt["sha256"]),
            )
            check_difference(metrics, pose == role)
            differences[str(pose)] = metrics
        audit["omissions"][str(role)] = {
            "omitted": role,
            "retained_roles": [i for i in SOURCE if i != role],
            "control_hashes": [row["sha256"] for row in alternate],
            "changed_outcome": reading["answer"],
            "decoded_rgb_comparison": differences,
        }
        result[world_name("base", role * 10 + 1)] = reading

    return {
        "method": "Native raster feature readings in two anchored orthographic charts.",
        "bolt_error_px": MARK_PAD,
        "gate_center_error_px": GATE_PAD,
        "mouth_edge_error_px": EDGE_PAD,
        "public_premises": [
            "Each common-deck channel is continuous without merges or crossings.",
            "The fixed rails, four bolt centers and tubs did not move.",
            "With the shutter open, the piece drops vertically from the center of the gate.",
        ],
        "readings": result,
        "minimality": audit,
        "validated_option_names": list(OPTIONS),
    }

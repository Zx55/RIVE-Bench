"""Bind the visible orthographic slope and the waterfront perspective to proof bands."""

from itertools import product
from math import ceil, floor
from pathlib import Path

import numpy as np
from PIL import Image

from spatial_benchmark.dataset.artifacts import read_json, sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.packets.originals import image_path, original_images

from ..layout import CORE

KEYS = "ABCD"
GAP_PIXELS = (
    ((997, 249), (1024, 183), (950, 247), (973, 181)),
    ((673, 236), (672, 169), (616, 233), (610, 167)),
    ((598, 388), (591, 338), (556, 387), (545, 336)),
    ((1025, 407), (1052, 358), (959, 404), (981, 355)),
)
RING_PIXELS = ((992, 134), (645, 120), (615, 286), (996, 302))
BOAT_PIXELS = {
    "A": ((1024, 939), (823, 929)),
    "B": ((492, 864), (262, 852)),
    "C": ((227, 1014), (40, 1004)),
    "D": ((657, 978), (458, 968)),
}
# Dimensions here define the scene chart used to fit the perspective from the
# visible frame corners. The result is conditional on the annotated chart.
GAP_CHART = (
    (-3350, -2520, 5400, 3040, 5000),
    (2450, 3470, 5400, 3040, 5000),
    (3800, 4600, 7400, 820, 2780),
    (-4300, -3050, 7400, 820, 2780),
)
END_ROWS = (4000, 4000, 6000, 6000)
ARRIVALS = (
    [[160, 225], [-289, -213]],
    [[160, 225], [213, 289]],
    [[-10, 26], [213, 289]],
    [[-10, 26], [-289, -213]],
)
NAMES = (
    "minX",
    "maxX",
    "minZ",
    "maxZ",
    "left",
    "right",
    "floor",
    "top",
    "farZ",
    "farTop",
)
Band = list[int]


def image(path: Path) -> np.ndarray:
    with Image.open(path) as picture:
        return np.array(picture.convert("RGB"), dtype=np.int16)


def cedar(rgb: np.ndarray) -> np.ndarray:
    return (rgb[..., 0] - rgb[..., 1] > 10) & (rgb[..., 1] - rgb[..., 2] > 8)


def profile_row(rgb: np.ndarray, column: int) -> float:
    row = []
    top, bottom = (350, 550) if rgb.shape[0] == 620 else (385, 565)
    for x in range(column - 4, column + 5):
        where = np.flatnonzero(cedar(rgb[top:bottom, x]))
        if len(where) < 8:
            raise ValueError("The side ramp edge is not readable against the curb.")
        row.append(where.min() + top)
    return float(np.median(row))


def grade(rgb: np.ndarray) -> Band:
    near, far = profile_row(rgb, 290), profile_row(rgb, 780)
    return [floor((near - far - 7) / 490 * 1000), ceil((near - far + 7) / 490 * 1000)]


def plan_center(rgb: np.ndarray, y: int) -> float:
    center = rgb.shape[1] // 2
    left, right = (center - 185, center + 185) if rgb.shape[1] > 1000 else (130, 790)
    local = np.flatnonzero(cedar(rgb[y, left:right]))
    minimum = 45 if rgb.shape[1] > 1000 else 105
    if len(local) < minimum:
        raise ValueError("The top view does not expose both continuous ramp edges.")
    return left + (local[0] + local[-1]) / 2


def heading(rgb: np.ndarray) -> Band:
    far_y, near_y = (670, 917) if rgb.shape[1] > 1000 else (245, 780)
    far, near = plan_center(rgb, far_y), plan_center(rgb, near_y)
    delta = far - near
    span = near_y - far_y
    return [floor((delta - 9) / span * 1000), ceil((delta + 9) / span * 1000)]


def fit_camera() -> np.ndarray:
    rows = []
    for shape, pixels in zip(GAP_CHART, GAP_PIXELS, strict=True):
        left, right, y, bottom, top = shape
        for coords, (u, v) in zip(
            product((left, right), (bottom, top)), pixels, strict=True
        ):
            x, z = coords
            world = np.array([x / 1000, y / 1000, z / 1000, 1])
            rows.extend(
                [
                    np.hstack([world, np.zeros(4), -u * world]),
                    np.hstack([np.zeros(4), world, -v * world]),
                ]
            )
    matrix = np.array(rows)
    camera = np.linalg.svd(matrix)[2][-1].reshape(3, 4)
    errors = []
    for shape, pixels in zip(GAP_CHART, GAP_PIXELS, strict=True):
        left, right, y, bottom, top = shape
        for (x, z), expected in zip(
            product((left, right), (bottom, top)), pixels, strict=True
        ):
            p = camera @ (x / 1000, y / 1000, z / 1000, 1)
            errors.append(float(np.linalg.norm(p[:2] / p[2] - expected)))
    if max(errors) > 2.4:
        raise ValueError(
            f"The image chart has {max(errors):.3f} px reprojection error."
        )
    return camera


def fixed_plane(
    camera: np.ndarray, pixel: tuple[float, float], index: int, coordinate: float
) -> list[float]:
    u, v = pixel
    inputs = [i for i in range(3) if i != index]
    coeff = camera[:2] - np.array([[u], [v]]) * camera[2]
    known = coeff[:, 3] + coeff[:, index] * coordinate
    fit = np.linalg.solve(coeff[:, inputs], -known)
    output = np.zeros(3)
    output[index] = coordinate
    output[inputs] = fit
    return list(output * 1000)


def point_bands(
    camera: np.ndarray,
    center: tuple[int, int],
    fixed_axis: int,
    chart_band_mm: Band,
    pixel_tolerance: float = 3.0,
) -> list[Band]:
    u, v = center
    points = [
        fixed_plane(camera, (x, y), fixed_axis, unit / 1000)
        for x, y, unit in product(
            (u - pixel_tolerance, u + pixel_tolerance),
            (v - pixel_tolerance, v + pixel_tolerance),
            chart_band_mm,
        )
    ]
    return [
        [floor(min(values)) - 12, ceil(max(values)) + 12]
        for values in zip(*points, strict=True)
    ]


def around(value: int, limit: int) -> Band:
    return [value - limit, value + limit]


def hit_at(
    origin: list[Band], endpoint: list[Band], screen_rows: Band, axis: int
) -> Band:
    cuts = []
    for sv, sy, ev, ey, y in product(
        origin[axis], origin[1], endpoint[axis], endpoint[1], screen_rows
    ):
        if not sy < y < ey:
            raise ValueError("The photographed screen is outside the sight segment.")
        cuts.append(sv + (ev - sv) * (y - sy) / (ey - sy))
    return [floor(min(cuts)), ceil(max(cuts))]


def extent_at(
    eye: list[Band], boat: list[list[Band]], rows: tuple[Band, Band], axis: int
) -> tuple[Band, Band]:
    cuts = [hit_at(eye, p, y, axis) for p, y in product(boat, rows)]
    return [min(c[0] for c in cuts), min(c[1] for c in cuts)], [
        max(c[0] for c in cuts),
        max(c[1] for c in cuts),
    ]


def read_bands(active: int) -> dict[str, dict[str, Band]]:
    camera = fit_camera()
    eye = point_bands(camera, RING_PIXELS[active], 1, around(END_ROWS[active], 25), 2)
    left, right, y, floor_z, top_z = GAP_CHART[active]
    near_and_far = around(y - 82, 25), around(y + 82, 25)
    subsequent = around(7318, 30), around(7482, 30)
    result = {}
    for label, markers in BOAT_PIXELS.items():
        ends = [point_bands(camera, p, 2, [190, 270], 4) for p in markers]
        min_x, max_x = extent_at(eye, ends, near_and_far, 0)
        min_z, max_z = extent_at(eye, ends, near_and_far, 2)
        far_z, _ = extent_at(eye, ends, subsequent, 2)
        result[label] = dict(
            zip(
                NAMES,
                [
                    min_x,
                    max_x,
                    min_z,
                    max_z,
                    around(left, 33),
                    around(right, 33),
                    around(floor_z, 41),
                    around(top_z, 41),
                    far_z,
                    around(2780, 48),
                ],
                strict=True,
            )
        )
    return result


def band_cut(record: dict[str, Band]) -> str:
    def lo(name: str) -> int:
        return record[name][0]

    def hi(name: str) -> int:
        return record[name][1]

    if hi("minX") < lo("left"):
        return "blockedLeft"
    if hi("right") < lo("maxX"):
        return "blockedRight"
    if (
        hi("left") < lo("minX")
        and hi("maxX") < lo("right")
        and hi("floor") < lo("minZ")
        and hi("maxZ") < lo("top")
        and hi("farTop") < lo("farZ")
    ):
        return "clearFromBands"
    raise ValueError(f"The visible screen comparison is unresolved: {record}")


def image_support(raster: np.ndarray, reported: Record, shade: Record) -> None:
    for expected, point in zip(RING_PIXELS, reported["stations"], strict=True):
        x, y = expected
        actual = point["eye"]
        if abs(x - actual[0]) > 7 or abs(y - actual[1]) > 7:
            raise ValueError("A sight ring pixel does not identify the native station.")
        patch = raster[y - 14 : y + 14, x - 14 : x + 14].astype(float)
        amber = (patch[..., 0] > patch[..., 1] * 1.08) & (
            patch[..., 1] > patch[..., 2] * 1.34
        )
        if np.count_nonzero(amber) < 10:
            raise ValueError("The brass sight ring is not legible in its marked patch.")

    for letter, ends in BOAT_PIXELS.items():
        for (x, y), actual in zip(ends, reported["boats"][letter], strict=True):
            if abs(x - actual[0]) > 7 or abs(y - actual[1]) > 7:
                raise ValueError(
                    "A photographed hull tip is not at the bound image marker."
                )
        x = round(sum(p[0] for p in ends) / 2)
        y = round(sum(p[1] for p in ends) / 2)
        patch = raster[y - 12 : y + 12, x - 29 : x + 29]
        if int(np.ptp(patch.astype(int), axis=0).max()) < 13:
            raise ValueError("A canoe option is unreadable in the selected overview.")
    if not shade["in_frame"]:
        raise ValueError(
            "The continuation of the pale roof seam must appear above the stations."
        )


def analytic_witness(station: Record, ends: list[list[int]]) -> dict[str, int]:
    def cuts(row: int, axis: int) -> list[float]:
        sx, sy, sz = station["eye_mm"]
        value = (sx, sy, sz)[axis]
        return [
            value + (end[axis] - value) * (row - sy) / (end[1] - sy) for end in ends
        ]

    y = station["screen_y_mm"]
    rays = cuts(y - 82, 0) + cuts(y + 82, 0)
    heights = cuts(y - 82, 2) + cuts(y + 82, 2)
    near, far = station["gap_mm"]
    return dict(
        zip(
            NAMES,
            map(
                round,
                (
                    min(rays),
                    max(rays),
                    min(heights),
                    max(heights),
                    near,
                    far,
                    station["deck_z_mm"],
                    station["top_z_mm"],
                    min(cuts(7318, 2) + cuts(7482, 2)),
                    2780,
                ),
            ),
            strict=True,
        )
    )


def vent_support(raster: np.ndarray, record: Record) -> None:
    if not record["in_frame"]:
        raise ValueError("The fixed roof vent is outside the selected original.")
    x, y = map(round, record["pixel"])
    reds, greens, blues = raster[max(0, y - 42) : y + 43, x - 42 : x + 43].transpose(
        2, 0, 1
    )
    rusty = (reds > greens + 23) & (greens > blues + 10) & (reds > 65)
    if np.count_nonzero(rusty) < 180:
        raise ValueError(
            "The rust-colored vent body is not visible in its registered patch."
        )


def evidence(root: Path, layout: Record, world: Record) -> Record:
    annotations = read_json(root / "observations.json")
    if annotations["manifest_sha256"] != sha((root / "inputs.json").read_bytes()):
        raise ValueError("Source hand marks must refer to the selected RGB bytes.")
    reports = {(row["variant"], row["view"]): row for row in world["captures"]}
    results = {}
    for name, list_images in original_images(root).items():
        if [entry["view"] for entry in list_images] != list(CORE):
            raise ValueError("Require the grade, bearing, and overview in order.")
        photographs = {
            item["view"]: image(image_path(root, item["path"])) for item in list_images
        }
        up, turn = grade(photographs[1]), heading(photographs[2])
        (active,) = [
            ix
            for ix, (grade_box, turn_box) in enumerate(ARRIVALS)
            if grade_box[0] <= up[1]
            and up[0] <= grade_box[1]
            and turn_box[0] <= turn[1]
            and turn[0] <= turn_box[1]
        ]
        receipt = reports[name, 3]
        image_support(photographs[3], receipt, receipt["roof_cladding"])
        ramp = reports[name, 2]["ramp"]
        if photographs[2].shape[1] > 1000:
            vent_support(photographs[2], ramp["roof_vent"])
            vent_support(photographs[3], receipt["roof_vent"])
        elif not ramp["roof_cladding"]["in_frame"]:
            raise ValueError("The same shelter seam must register the bearing view.")
        chart = read_bands(active)
        verdicts = {letter: band_cut(cuts) for letter, cuts in chart.items()}
        case = layout["states"][name]
        native = {
            k: analytic_witness(layout["stations"][active], pair)
            for k, pair in case["boats"].items()
        }
        if active != case["target_ix"] or any(
            not cuts[key][0] <= native[letter][key] <= cuts[key][1]
            for letter, cuts in chart.items()
            for key in cuts
        ):
            raise ValueError(f"Native sightline falls beyond bounds for {name}.")
        answer = "".join(k for k, v in verdicts.items() if v == "clearFromBands")
        if answer != case["answer"]:
            raise ValueError("The perspective source and the checked world disagree.")
        results[name] = {
            "active": active,
            "grade": up,
            "heading": turn,
            "arrivals": list(ARRIVALS),
            "cuts": chart,
            "verdicts": verdicts,
            "witness": native,
            "answer": answer,
        }
    return {"variants": results, "annotations": annotations}


def annotations(manifest: Path) -> Record:
    return {
        "manifest_sha256": sha(manifest.read_bytes()),
        "slope": "Side-on ramp's upper covering in native columns 290 and 780, compared with the level stone retaining curb.",
        "bearing": "Midpoint of the wooden ramp cross-section at two rows in the open entry.",
        "registered_roof": "Rust-colored roof vent with a pale circular flange and dark cap, visibly on opposite sides of the frame in the shore and waterfront photographs.",
        "waterfront_frame_corners_px": GAP_PIXELS,
        "chart_dimensions_mm": GAP_CHART,
        "ring_centers_px": RING_PIXELS,
        "canoe_tips_px": BOAT_PIXELS,
    }

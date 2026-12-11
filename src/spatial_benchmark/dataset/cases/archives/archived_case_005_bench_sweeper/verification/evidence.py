"""Read observable landmarks and bind matched native photo comparisons."""

from math import hypot
from pathlib import Path

import numpy as np
from numpy.typing import NDArray
from PIL import Image

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.packets.originals import original_images

from .measure import estimate

Array = NDArray[np.int16]
FRAME = (1536, 1018)
PAD = 5
KEYS = {
    "base": (("base", 1), ("base", 2)),
    "twin": (("twin", 1), ("twin", 2)),
    "head": (("base", 21), ("base", 22)),
}
# The fixed cap heads, shoe screw pair and inward rim corners were picked on the
# native original bytes. Exact world positions and camera matrices are not inputs here.
RAIL = [(306, 272), (1257, 272)]
SHOE_WORK_X = {"base": 693, "twin": 894, "head": 693}
SHOE_SERVICE_X = 523
MOUTHS = {
    "A": [400, 571, 383, 801],
    "B": [598, 772, 383, 801],
    "C": [795, 965, 383, 801],
    "D": [992, 1162, 383, 801],
}
BLADE_CROPS = {"base": (640, 770), "twin": (640, 770), "head": (470, 575)}


def pixels(path: Path) -> Array:
    with Image.open(path) as image:
        if image.size != FRAME:
            raise ValueError(
                "The native original size differs from the annotated packet."
            )
        return np.asarray(image.convert("RGB"), dtype=np.int16)


def screws(image: Array, points: list[tuple[int, int]]) -> None:
    for x, y in points:
        view = image[y - 4 : y + 5, x - 4 : x + 5].mean(axis=2)
        if float(np.ptp(view)) < 18:
            raise ValueError(f"The picked screw at {(x, y)} lacks a readable slot.")


def lower_lip(image: Array, state: str) -> list[tuple[int, int]]:
    x0, x1 = BLADE_CROPS[state]
    y0 = 469
    crop = image[y0:499, x0:x1]
    r, g, b = np.moveaxis(crop, 2, 0)
    brown = (r - g > 20) & (g - b > 17)
    rows, columns = np.where(brown)
    if len(columns) < 400:
        raise ValueError("The native service image does not expose the brown lip.")
    a, b = int(columns.min()) + x0, int(columns.max()) + x0 + 1
    y = int(rows.max()) + y0 + 1
    middle_run = brown[-1] if y == 499 else brown[y - y0 - 3]
    if not 60 < b - a < 85 or int(np.count_nonzero(middle_run)) < 55:
        raise ValueError("Only a fragment of the scraping edge is visible.")
    return [(a, y), (b, y)]


def picks(first: Array, second: Array, state: str) -> tuple[Record, Record]:
    work = [(SHOE_WORK_X[state], y) for y in (260, 284)]
    service = [(SHOE_SERVICE_X, y) for y in (260, 284)]
    screws(first, RAIL + work)
    screws(second, RAIL + service)
    bounds = {key: list(bound) for key, bound in MOUTHS.items()}
    return (
        {
            "fixed_rail_screws": list(map(list, RAIL)),
            "shoe_screws": list(map(list, work)),
            "mouths": bounds,
        },
        {
            "fixed_rail_screws": list(map(list, RAIL)),
            "shoe_screws": list(map(list, service)),
            "blade_ends": list(map(list, lower_lip(second, state))),
        },
    )


def film_xy(value: list[float]) -> tuple[float, float]:
    return value[0] * FRAME[0], (1 - value[1]) * FRAME[1]


def agreement(working: Record, service: Record, traces: list[Record]) -> float:
    discrepancies = []
    for image, trace in zip((working, service), traces, strict=True):
        for key, marker in (
            ("rail_screws", "fixed_rail_screws"),
            ("shoe_screws", "shoe_screws"),
            ("blade_ends", "blade_ends"),
        ):
            if marker in image:
                discrepancies.extend(
                    hypot(
                        *[a - b for a, b in zip(film_xy(actual), measured, strict=True)]
                    )
                    for actual, measured in zip(trace[key], image[marker], strict=True)
                )
    for name, (left, right, back, front) in working["mouths"].items():
        f0, f1 = traces[0]["bin_mouths"][name]
        for actual, measured in zip(
            (film_xy(f0), film_xy(f1)), ((left, back), (right, front)), strict=True
        ):
            discrepancies.append(
                hypot(actual[0] - measured[0], actual[1] - measured[1])
            )
    residual = max(discrepancies)
    if residual > 2.0:
        raise ValueError(
            f"Native picked markers and physical witnesses differ by {residual:.2f} px."
        )
    return residual


def difference(a: Array, b: Array) -> Record:
    d = np.abs(a - b).max(axis=2)
    return {
        "rgb_equal": bool(np.array_equal(a, b)),
        "changed_pixels": int(np.count_nonzero(d)),
        "max_channel_delta": int(d.max()),
        "pixels_over_eight": int(np.count_nonzero(d > 8)),
    }


def source(root: Path, _layout: Record, world: Record) -> Record:
    if {
        name: [row["view"] for row in rs] for name, rs in original_images(root).items()
    } != {"base": [1, 2], "twin": [1, 2]}:
        raise ValueError("The approved working/service original order has changed.")
    captured = {(entry["variant"], entry["view"]): entry for entry in world["captures"]}
    results = {}
    raster = {}
    for state, keys in KEYS.items():
        records = [captured[key] for key in keys]
        paths = [root / row["path"] for row in records]
        for path, rec in zip(paths, records, strict=True):
            if sha(path.read_bytes()) != rec["sha256"]:
                raise ValueError(
                    "A native original or private comparison changed after capture."
                )
        raster[state] = [pixels(path) for path in paths]
        work, service = picks(*raster[state], state)
        readings = {str(pad): estimate(work, service, pad) for pad in (3, PAD, 6)}
        if any(recv["answer"] != world["answers"][state] for recv in readings.values()):
            raise ValueError(f"The original image intervals disagree with {state}.")
        traces = [row["findings"] for row in records]
        projected_edge = traces[1]["blade_ends"]
        dx = traces[0]["shoe_screws"][0][0] - traces[1]["shoe_screws"][0][0]
        endpoints = [film_xy([point[0] + dx, point[1]]) for point in projected_edge]
        results[state] = {
            "answer": world["answers"][state],
            "reading": readings[str(PAD)],
            "stress": {
                pad: result["options"][result["answer"]]["fit_margin_px"]
                for pad, result in readings.items()
            },
            "rgb_picks": {"working": work, "service": service},
            "native_pose_residual_px": round(agreement(work, service, traces), 6),
            "physical_edge_projection_px": [
                [round(d * 1000) for d in pt] for pt in endpoints
            ],
            "physical_mouths_px": {
                key: [
                    round(z * 1000)
                    for z in (
                        film_xy(pair[0])[0],
                        film_xy(pair[1])[0],
                        film_xy(pair[0])[1],
                        film_xy(pair[1])[1],
                    )
                ]
                for key, pair in traces[0]["bin_mouths"].items()
            },
            "images": [r["sha256"] for r in records],
        }
    controls = {}
    for state, withheld in (("twin", 1), ("head", 2)):
        keep = difference(raster["base"][2 - withheld], raster[state][2 - withheld])
        changed = difference(raster["base"][withheld - 1], raster[state][withheld - 1])
        if not keep["rgb_equal"] or changed["pixels_over_eight"] < 500:
            raise ValueError("A matched native omission failed the RGB control.")
        controls[state] = {"withhold": withheld, "retained": keep, "changed": changed}
    return {
        "status": "conditional",
        "observational_premises": [
            "The two axial captures share a planar similarity derived from distinct fixed guide cap screws.",
            "The straight brown scraper is rigidly attached to the same bronze shoe in both captures.",
            "Each installed bin has straight horizontal rim segments continuing beneath the cover.",
            "The blade edge projects to a line segment over the receiving bin, with its full depth bounded by the exposed mouth ends.",
        ],
        "bounds_by_state": results,
        "omission_controls": controls,
    }

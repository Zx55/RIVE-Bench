"""Bind entrance level, landing registration and all centerline lengths to the RGBs."""

import math
from pathlib import Path

import numpy as np
from PIL import Image

from spatial_benchmark.dataset.artifacts import read_json, sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.packets.originals import image_path, original_images

from ..layout import CORE, FOUNTAIN, RIM_RADIUS_MM, camera_setup


def rgb(path: Path) -> np.ndarray:
    with Image.open(path) as image:
        return np.array(image.convert("RGB"), dtype=np.float64)


def patch(
    image: np.ndarray, center: list[float] | tuple[float, float], radius: int = 2
) -> np.ndarray:
    x, y = map(round, center)
    return image[y - radius : y + radius + 1, x - radius : x + radius + 1].mean(
        axis=(0, 1)
    )


def stripe_read(frame: np.ndarray, note: Record) -> bool:
    found = []
    for item in note["entrance_candidates"]:
        r, g, b = patch(frame, item["pixel"])
        found.append(bool(item["in_frame"] and r > g + 60 and r > b + 67))
    if sum(found) != 1:
        raise ValueError(
            "Only one of the two doorway positions should display the stripes."
        )
    return found[0]


def check_patterns(frame: np.ndarray, photo: Record) -> None:
    for side, landing in enumerate(photo["landings"]):
        if not landing["center"]["in_frame"]:
            raise ValueError(
                "Both registered landing centers must remain in the original."
            )
        for sample in landing["cap_rays"]:
            r, g, b = patch(frame, sample["pixel"])
            visual = g > r + 14 and b > r + 19 if side == 1 else r > b + 8 and g > b + 8
            if not sample["in_frame"] or not visual:
                raise ValueError(
                    "The pale and staggered blue pavers do not register the patio."
                )


def read_exit(frame: np.ndarray, photo: Record) -> int:
    check_patterns(frame, photo)
    possible = [
        (patch(frame, probe["pixel"]).mean(), probe["in_frame"])
        for probe in photo["mid_stair_candidates"]
    ]
    if (
        not all(visible for _, visible in possible)
        or abs(possible[0][0] - possible[1][0]) < 25
    ):
        raise ValueError("The staircase and the low exit cannot be separated.")
    bright_treads = 0
    for x, y in photo["stair_noses"][1:-1]:
        shade = patch(frame, (x, y - 3), 1).mean()
        light = patch(frame, (x, y + 4), 1).mean()
        bright_treads += int(light - shade > 15)
    if bright_treads < 4:
        raise ValueError("The upper route lacks enough separately visible stair edges.")
    return int(possible[0][0] > possible[1][0])


def bench_color(pixel: np.ndarray, letter: str) -> bool:
    r, g, b = pixel
    return bool(
        {
            "A": g > r + 40 and b > r + 39,
            "B": r > g + 48 and r > b + 50,
            "C": b > r + 59 and b > g + 42,
            "D": r > g + 24 and g > b + 46,
        }[letter]
    )


def read_plan(frame: np.ndarray, photo: Record, nominal: Record) -> dict[str, Record]:
    check_patterns(frame, photo)
    cell = [sample["pixel"] for sample in photo["paving_cell"]]
    span_x = cell[1][0] - cell[0][0]
    span_y = cell[0][1] - cell[3][1]
    scale = (span_x + span_y) / 2
    if (
        abs(span_x - span_y) > 0.005
        or abs(scale - camera_setup(3)[4] / camera_setup(3)[2]) > 0.005
    ):
        raise ValueError(
            "The native yard photo does not retain the square one-meter scale."
        )
    fx, fy = photo["fountain"]["pixel"]
    paths = {}
    for letter, route in photo["routes"].items():
        bench = route["bench"]
        if not bench["in_frame"] or not bench_color(
            patch(frame, bench["pixel"]), letter
        ):
            raise ValueError(
                f"The {letter} bench color cannot be registered to its walk."
            )
        for sampled in route["center_samples"]:
            r, g, b = patch(frame, sampled["pixel"], 0)
            if not sampled["in_frame"] or not (r > g + 11 and g > b + 19):
                raise ValueError(f"A segment of the {letter} centerline is hidden.")
        radius = math.dist((fx, fy), route["cutback_point"]) * 1000 / scale
        if abs(radius - RIM_RADIUS_MM) > 0.04:
            raise ValueError("A branch has a different radial stopping distance.")
        vertices = [
            [
                round(1000 * (x - fx) / scale),
                round(1000 * (FOUNTAIN[1] + (fy - y) / scale)),
            ]
            for x, y in route["points"]
        ]
        data = nominal["paths"][letter]
        if vertices != data["vertices_mm"]:
            raise ValueError(
                "A marked route does not match its surveyed centerline geometry."
            )
        paths[letter] = {"landing": data["landing"], "vertices_mm": vertices}
    return paths


def annotations(path: Path) -> Record:
    return {
        "inputs_sha256": sha(path.read_bytes()),
        "doorway": "The striped mark is on the lower entrance while the raised doorway is reached from a terrace.",
        "exit": "The two doorway elevations are retained. The reverse view ties the staircase from the upper deck to the staggered blue-gray pavers, while the lower deck opens onto the pale long pavers.",
        "route": "The marked bronze landing centers, square paving joints and brick centerlines supply the route starts, turns and final radials to the circular fountain ring.",
        "measurement": "The shortest-path proof permits a 20 mm coordinate envelope at each marked vertex and accounts for the common rim cutback and the native polygonal boundary.",
    }


def source(root: Path, layout: Record, world: Record) -> Record:
    evidence = annotations(root / "inputs.json")
    if evidence != read_json(root / "observations.json"):
        raise ValueError(
            "Bind the border patterns and centerlines to the native originals."
        )
    rows = {(row["variant"], row["view"]): row for row in world["captures"]}
    result = {}
    for variant, files in original_images(root).items():
        if tuple(file["view"] for file in files) != CORE:
            raise ValueError(
                "Keep both arcade faces and the whole route plan in order."
            )
        frames = {item["view"]: rgb(image_path(root, item["path"])) for item in files}
        entry, exit_view, plan = (rows[variant, role] for role in CORE)
        truth = layout["states"][variant]
        striped = bool(stripe_read(frames[1], entry))
        lower = read_exit(frames[2], exit_view)
        if striped != truth["stripe_high"] or lower != truth["low_landing"]:
            raise ValueError(
                "The archived arcade registration contradicts the recorded entrance or exit."
            )
        result[variant] = {
            "stripe_high": striped,
            "low_landing": lower,
            "paths": read_plan(frames[3], plan, truth),
        }
    return {"annotations": evidence, "variants": result}

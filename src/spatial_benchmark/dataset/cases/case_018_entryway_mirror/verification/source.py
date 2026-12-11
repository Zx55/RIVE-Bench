"""Bind registered entryway images and derive exact source bounds."""

import math
from fractions import Fraction
from math import ceil, floor
from pathlib import Path
from typing import Any

from spatial_benchmark.dataset.artifacts import read_json, sha
from spatial_benchmark.dataset.cases.case_018_entryway_mirror.evidence.clearance import (
    visible_clearance,
)
from spatial_benchmark.dataset.cases.case_018_entryway_mirror.evidence.review import (
    rgb,
    source_witness,
)
from spatial_benchmark.dataset.cases.case_018_entryway_mirror.evidence.route import (
    measure as measure_route,
)
from spatial_benchmark.dataset.packets.originals import VARIANTS, original_images
from spatial_benchmark.verification.evidence.source import TILE_SCALE, enclosing_ticks


def labels(world: dict[str, Any]) -> dict[str, str]:
    return {name: "A" if world["mat_visibility"][name] else "B" for name in VARIANTS}


def check_geometry(geometry: dict[str, Any], world: dict[str, Any]) -> list[str]:
    if not math.isclose(geometry["mirror_x"], world["mirror_x"], abs_tol=1e-6):
        raise ValueError("The mirror plane differs from the renderer receipt.")
    return ["mirror plane; doorway visibility labels checked independently"]


def source(
    root: Path, geometry: dict[str, Any], world: dict[str, Any]
) -> dict[str, Any]:
    path = root / "observations.json"
    observations = read_json(path)
    images = original_images(root)
    original_paths = {image["path"] for records in images.values() for image in records}
    for name, digest in observations["rgb_sha256"].items():
        if name not in original_paths or sha(rgb(root / name).tobytes()) != digest:
            raise ValueError(f"Entryway annotation is not bound to an original: {name}")
    if "route" in observations:
        route = observations["route"]
        selected_ids = {
            name: [item["view"] for item in images[name]] for name in VARIANTS
        }
        if selected_ids != observations["selected_views"]:
            raise ValueError("The source review selected a different camera subset.")
        base_ids = set(selected_ids["base"])
        if set(observations["rgb_sha256"]) != original_paths:
            raise ValueError("Each selected image needs a bound RGB annotation.")
        calibrated = {
            view["image"].split("/", 1)[1] for view in route["views"].values()
        }
        for variant in VARIANTS:
            if not {f"{variant}/{name}" for name in calibrated} <= original_paths:
                raise ValueError(
                    f"The {variant} proof lacks the images for cross-view registration."
                )
        if any(
            not set(window["views"]) <= base_ids for window in route["clear_sections"]
        ):
            raise ValueError("A route window depends on an unselected image.")
        if not set(route["wall"]["views"]) <= set(selected_ids["twin"]):
            raise ValueError("The negative proof has no image of the opaque wall.")
        eye_height = geometry["observer"][2]
        if not math.isclose(
            route["eye_height_tiles"] * geometry["tile"], eye_height, abs_tol=1e-9
        ):
            raise ValueError(
                "The RGB eye-height scale disagrees with the public setup."
            )
        reading = measure_route(root, route)
        return bounds_micrometres(reading, route, geometry["tile"]) | {
            "annotation_sha256": sha(path.read_bytes()),
            "camera_geometry": world["camera_geometry"],
        }

    witness = source_witness(observations)
    left, right = sorted(point[0] for point in witness["doorway_ground_points_tiles"])
    jamb = witness["uncertainty_tiles"]["jamb_x"]
    # Round the opening inward. For occlusion round the leftmost jamb outward.
    opening = [
        math.ceil((left + jamb) * TILE_SCALE),
        math.floor((right - jamb) * TILE_SCALE),
    ]
    leftmost_jamb = math.floor((left - jamb) * TILE_SCALE)
    constraints = {
        "kind": "horizontal_crossing",
        "scope": "horizontal source readout at the annotated doorway plane",
        "assumptions": [
            "The RGB ground registration and manually estimated uncertainty enclose the crossing.",
            "The reflected umbrella belongs to the annotated end of the bench.",
        ],
        "missing": [
            "Vertical opening and sightline bounds",
            "Other possible blockers along the ray",
        ],
        "annotation_sha256": sha(path.read_bytes()),
        "tile_scale": TILE_SCALE,
        "opening": opening,
        "leftmost_jamb": leftmost_jamb,
        "crossings": {
            name: enclosing_ticks(*witness["full_input"][name]["wall_crossing_tiles"])
            for name in VARIANTS
        },
        "mirror_identification": {
            name: witness["full_input"][name]["mirror_identification"]
            for name in VARIANTS
        },
    }

    if "vertical" in observations:
        for mark in observations["vertical"]["sections"].values():
            if mark["image"] not in observations["rgb_sha256"]:
                raise ValueError("Vertical marks must reference hashed originals.")
        vertical = visible_clearance(root, observations)
        low, high = vertical["clear_vertical_band_tiles"]
        band = [math.ceil(low * TILE_SCALE), math.floor(high * TILE_SCALE)]
        if band[0] >= band[1]:
            raise ValueError("The source images do not support a clear vertical band.")
        constraints["vertical"] = vertical | {"clear_band": band}
        constraints["missing"] = [
            "No frozen source-only interval bounds the observer and target heights together.",
            "The original images do not certify all obstacle volumes along the prospective sightline.",
        ]
        if not vertical.get("lintel_observed"):
            constraints["missing"].insert(
                0,
                "The full lintel is outside the originals. The estimated band bounds a visible portion only.",
            )
    return constraints


def bounds_micrometres(
    reading: dict[str, Any], observation: dict[str, Any], tile_m: float
) -> dict[str, Any]:
    unit = Fraction(str(tile_m)) * 1_000_000
    if Fraction(str(observation["eye_height_tiles"])) * unit % 1:
        raise ValueError("Eye height must be exact in micrometres.")

    def span(marks: list[float], *, inside: bool = False) -> list[int]:
        low, high = (Fraction(str(end)) * unit for end in marks)
        if inside:
            return [ceil(low), floor(high)]
        return [floor(low), ceil(high)]

    doorway = reading["doorway"]

    def window(marks: dict[str, Any]) -> dict[str, Any]:
        axes = marks
        if marks["key"] == "door":
            visible = doorway["clear_z"]
            requested = marks["z"]
            z_band = [max(visible[0], requested[0]), min(visible[1], requested[1])]
            if z_band[0] >= z_band[1]:
                raise ValueError("No measured headroom remains in the door window.")
            axes = marks | {"x": doorway["aperture_x"], "z": z_band}
        return axes | {
            axis: span(axes[axis], inside=True) for axis in ("depth", "x", "z")
        }

    windows = [window(section) for section in reading["clear_sections"]]
    if any(w["depth"][1] != n["depth"][0] for w, n in zip(windows, windows[1:])):
        raise ValueError("The free windows have a depth gap.")
    if not any(
        section["key"] == "door"
        and section["depth"][0] <= min(doorway["faces_y"])
        and max(doorway["faces_y"]) <= section["depth"][1]
        for section in reading["clear_sections"]
    ):
        raise ValueError(
            "The clear doorway window does not cover both photographed faces."
        )

    return {
        "kind": "source_visibility",
        "units": "micrometres",
        "observer": [span(bound) for bound in reading["observer"]],
        "registration": reading["registration"],
        "doorway_measurement": doorway,
        "target": {k: [span(b) for b in axis] for k, axis in reading["target"].items()},
        "clear_sections": windows,
        "wall": window(reading["wall"]),
        "observation_views": observation["views"],
        "assumptions": observation["evidence_limits"],
    }

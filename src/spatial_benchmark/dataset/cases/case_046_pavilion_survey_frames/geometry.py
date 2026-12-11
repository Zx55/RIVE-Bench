"""Metric point geometry for the pavilion survey frame comparison."""

from collections.abc import Mapping
from copy import deepcopy
from itertools import product
import json
from math import cos, pi, sin, sqrt
from pathlib import Path

import numpy as np

ROOT = Path(__file__).parent
DATA = json.loads((ROOT / "layout.json").read_text())
ORDER: list[str] = DATA["color_order"]
P = tuple[float, float, float]
PointSet = dict[str, P]
HALF_RISE = sqrt(2) / 2
REF_STATIONS: dict[str, tuple[P, P]] = {
    "upper": ((-1, 0, HALF_RISE), (1, 0, HALF_RISE)),
    "lower": ((0, -1, -HALF_RISE), (0, 1, -HALF_RISE)),
}
UPPER_EDGE = ("green", "ivory")
LOWER_EDGE = ("coral", "blue")


def locating_edge(option: str) -> tuple[str, str]:
    return UPPER_EDGE if option in "AC" else LOWER_EDGE


def upper_socket(state: str) -> bool:
    return state != "other_open_socket"


def reference(state: str) -> PointSet:
    ref = DATA["reference"]
    points = {}
    for bar in ("upper", "lower"):
        colors = [ref[bar]["indexed_color"], ref[bar]["free_color"]]
        if (
            state == f"exchange_{bar}_balls"
            or state == "turn_lower_carrier"
            and bar == "lower"
        ):
            colors.reverse()
        points.update(zip(colors, REF_STATIONS[bar], strict=True))
    return points


def frame_spec(label: str, state: str) -> dict[str, object]:
    spec = deepcopy(DATA["frames"][label])
    if state == f"exchange_frame_{label}_targets":
        spec["base_ccw"][0], spec["base_ccw"][1] = (
            spec["base_ccw"][1],
            spec["base_ccw"][0],
        )
    return spec


def frame(label: str, state: str) -> PointSet:
    spec = frame_spec(label, state)
    radius = 2 / sqrt(3)
    offset = spec["yaw_deg"] * pi / 180
    points = {
        color: (radius * cos(a + offset), radius * sin(a + offset), 0.0)
        for color, a in zip(spec["base_ccw"], (0, 2 * pi / 3, 4 * pi / 3), strict=True)
    }
    points[spec["apex"]] = (0.0, 0.0, 2 * sqrt(2 / 3))
    return points


def signed_volume(points: Mapping[str, P]) -> float:
    vectors = np.array([points[name] for name in ORDER])
    return float(np.linalg.det(vectors[1:] - vectors[0]))


def determinant_bounds(points: Mapping[str, P], pad: float) -> list[float]:
    # A tetrahedron determinant is affine separately in each of the 12 original Cartesian coordinates.
    corners = np.array(list(product((-pad, pad), repeat=12))).reshape(-1, 4, 3)
    perturbations = np.array([points[name] for name in ORDER]) + corners
    result = np.linalg.det(perturbations[:, 1:, :] - perturbations[:, :1, :])
    return [float(result.min()), float(result.max())]


def matches(state: str) -> str:
    given = signed_volume(reference(state))
    return "".join(
        k
        for k in "ABCD"
        if signed_volume(frame(k, state)) * given > 0
        and (locating_edge(k) == UPPER_EDGE) == upper_socket(state)
    )


def audit() -> None:
    names = {"reference": reference("base")} | {k: frame(k, "base") for k in "ABCD"}
    records = {}
    for name, points in names.items():
        coordinates = np.array(list(points.values()))
        delta = coordinates[:, None] - coordinates[None, :]
        distances = np.linalg.norm(delta, axis=-1)[np.triu_indices(4, 1)]
        if not np.allclose(distances, 2, atol=1e-12):
            raise ValueError(
                "The fixture no longer realizes equal corresponding distances."
            )
        bounds = determinant_bounds(points, DATA["source_coordinate_pad"])
        if bounds[0] <= 0 <= bounds[1]:
            raise ValueError("One bounded source chart admits both hands.")
        records[name] = {
            "coordinates_by_color": points,
            "signed_volume_times_six": signed_volume(points),
            "bounded_determinant": bounds,
            "pair_distances_unit": distances.tolist(),
        }
    controls = {
        key: {
            "state": state,
            "answer": matches(state),
            "reference_signed_volume_times_six": signed_volume(reference(state)),
        }
        for key, state in DATA["omissions"].items()
    }
    assert all(row["answer"] != matches("base") for row in controls.values())
    out = {
        "unit_mm": DATA["unit_mm"],
        "answer": matches("base"),
        "objects": records,
        "omissions": controls,
    }
    (ROOT / "metrics.json").write_text(json.dumps(out, indent=2) + "\n")
    print(
        out["answer"],
        {
            name: [round(q, 3) for q in row["bounded_determinant"]]
            for name, row in records.items()
        },
    )


if __name__ == "__main__":
    audit()

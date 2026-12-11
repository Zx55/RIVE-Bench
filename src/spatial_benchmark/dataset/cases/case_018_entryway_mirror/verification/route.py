"""Emit clear-route and opaque-wall proofs for the supported RGB bounds."""

from typing import Any

from spatial_benchmark.verification.lean.terms import (
    boxed,
    millimetres,
    obstacle_list,
    point,
    theorem,
    window_term,
)


def route_proofs(
    geometry: dict[str, Any], source: dict[str, Any], cameras: dict[str, Any]
) -> list[str]:
    entries = source["clear_sections"]
    proof = ["def photographedEye : PointBox := " + boxed(source["observer"])]
    for name, bounds in source["target"].items():
        proof.append(f"def photographedTarget_{name} : PointBox := {boxed(bounds)}")
        coords = [
            millimetres(value) * 1000
            for value in geometry["variants"][name]["umbrella"]
        ]
        e = point([millimetres(value) * 1000 for value in geometry["observer"]])
        proof.append(
            theorem(
                f"entryway_{name}_world_satisfies_source",
                f"photographedEye.Contains {e} ∧ photographedTarget_{name}.Contains {point(coords)}",
                "by unfold PointBox.Contains Interval.Contains; decide",
            )
        )

    coverage_lo, coverage_hi = [
        bound * 1000 for bound in cameras["base"]["route_coverage_z"]
    ]
    if any(s["z"][0] < coverage_lo or coverage_hi < s["z"][1] for s in entries):
        raise ValueError("A clear window exceeds the renderer's obstacle export.")
    obstacles = obstacle_list(cameras["base"]["route_obstacles"], 1000)
    path_names = []
    for index, section in enumerate(entries):
        label = f"photographedWindow{index}"
        path_names.append(label)
        proof.append(f"def {label} : Opening := {window_term(section)}")
        proof.append(
            theorem(
                f"{label}_empty_in_render", f"emptyWindow {label} {obstacles} = true"
            )
        )
        proof.append(
            theorem(
                f"{label}_all_corners",
                f"windowCorners {label} photographedEye photographedTarget_base = true",
            )
        )
    proof += clear_route_proof(entries, path_names)
    wall = source["wall"]
    proof += blocked_route_proof(wall, cameras["twin"], source["target"]["twin"])
    return proof


def clear_route_proof(entries: list[dict[str, Any]], names: list[str]) -> list[str]:
    windows = "[" + ", ".join(names) + "]"
    low, high = entries[0]["depth"][0], entries[-1]["depth"][1]
    return [
        f"""theorem entryway_base_source (eye target : Point)
    (eyeSeen : photographedEye.Contains eye)
    (targetSeen : photographedTarget_base.Contains target) :
    Entryway.clearRoute {windows} eye target :=
  Entryway.clearFromWindows (low := {low}) (high := {high}) eyeSeen targetSeen
    (by decide) (by decide) (by decide) (by decide)
#print axioms entryway_base_source
"""
    ]


def blocked_route_proof(
    wall: dict[str, Any], camera: dict[str, Any], target_bounds: list[list[int]]
) -> list[str]:
    wall_box = [
        [coordinate * 1000 for coordinate in span] for span in camera["solid_left_wall"]
    ]
    target = [
        [coordinate * 1000 for coordinate in span] for span in camera["target_box"]
    ]

    def encloses(outer: list[list[int]], inner: list[list[int]]) -> str:
        return " ∧ ".join(
            f"({a}) ≤ ({x}) ∧ ({y}) ≤ ({b})"
            for (a, b), (x, y) in zip(outer, inner, strict=True)
        )

    return [
        f"def photographedWall : Opening := {window_term(wall)}",
        theorem(
            "entryway_twin_world_silhouette_in_source_box",
            encloses(target_bounds, target),
        ),
        theorem(
            "entryway_twin_wall_in_render",
            encloses(wall_box, [wall["x"], [0, 0], wall["z"]])
            + " ∧ photographedWall.depth.Contains 0",
            "by unfold Interval.Contains; decide",
        ),
        """theorem entryway_twin_source (eye target : Point)
    (eyeSeen : photographedEye.Contains eye)
    (targetSeen : photographedTarget_twin.Contains target)
    (opaquePlane : Int) (seenWall : photographedWall.depth.Contains opaquePlane) :
    eye.y < opaquePlane ∧ opaquePlane < target.y ∧
    atPlane photographedWall.horizontal eye.x target.x eye.y target.y opaquePlane ∧
    atPlane photographedWall.vertical eye.z target.z eye.y target.y opaquePlane :=
  Entryway.wallFromWindow eyeSeen targetSeen (by decide) (by decide) (by decide)
    opaquePlane seenWall
#print axioms entryway_twin_source
""",
    ]

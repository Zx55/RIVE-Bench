"""Emit entryway truth, source proofs, and applicable camera contracts."""

from typing import Any

from spatial_benchmark.dataset.packets.originals import VARIANTS
from spatial_benchmark.dataset.cases.case_018_entryway_mirror.verification.camera import (
    camera_proofs,
)
from spatial_benchmark.dataset.cases.case_018_entryway_mirror.verification.route import (
    route_proofs,
)
from spatial_benchmark.verification.lean.terms import (
    affirmative,
    integer,
    interval,
    millimetres,
    theorem,
    triple,
)


def ray_in_observed_band(
    name: str,
    target: str,
    geometry: dict[str, Any],
    observations: dict[str, Any],
) -> str | None:
    """Check the exact world ray against the image-derived vertical band."""
    vertical = observations.get("vertical")
    if not vertical or not vertical.get("lintel_observed"):
        return None

    tile_mm = millimetres(geometry["tile"])
    ticks = observations["tile_scale"]
    low, high = (end * tile_mm for end in vertical["clear_band"])
    eye_y, eye_z = map(millimetres, geometry["observer"][1:])
    goal_y, goal_z = map(millimetres, geometry["variants"][name]["umbrella"][1:])
    front, back = map(millimetres, geometry["door_depth"])
    y_span = goal_y - eye_y
    numerators = [
        ticks * (eye_z * y_span + (goal_z - eye_z) * (plane - eye_y))
        for plane in (front, back)
    ]
    if not all(low * y_span < value < high * y_span for value in numerators):
        return None

    bounds = interval((low, high))
    return f"""theorem entryway_{name}_world_ray_in_observed_band (y : Int)
    (inDepth : entrywayDoor.depth.Contains y) :
    atPlane {bounds} (entrywayEye.z * {ticks}) ({target}.z * {ticks}) entrywayEye.y {target}.y y :=
  insideBetweenPlanes (lo := {front}) (hi := {back}) (by decide) (by decide) inDepth.1 inDepth.2
#print axioms entryway_{name}_world_ray_in_observed_band
"""


def proofs(
    geometry: dict[str, Any], answers: dict[str, str], observations: dict[str, Any]
) -> list[str]:
    depths = interval(tuple(map(millimetres, geometry["door_depth"])))
    horiz = interval(tuple(map(millimetres, geometry["door_edges"])))
    vert = interval(tuple(map(millimetres, geometry["door_height"])))
    eye = triple(geometry["observer"])
    proof_lines = [
        f"def entrywayDoor : Opening := ⟨{depths}, {horiz}, {vert}⟩",
        f"def entrywayEye : Point := {eye}",
    ]
    if observations["kind"] == "source_visibility":
        for name in VARIANTS:
            point_mm = triple(geometry["variants"][name]["umbrella"])
            check = f"coversOpening entrywayDoor entrywayEye {point_mm}"
            proof_lines.append(
                theorem(
                    f"entryway_{name}_gt",
                    affirmative(answers[name], check),
                )
            )
        cameras = observations["camera_geometry"]
        return (
            proof_lines
            + route_proofs(geometry, observations, cameras)
            + camera_proofs(geometry, cameras)
        )

    opening = interval(observations["opening"])
    jamb = integer(observations["leftmost_jamb"])
    ticks = integer(observations["tile_scale"])
    tile_mm = millimetres(geometry["tile"])
    if "vertical" in observations:
        band = interval(observations["vertical"]["clear_band"])
        proof_lines.append(
            theorem(
                "entryway_visible_vertical_band_compatible",
                f"entrywayDoor.vertical.lo * {ticks} < ({band} : Interval).lo * {tile_mm} ∧ "
                f"({band} : Interval).hi * {tile_mm} < entrywayDoor.vertical.hi * {ticks}",
                "by decide",
            )
        )
    for name in VARIANTS:
        target = f"entrywayTarget_{name}"
        point = triple(geometry["variants"][name]["umbrella"])
        proof_lines.append(f"def {target} : Point := {point}")
        ray = f"coversOpening entrywayDoor entrywayEye {target}"
        if answers[name] == "A":
            proof_lines.append(theorem(f"entryway_{name}_gt", ray))
            proof_lines.append(
                f"""theorem entryway_{name}_slab (y : Int) (inDepth : entrywayDoor.depth.Contains y) :
    atPlane entrywayDoor.horizontal entrywayEye.x {target}.x entrywayEye.y {target}.y y ∧
    atPlane entrywayDoor.vertical entrywayEye.z {target}.z entrywayEye.y {target}.y y :=
  clearSlab entrywayDoor entrywayEye {target} entryway_{name}_gt y inDepth
#print axioms entryway_{name}_slab
"""
            )
        else:
            proof_lines.append(
                theorem(
                    f"entryway_{name}_gt",
                    f"¬ ({ray})",
                    """by
  apply blockAtPlane (plane := 0)
  unfold blockedOnLeft Interval.Contains
  decide""",
                )
            )

        observed_ray = ray_in_observed_band(name, target, geometry, observations)
        if observed_ray is not None:
            proof_lines.append(observed_ray)

        crossing = interval(observations["crossings"][name])
        proof_lines.append(
            f"""theorem entryway_{name}_source_compatible :
    let span : Interval := {crossing}
    let den := ({target}.y - entrywayEye.y) * {tile_mm}
    let num := numerator entrywayEye.x {target}.x entrywayEye.y {target}.y 0 * {ticks}
    span.ContainsRatio num den := by
  unfold Interval.ContainsRatio
  decide
#print axioms entryway_{name}_source_compatible
"""
        )
        if answers[name] == "A":
            proof_lines.append(
                f"""theorem entryway_{name}_source_horizontal (num den : Int)
    (bounds : Interval.ContainsRatio {crossing} num den) :
    ({opening} : Interval).lo * den < num ∧ num < ({opening} : Interval).hi * den :=
  horizontalClearFromBounds bounds (by decide) (by decide)
#print axioms entryway_{name}_source_horizontal
"""
            )
        else:
            proof_lines.append(
                f"""theorem entryway_{name}_source_horizontal (num den : Int)
    (bounds : Interval.ContainsRatio {crossing} num den) : num < {jamb} * den :=
  horizontalBlockedLeftFromBounds bounds (by decide)
#print axioms entryway_{name}_source_horizontal
"""
            )
    return proof_lines

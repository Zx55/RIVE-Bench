"""Emit mirror and frustum contracts from the renderer's bounds."""

from fractions import Fraction
from math import lcm
from typing import Any

from spatial_benchmark.verification.lean.terms import (
    boxed,
    igrange,
    millimetres,
    obstacle_list,
    point,
    theorem,
)


def resolve_clip(clip: list[dict[str, Any]], scale: int, guard: int) -> str:
    return (
        "["
        + ", ".join(
            f"⟨{point(plane['inward'])}, {(plane['offset'] + guard) * scale}⟩"
            for plane in clip
        )
        + "]"
    )


def separating_plane(
    camera: dict[str, Any], bounds: list[list[int]], guard: int
) -> str | None:
    for clip in camera["clip"]:
        normal = clip["inward"]
        maximum = sum(
            coefficient * (high if coefficient >= 0 else low)
            for coefficient, (low, high) in zip(normal, bounds, strict=True)
        )
        threshold = clip["offset"] - guard
        if maximum < threshold:
            return f"⟨{point(normal)}, {threshold}⟩"
    return None


def excluded_target(
    name: str, target: str, placement: str, inclusion: str, plane: str
) -> str:
    return f"""theorem {name} (p : Point)
    (onTarget : PointBox.Contains {target} p) : ¬ ClipPlane.Inside {plane} {placement} :=
  excludesClippedBox (by decide) {inclusion}
#print axioms {name}
"""


def camera_proofs(geometry: dict[str, Any], cameras: dict[str, Any]) -> list[str]:
    proof = []
    mirror_x = millimetres(geometry["mirror_x"])
    for name, camera in cameras.items():
        mirror = camera["mirror"]
        eye = mirror["eye"]
        target = [
            millimetres(value) for value in geometry["variants"][name]["umbrella"]
        ]
        virtual = [2 * mirror_x - target[0], target[1], target[2]]
        t = Fraction(mirror_x - eye[0], virtual[0] - eye[0])
        hit = [a + t * (b - a) for a, b in zip(eye, virtual, strict=True)]
        scale = lcm(*(value.denominator for value in hit))
        hit_point = point([int(value * scale) for value in hit])
        ys, zs = (igrange(span, scale) for span in mirror["panel"])
        near_z, far_z = mirror["coverage_z"]
        if min(eye[2], target[2]) < near_z or far_z < max(eye[2], target[2]):
            raise ValueError("The mirror obstacle export does not cover both ray legs.")
        clip = resolve_clip(mirror["clip"], scale, camera["plane_guard"])
        boxes = obstacle_list(mirror["obstacles"], scale)
        proof.append(
            theorem(
                f"entryway_{name}_mirror_sees_sample",
                f"mirrorSampleVisible ({mirror_x * scale}) {ys} {zs} {point(eye, scale)} "
                f"{hit_point} {point(target, scale)} {clip} {boxes} = true",
            )
        )

        whole = camera["target_box"]
        target_bounds = boxed(whole)
        guard = camera["plane_guard"]
        for role in ("mirror", "terminal"):
            clipping = separating_plane(camera[role], whole, guard)
            if clipping is None:
                if role == "terminal":
                    raise ValueError(
                        "The terminal view no longer clips the full target."
                    )
                continue
            proof.append(
                excluded_target(
                    f"entryway_{name}_{role}_has_no_direct_target",
                    target_bounds,
                    "p",
                    "onTarget",
                    clipping,
                )
            )
        reflected = [
            [2 * mirror_x - whole[0][1], 2 * mirror_x - whole[0][0]],
            *whole[1:],
        ]
        clipping = separating_plane(camera["terminal"], reflected, guard)
        if clipping is None:
            raise ValueError(
                "The terminal view no longer clips the full reflected target."
            )
        proof.append(
            excluded_target(
                f"entryway_{name}_terminal_has_no_reflected_target",
                target_bounds,
                f"(p.reflectX ({mirror_x}))",
                f"(PointBox.reflectedContains (plane := ({mirror_x})) onTarget)",
                clipping,
            )
        )
    return proof

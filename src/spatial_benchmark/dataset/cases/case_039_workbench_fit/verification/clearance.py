"""Bind measured box clearance and emit its world and source proofs."""

import math
from fractions import Fraction
from pathlib import Path
from typing import Any

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.dataset.cases.case_039_workbench_fit.evidence import measure
from spatial_benchmark.dataset.cases.case_039_workbench_fit.layout import (
    OCCLUDED_WIDTHS,
)
from spatial_benchmark.dataset.packets.originals import VARIANTS
from spatial_benchmark.verification.evidence.source import (
    TILE_SCALE,
    enclosing_ticks,
    packet_annotations,
)
from spatial_benchmark.verification.lean.terms import (
    affirmative,
    interval,
    theorem,
    triple,
)


def check_geometry(geometry: dict[str, Any], world: dict[str, Any]) -> list[str]:
    for name in VARIANTS:
        dimensions = geometry[name]
        bay = (
            dimensions["bay_width"],
            dimensions["usable_depth"],
            dimensions["bay_height"],
        )
        margins = [
            allow - need for allow, need in zip(bay, dimensions["bin"], strict=True)
        ]
        if not all(
            math.isclose(actual, recorded, abs_tol=1e-9)
            for actual, recorded in zip(
                margins, world[name]["width_depth_height_margins_m"], strict=True
            )
        ):
            raise ValueError(
                f"Frozen clearance margins differ from the renderer in {name}."
            )
    return ["width, depth, and height clearance margins"]


def source(
    root: Path, _geometry: dict[str, Any], _world: dict[str, Any]
) -> dict[str, Any]:
    path = root / "observations.json"
    if not path.is_file():
        return {
            "kind": "missing_intervals",
            "missing": [
                "No frozen RGB measurement bounds for the bin and available bay.",
                "Unequal ground and lid planes need calibrated scale and vertical registration.",
            ],
        }
    observations = packet_annotations(root)
    measured = measure(root, observations)
    if observations["bounds_tiles"] != measured["bounds_tiles"]:
        raise ValueError("The frozen intervals differ from the recomputed RGB readout.")
    return {
        "kind": "fit_intervals",
        "scope": "Width, depth, and height of the box and fixed-orientation bay in floor-tile units",
        "annotation_sha256": sha(path.read_bytes()),
        "assumptions": [observations["method"], *observations["assumptions"]],
        "tile_scale": TILE_SCALE,
        "bounds": {
            name: {
                item: [enclosing_ticks(*bound) for bound in axes]
                for item, axes in observations["bounds_tiles"][name].items()
            }
            for name in VARIANTS
        },
    }


def size_bounds(axes: list[list[int]]) -> str:
    width, depth, height = map(interval, axes)
    return f"⟨{width}, {depth}, {height}⟩"


def omission_proofs(dimensions: dict[str, Any]) -> list[str]:
    bin_dims = dimensions["bin"]
    bay_dims = (
        dimensions["bay_width"],
        dimensions["usable_depth"],
        dimensions["bay_height"],
    )
    bin_size = triple(bin_dims)
    bay_size = triple(bay_dims)
    wider = triple((OCCLUDED_WIDTHS["bin"], *bin_dims[1:]))
    narrower = triple((OCCLUDED_WIDTHS["bay"], *bay_dims[1:]))
    side = "WorkbenchFit.sameSideProfile"
    narrow = "WorkbenchFit.narrowOpening"
    return [
        theorem(
            "fit_without_bin_view_witness",
            f"{side} {bin_size} {wider} ∧ {narrow} ({wider}, {bay_size})",
            f"by unfold {side} {narrow}; decide",
        ),
        theorem(
            "fit_without_bay_view_witness",
            f"{side} {bay_size} {narrower} ∧ {narrow} ({bin_size}, {narrower})",
            f"by unfold {side} {narrow}; decide",
        ),
    ]


def proofs(
    geometry: dict[str, Any], answers: dict[str, str], observations: dict[str, Any]
) -> list[str]:
    result = omission_proofs(geometry["base"])
    for name in VARIANTS:
        dims = geometry[name]
        box = triple(dims["bin"])
        clearance = (dims["bay_width"], dims["usable_depth"], dims["bay_height"])
        bay = triple(clearance)
        label = answers[name]
        result.append(
            theorem(f"fit_{name}_gt", affirmative(label, f"Fits {box} {bay}"))
        )
        if observations["kind"] != "fit_intervals":
            continue

        bounds = observations["bounds"][name]
        width, depth, height = zip(bounds["box"], bounds["bay"], strict=True)
        axes = (width, depth, height)
        box_bounds, bay_bounds = size_bounds(bounds["box"]), size_bounds(bounds["bay"])
        scale = Fraction(observations["tile_scale"]) / Fraction(str(dims["tile"]))
        seen_box, seen_bay = triple(dims["bin"], scale), triple(clearance, scale)
        result.append(
            theorem(
                f"fit_{name}_source_compatible",
                f"SizeBounds.Contains {box_bounds} {seen_box} ∧ SizeBounds.Contains {bay_bounds} {seen_bay}",
                "by unfold SizeBounds.Contains Interval.Contains; decide",
            )
        )
        if all(needed[1] < available[0] for needed, available in axes):
            source_label = "A"
            lemma = "fitFromBounds boxSeen baySeen (by decide) (by decide) (by decide)"
        elif depth[1][1] < depth[0][0]:
            source_label = "B"
            lemma = "blockedDepthFromBounds boxSeen baySeen (by decide)"
        else:
            continue
        if source_label != label:
            raise ValueError(f"The workbench source readout disagrees with {name}.")
        claim = affirmative(label, "Fits box bay")
        result.append(
            f"""theorem fit_{name}_source (box bay : Size)
    (boxSeen : SizeBounds.Contains {box_bounds} box)
    (baySeen : SizeBounds.Contains {bay_bounds} bay) : {claim} :=
  {lemma}
#print axioms fit_{name}_source
"""
        )
    return result

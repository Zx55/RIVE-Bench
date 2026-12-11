"""Freeze exact fixture geometry, calibrated sources, and Lean obligations together."""

from math import dist
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_020_plinth_service_rack.case import CASE
from spatial_benchmark.dataset.cases.case_020_plinth_service_rack.layout import (
    FILM,
    SOURCES,
    geometry,
    world_name,
)
from spatial_benchmark.dataset.cases.case_020_plinth_service_rack.verification.evidence import (
    source,
)
from spatial_benchmark.dataset.cases.case_020_plinth_service_rack.verification.proofs import (
    source_proofs,
    world_proofs,
)
from spatial_benchmark.verification.recipe import Recipe


def check_geometry(frozen: Record, rendered: Record) -> list[str]:
    if frozen != geometry() or rendered["authored_layout"] != frozen:
        raise ValueError(
            "The frozen scene parameters and rendered physical worlds must agree."
        )
    if rendered["stage"] != "dressed" or not rendered["extra_clutter"]:
        raise ValueError(
            "The final proof uses the dressed stage and its fixed internal control pair."
        )
    rows = {
        (row["variant"], row["view"]): row for row in rendered["captures_inspected"]
    }
    required = {
        (capture.variant, capture.view.id)
        for capture in CASE.captures(rendered["stage"])
    }
    if set(rows) != required or len(rows) != len(rendered["captures_inspected"]):
        raise ValueError("The exact fixed-camera receipts are incomplete.")

    for (variant, view), row in rows.items():
        role = view % 10
        film = FILM[role]
        found = row["findings"]
        name = world_name(variant, view)
        world = frozen["worlds"][name]
        if (
            found["world"] != name
            or found["original"] != role
            or found["answer"] != world["answer"]
            or found["projection"] != "ORTHO"
            or found["image_size"] != list(film.size)
            or abs(found["ortho_width_m"] - film.width) > 1e-5
            or dist(found["camera_normal"], (0, 1, 0) if role <= 2 else (0, 0, -1))
            > 1e-6
            or row["camera"]["matrix_world"]
            != rows["base", role]["camera"]["matrix_world"]
            or min(found["changed_mesh_outside_px"].values()) <= 4
        ):
            raise ValueError(
                f"An observation fails the fixed normal-camera projection contract: {variant}/{view}."
            )
        if role <= 2:
            if [w["pad_top_mm"] for w in found["contacts"]] != world[
                "top" if role == 1 else "lower"
            ]:
                raise ValueError(
                    "Contact heights must agree with evaluated coplanar mesh faces."
                )
            if any(
                abs(row["same_depth_mm"] - frozen["contacts"]["front_y"]) > 0.001
                or min(row["overlap_mm"]) < 180
                for row in found["contacts"]
            ):
                raise ValueError(
                    "Both physical faces must be witnessed in the same profile plane."
                )
        else:
            wanted = frozen["pegs"]["depth" if role == 3 else "projection"]
            if any(
                abs(c["depth_mm"] - wanted) > 0.002
                for chart in found["charts"]
                for c in chart["circles"]
            ):
                raise ValueError(
                    "Actual machined socket depth and pin projection must match the physical fit."
                )
    if (
        not 0 < frozen["pegs"]["projection"] < frozen["pegs"]["depth"]
        or not 0 < frozen["pegs"]["pin_radius"] < frozen["pegs"]["socket_radius"]
    ):
        raise ValueError(
            "Positive mounted hole depths and radial clearances are required."
        )
    return [
        "Camera rays inspect the same-depth upper and lower mating faces, exposed backing through each retracted joint, and permanent fixture identifiers.",
        "Separate matched chart rays locate both datum squares and the signed arrow, actual cylindrical shaft rims, and open machined bores with recessed floors.",
        "All adjusted meshes influencing another role are excluded from the relevant direct orthographic view. The native omission audit independently checks residual lighting.",
        "Every pin extends 22 mm past its mating gauge face. Each drilled socket is 32 mm deep.",
    ]


def labels(world: Record) -> dict[str, str]:
    return {
        name: world["authored_layout"]["worlds"][world_name(name, SOURCES[0])]["answer"]
        for name in ("base", "twin")
    }


RECIPE = Recipe(
    CASE.query,
    "plinth",
    source,
    world_proofs,
    check_geometry,
    labels,
    option_proofs=source_proofs,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
)

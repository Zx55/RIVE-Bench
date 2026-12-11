"""Scene layouts and the public task for the stage sightbank."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

from .geometry import layout, rival

CASE_ID = "stage_sightbank"
TITLE = "Stage sightbank"
QUERY = "projected_segment_intersection"
QUESTION = (
    "From the same viewing point, the two red stripes appear along one straight line "
    "and the two blue stripes appear along another. The brass notch on the height stand "
    "marks the height of that viewing point above the common floor. The bands on the uprights "
    "and the wide ticks on the stand are one floor-tile width apart. From that point, "
    "which lettered pairs of rods would appear to cross strictly between the ends of both "
    "rods? Compare their centerlines. Select all that apply. One or more may be correct."
)
OPTIONS = {label: f"Rod pair {label}" for label in "ABCD"}
ROLE_NAMES = (
    "Red stripe rig",
    "Blue stripe rig",
    "Height stand",
    "Rod pairs A and B",
    "Rod pairs C and D",
)


def view(role: int) -> View:
    camera = layout()["cameras"][f"{role:02d}"]
    return View(
        role,
        ROLE_NAMES[role - 1],
        tuple(camera["eye"]),
        tuple(camera["aim"]),
        36 / camera["focal_width"],
        filename=f"{role:02d}",
    )


def alternate_view(omit: int, role: int) -> View:
    source = view(role)
    index = 100 + 10 * omit + role
    return View(
        index,
        f"Alternate {omit} role {role}",
        source.eye,
        source.look_at,
        source.lens_mm,
        str(index),
    )


def alternate_views() -> tuple[View, ...]:
    return tuple(
        alternate_view(omit, role) for omit in range(1, 6) for role in range(1, 6)
    )


def geometry() -> Record:
    base = layout()
    worlds = {"base": base}
    for omit in base["omissions"]:
        worlds[omit] = rival(base, omit)
    return {"worlds": worlds}

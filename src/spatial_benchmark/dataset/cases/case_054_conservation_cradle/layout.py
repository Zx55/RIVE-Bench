"""Scene layouts and public task for the conservation cradle."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

from .geometry import alternate, layout

CASE_ID = "conservation_cradle"
TITLE = "Conservation cradle"
QUERY = "planar_roller_form_closure"
QUESTION = (
    "The stone plate rests flat in its cradle. Keep the two fixed rollers and "
    "install one lettered two-roller assembly at a time. The spare assemblies are "
    "shown fitted around matching templates. All four roller centers stay fixed and "
    "their heads just touch the plate without friction. Which assemblies prevent every "
    "nonzero initial in-plane movement, including a combined slide and turn? "
    "Select all that apply. One or more may be correct."
)
OPTIONS = {label: f"Assembly {label}" for label in "ABCD"}
ROLE_NAMES = (
    "West permanent restraint",
    "South permanent restraint",
    "Replacement assemblies A and B",
    "Replacement assemblies C and D",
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
        alternate_view(omit, role) for omit in range(1, 5) for role in range(1, 5)
    )


def geometry() -> Record:
    base = layout()
    worlds = {"base": base}
    for omit in base["controls"]:
        worlds[omit] = alternate(base, omit)
    return {"worlds": worlds}

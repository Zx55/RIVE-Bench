"""Scene layouts and public task for the ravine marker bed."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

from .geometry import alternative, configuration

CASE_ID = "ravine_marker_bed"
TITLE = "Ravine marker bed"
QUERY = "inclined_mineral_plane_crossing"
QUESTION = (
    "Trace the middle of the dark band touched by the forked white vein in the "
    "split-rock close-up. The two dark bands continue as planes beneath the covered "
    "slopes. The marked cuts share a survey grid, and their half-metre masonry "
    "courses start at the same path level. For which lettered pairs would a straight "
    "line joining the two marker "
    "centers cross the selected plane strictly between the markers? Select all that "
    "apply. One or more may be correct."
)
OPTIONS = {label: f"Marker pair {label}" for label in "ABCD"}
ROLE_NAMES = (
    "West trace cutting",
    "North trace cutting",
    "Split rock selector",
    "Covered marker face A and B",
    "Covered marker face C and D",
)


def view(role: int) -> View:
    camera = configuration()["cameras"][f"{role:02d}"]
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
    base = configuration()
    worlds = {"base": base}
    for omit in base["controls"]:
        worlds[omit] = alternative(base, omit)
    return {"worlds": worlds}

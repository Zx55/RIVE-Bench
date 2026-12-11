"""Scene layouts and public task for the headland approach."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

from .geometry import ROLES, alternative, configuration

CASE_ID = "headland_approach"
TITLE = "Headland approach"
QUERY = "monotonic_radial_distance_on_walks"
QUESTION = (
    "On which walks does your straight-line distance to the base of the bell post "
    "keep decreasing all the way? Follow the arrows along each center stripe. "
    "The walks and post bases are level. Photos 2 and 3 look straight down. Select all that apply."
)
OPTIONS = {label: f"Walk {label}" for label in "ABCD"}
ROLE_NAMES = (
    "Round mounts beneath the shelter cladding",
    "Western marked walks",
    "Eastern marked walks",
    "Opening in the red end frame",
    "Fitted hanger collar through the service eyepiece",
)


def view(role: int) -> View:
    camera = configuration()["cameras"][role - 1]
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
    return tuple(alternate_view(i, i) for i in map(int, ROLES))


def geometry() -> Record:
    base = configuration()
    worlds = {"base": base}
    for omit in ROLES:
        worlds[omit] = alternative(base, omit)
    return {"worlds": worlds}

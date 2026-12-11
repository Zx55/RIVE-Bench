"""Scene layouts and public task for the annex service chase."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

from .geometry import alternative, configuration

CASE_ID = "annex_chase_intersection"
TITLE = "Annex service chase"
QUERY = "finite_service_bore_intersection"
QUESTION = (
    "One west socket and one east socket are joined by a straight round bore. "
    "The red centering head in the inspection hatch marks the axis at that survey station. "
    "The grids use the same site datum and the bore ends at the two socket centers, with "
    "flat end faces perpendicular to its axis. Each lettered pair of marks defines one "
    "proposed straight centerline between those marks. Which centerlines enter the inside "
    "of the lined bore strictly between its two end faces? Select all that apply. One or "
    "more may be correct."
)
OPTIONS = {letter: f"Centerline {letter}" for letter in "ABCD"}
ROLE_NAMES = (
    "West room sockets and liner diameter",
    "East room sockets",
    "Surveyed ends A and B",
    "Loft trial line C",
    "Service-room trial line D",
    "Fixed X 2.8 chase-centering gauge",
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
    return tuple(
        alternate_view(omit, role) for omit in range(1, 7) for role in range(1, 7)
    )


def geometry() -> Record:
    base = configuration()
    worlds = {"base": base}
    for omit in ("01", "02", "03", "04", "05", "06"):
        worlds[omit] = alternative(base, omit)
    return {"worlds": worlds}

"""Scene layouts and public task for the beacon phase exhibit."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

from .geometry import alternative, configuration

CASE_ID = "beacon_phase_exhibit"
TITLE = "Beacon phase exhibit"
QUERY = "cyclic_pointer_alignment"
QUESTION = (
    "Start with the pointers as pictured and turn the crank clockwise through its marked arc "
    "from START to STOP. In each pair, the ivory pointer is carried by the pulley at the dial "
    "center. Its input pulley follows the crank and its belt does not slip. The covered red "
    "drive links equal pulleys by a non-slip belt. Its test disk and all red pointers turn "
    "together through the same angle. The red test disk is shown after a short clockwise jog "
    "of the crank. The white mark shows the disk's starting position. "
    "In which pairs will both pointers point along the same "
    "outward direction from their common center, at the same instant strictly between START "
    "and STOP? Select all that apply. One or more may be correct."
)
OPTIONS = {letter: f"Pointer pair {letter}" for letter in "ABCD"}
ROLE_NAMES = (
    "Marked crank arc and adjustable stop",
    "Paired wheels A and B",
    "Paired wheels C and D",
    "After the clockwise red-drive test jog",
    "Independent wind repeater",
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
        alternate_view(omit, role) for omit in range(1, 5) for role in range(1, 6)
    )


def geometry() -> Record:
    base = configuration()
    worlds = {"base": base}
    for omit in ("01", "02", "03", "04"):
        worlds[omit] = alternative(base, omit)
    return {"worlds": worlds}

"""Planar arm with a high-side elbow guide and removable socket tests."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

CASE_ID = "two_link_access_arm"
TITLE = "Reaching the sockets behind a worktop"
QUERY = "two_link_arm_socket_reach_without_shelf_contact"
QUESTION = (
    "Which sockets let the two-link arm sit clear of the shelf? The elbow "
    "must stay on the striped side of the lip. Test each socket separately. Select all "
    "that apply. One or more may be correct."
)
OPTIONS = {letter: f"Socket {letter}" for letter in "ABCD"}
NAMES = (
    "Links and bearing spacing",
    "Elbow lip",
    "Socket plate",
    "Suspended shelf",
    "Service arm",
)
SOURCE = (1, 2, 3, 4)
CONTROL_ROLES = {
    11: (1, "twin"),
    12: (2, "omit_lip"),
    13: (3, "omit_sockets"),
    14: (4, "omit_shelf"),
}
GRID_MM = 100
ARM_HALF = 4
HUB_RADIUS = 24


def state(name: str) -> Record:
    length = 170 if name == "twin" else 300
    minimum_y = -190 if name == "omit_lip" else 20
    sockets = [
        [370, 0],
        [520, 0],
        [290, 125],
        [250, -120] if name == "omit_sockets" else [680, 50],
    ]
    shelf = [567, 597, 79, 117] if name == "omit_shelf" else [348, 395, 65, 132]
    return {
        "length": length,
        "minimum_y": minimum_y,
        "sockets": sockets,
        "shelf": shelf,
    }


def geometry() -> Record:
    return {
        "states": {
            name: state(name)
            for name in ("base", "twin", "omit_lip", "omit_sockets", "omit_shelf")
        }
    }


def role_for(variant: str, number: int) -> tuple[int, str]:
    return CONTROL_ROLES.get(number, (number, variant))


def view(number: int) -> View:
    role, _ = role_for("base", number)
    return View(
        number,
        NAMES[role - 1] + (" control" if number in CONTROL_ROLES else ""),
        (0, 0, 13),
        (0, 0, 0),
        50,
    )

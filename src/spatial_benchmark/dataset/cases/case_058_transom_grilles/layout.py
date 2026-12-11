"""Shared shape coordinates, the mounted registration and actual capture roles."""

from copy import deepcopy
from dataclasses import dataclass

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

from .geometry import DATA, ORDER

CASE_ID = "transom_grilles"
TITLE = "Greenhouse transom grilles"
QUERY = "registered_common_aperture_connectivity"
QUESTION = (
    "The two pierced screens seat flush in the transom. Looking square-on through both "
    "fitted screens, which ring pairs lie in one continuous clear patch? Select all that apply."
)
OPTIONS = {k: f"Ring pair {k}" for k in ORDER}
CORE = (1, 2, 3, 4, 5, 6)
STATES = {"base": "base", "twin": "6"}
ADDITIONAL_STATES = ("1", "2", "3", "4", "5")
EXTRA = {
    100 + 10 * i + j: (j, s) for i, s in enumerate(ADDITIONAL_STATES, 1) for j in CORE
}
P = tuple[float, float, float]
UNIT = DATA["grid_pitch_m"]
BAYS = {label: (6 * (i % 2), 6 * (i // 2)) for i, label in enumerate(ORDER)}


@dataclass(frozen=True)
class Frame:
    width: int
    height: int
    pitch: float
    origin_x: float
    origin_y: float


CAMERAS = {
    1: Frame(1536, 1512, 106, 186, 230),
    2: Frame(1536, 2130, 106, 186, 230),
    3: Frame(1536, 565, 112, 153, 472),
    4: Frame(1536, 794, 109, 168, 112),
    5: Frame(1536, 794, 109, 168, 112 - 6 * 109),
    6: Frame(1120, 1050, 100, 110, 140),
}


def geometry() -> Record:
    return deepcopy(DATA)


def state_for(variant: str, identifier: int) -> tuple[int, str]:
    return (identifier, STATES[variant]) if identifier < 100 else EXTRA[identifier]


def xyz(p: P) -> P:
    return p[0] * UNIT, -p[1] * UNIT, p[2] * UNIT


def view(identifier: int) -> View:
    role, _ = state_for("base", identifier)
    f = CAMERAS[role]
    x = (f.width / 2 - f.origin_x) / f.pitch
    y = (f.height / 2 - f.origin_y) / f.pitch
    names = (
        "Copper screen at setting jig",
        "Green screen at workbench",
        "Seated screen header",
        "Upper ring survey",
        "Lower ring survey",
        "Locked vertical slide and its alternate row detent",
    )
    label = names[role - 1]
    return View(
        identifier,
        label if identifier < 100 else f"Control {identifier} {label}",
        xyz((x, y, 32)),
        xyz((x, y, 0)),
        52,
    )

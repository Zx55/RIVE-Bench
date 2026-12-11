"""Pattern block, matched mount charts and their calibrated camera frames."""

from copy import deepcopy
from dataclasses import dataclass

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

from .geometry import DATA

CASE_ID = "pattern_stand_balance"
TITLE = "Pattern stand balance"
QUERY = "subtracted_solid_support_stability"
QUESTION = (
    "Fit each stand to the shown mount, matching the block's striped corner. "
    "The uniform block has only the two vertical-sided recesses, with the probes touching their floors. "
    "With the lids off, the three contacts prevent sliding but cannot pull the block down. "
    "Which stands keep it from tipping? "
    "Select all that apply."
)
OPTIONS = {key: f"Stand {key}" for key in "ABCD"}
CORE = (1, 2, 3, 4, 5, 6)
STATES = {"base": "base", "twin": "6"}
ADDITIONAL_STATES = ("1", "2", "3", "4", "5")
EXTRA = {
    100 + 10 * k + role: (role, state)
    for k, state in enumerate(ADDITIONAL_STATES, 1)
    for role in CORE
}
GROUPS = {4: ("A", "D"), 5: ("C", "B")}
UNIT = 0.10
P = tuple[float, float, float]


@dataclass(frozen=True)
class Frame:
    eye: P
    look: P
    span: float
    native: tuple[int, int]


ROLES = {
    1: Frame(
        (566 / 94, 448 / 94, 27), (566 / 94, 448 / 94, 0), 1460 / 94, (1752, 1512)
    ),
    2: Frame(
        (620 / 110 - 1.2, -24, 417 / 110),
        (620 / 110 - 1.2, 0, 417 / 110),
        1440 / 110,
        (1728, 1272),
    ),
    3: Frame(
        (620 / 110 + 4.7, -24, 417 / 110),
        (620 / 110 + 4.7, 0, 417 / 110),
        1440 / 110,
        (1728, 1272),
    ),
    4: Frame(
        (788 / 57, 285.5 / 57, 30), (788 / 57, 285.5 / 57, 0), 1760 / 57, (2240, 1094)
    ),
    6: Frame((0, -18, 4.35), (0, 0, 4.35), 13.2, (1584, 1104)),
    5: Frame(
        (788 / 57, 285.5 / 57, 30), (788 / 57, 285.5 / 57, 0), 1760 / 57, (2240, 1094)
    ),
}


def geometry() -> Record:
    return deepcopy(DATA)


def state_for(variant: str, view: int) -> tuple[int, str]:
    return (view, STATES[variant]) if view < 100 else EXTRA[view]


def xyz(point: P) -> P:
    x, y, z = point
    return UNIT * x, UNIT * y, UNIT * z


def view(identity: int) -> View:
    role, _ = state_for("base", identity)
    f = ROLES[role]
    title = (
        "Covered block plan",
        "Jade depth probe",
        "Amber depth probe",
        "Stands A and D",
        "Stands C and B",
        "Fitted tilt saddle and hanging plumb",
    )[role - 1]
    return View(
        identity,
        title if identity < 100 else f"Control {identity} {title}",
        xyz(f.eye),
        xyz(f.look),
        52,
    )

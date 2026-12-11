"""Authored stock and neutral camera pool for the market canopy hubs."""

from functools import cache
from math import cos, radians, sin

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

from .geometry import ORDER, SURVEY_TILT, metric_audit

CASE_ID = "market_canopy_hubs"
TITLE = "Market canopy hubs"
QUERY = "seamless_intrinsic_hub_development"
QUESTION = (
    "Each face is cut to the angle of its matching keyed tool. The holes on each "
    "cutting plate mark equal steps around a full turn. "
    "Which hubs fit the flat template with all three colored lines on their marked "
    "seams? Blue and pink mark the joint between the middle faces of the front and "
    "rear halves respectively. Start at gold and go clockwise through the front half first. "
    "The sheet may crease, but cannot stretch or overlap. Select all that apply. "
    "One or more may be correct."
)
OPTIONS = {letter: f"Hub {letter}" for letter in ORDER}
CORE = (1, 2, 3, 4, 5)
STATES = {"base": "base", "twin": "5"}
ADDITIONAL_STATES = ("1", "2", "3", "4")
EXTRA = {100 + 10 * int(s) + k: (k, s) for s in ADDITIONAL_STATES for k in CORE}
WIDTH = 1380
NATIVE_WIDTH = 1560
HEIGHT = {1: 956, 2: 956, 3: 657, 4: 657, 5: 1110}
UNITS = 0.001 / 1.12
NAMES = {
    1: "Front canopy fan rack",
    2: "Rear transport rack",
    3: "Western arcade mounting bench",
    4: "Eastern arcade mounting bench",
    5: "Detent cutting bench",
}


@cache
def geometry() -> Record:
    return {
        "camera_unit_m": UNITS,
        "worlds": metric_audit(),
        "physical_model": "seam_registered_four_plus_four_triangular_sectors",
    }


def which(variant: str, identifier: int) -> tuple[int, str]:
    return (identifier, STATES[variant]) if identifier in CORE else EXTRA[identifier]


def tilt(role: int) -> float:
    return radians(SURVEY_TILT if role in (1, 2) else 0)


def view(identifier: int) -> View:
    role, _ = which("base", identifier)
    angle = tilt(role)
    name = NAMES[role] if identifier in CORE else f"Control {identifier} {NAMES[role]}"
    return View(identifier, name, (0, -3 * sin(angle), 3 * cos(angle)), (0, 0, 0), 62)

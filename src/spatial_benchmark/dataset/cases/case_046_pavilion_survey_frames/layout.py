"""Shared configuration for the five pavilion survey photographs."""

from copy import deepcopy

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

from .geometry import DATA, P

CASE_ID = "pavilion_survey_frames"
TITLE = "Pavilion survey frames"
QUERY = "pavilion_proper_rotation"
QUESTION = (
    "The covered bars on the pavilion mount carry the same balls fixed to them in the uncovered views. "
    "All sets have the same six distances between matching centers. Which replacement frames can be "
    "translated and rotated so all four matching ball centers coincide and the brass "
    "locating collar lines up with the open socket? Select all that apply."
)
OPTIONS = {label: f"Frame {label}" for label in "ABCD"}
CORE = (1, 2, 3, 4, 5, 6)
UNIT = 0.09
CONTROL_STATES = ("other_open_socket", *DATA["omissions"].values())
STATE_TWIN = CONTROL_STATES[0]
EXTRA_CAPTURES = {
    100 + 10 * state + role: (role, CONTROL_STATES[state - 1])
    for state in range(2, len(CONTROL_STATES) + 1)
    for role in CORE
}
CAMERAS = {
    1: ((0.64, -4.32, 3.67), (0, 0, 0.59), 4.20),
    2: ((-0.91, -4.43, 2.68), (0, 0, 0.56), 4.04),
    3: ((4.60, -5.30, 4.48), (0.18, 0.14, 1.94), 4.45),
    4: ((0.65, -8.67, 5.21), (0, 0, 1.13), 8.13),
    5: ((-0.34, -8.86, 5.43), (0, 0, 1.13), 8.13),
    6: ((-3.4, -4.8, 2.35), (0.11, 0, 2.13), 2.9),
}


def xyz(p: P) -> P:
    return (p[0] * UNIT, p[1] * UNIT, p[2] * UNIT)


def geometry() -> Record:
    return deepcopy(DATA)


def state_for(variant: str, identity: int) -> tuple[int, str]:
    if identity < 100:
        return (identity, "base" if variant == "base" else STATE_TWIN)
    return EXTRA_CAPTURES[identity]


def view(identity: int) -> View:
    role, _ = state_for("base", identity)
    eye, aim, _ = CAMERAS[role]
    source_name = (
        "Single-collar survey bar",
        "Double-collar survey bar",
        "Covered pavilion mount",
        "Frames A and B",
        "Frames C and D",
        "Open and capped mounting sockets",
    )[role - 1]
    name = source_name if identity < 100 else f"Control {identity} {source_name}"
    return View(identity, name, xyz(eye), xyz(aim), 52)

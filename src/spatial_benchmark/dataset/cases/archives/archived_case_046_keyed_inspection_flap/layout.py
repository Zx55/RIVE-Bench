"""Resolve the window frame from distinct square and circular hinge keys."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

CASE_ID = "keyed_inspection_flap"
TITLE = "The inspection flap and four shelf patches"
QUERY = "entire_painted_patch_under_keyed_flap_window"
QUESTION = (
    "With its gold stripe facing up, place the flap so its square and round hinge "
    "marks align with the matching marks on the frame. Which painted patch is "
    "entirely below the window? Choose one."
)
OPTIONS = {letter: f"Patch {letter}" for letter in "ABCD"}
NAMES = ("Detached face-up flap", "Workbench frame", "Service spare")
SOURCE = (1, 2)
CONTROL_ROLES = {11: (1, "omit_flap"), 12: (2, "twin")}
PINS = ((-300, -160), (300, -160))
RECT = (160, 330, -20, 120)
PATCHES = (
    (215, 279, 18, 82),
    (-348, -272, -127, -53),
    (-276, -214, -83, -17),
    (-94, -17, 63, 139),
)
GRID_MM = 100


def facing_rectangle(rectangle: list[int], turn: bool) -> list[int]:
    left, right, bottom, top = rectangle
    return [-right, -left, -top, -bottom] if turn else rectangle


def state(name: str) -> Record:
    raw = [231, 393, 22, 162] if name == "omit_flap" else list(RECT)
    turn = name != "twin"
    window = facing_rectangle(raw, turn)
    answer = "".join(
        letter
        for letter, patch in zip("ABCD", PATCHES, strict=True)
        if window[0] <= patch[0]
        and patch[1] <= window[1]
        and window[2] <= patch[2]
        and patch[3] <= window[3]
    )
    if len(answer) != 1:
        raise ValueError(f"Expected one full patch under the window in {name}.")
    return {
        "flap_window": raw,
        "frame_window": window,
        "turn": turn,
        "patches": [list(p) for p in PATCHES],
        "answer": answer,
    }


def geometry() -> Record:
    return {"states": {name: state(name) for name in ("base", "twin", "omit_flap")}}


def role_for(variant: str, number: int) -> tuple[int, str]:
    return CONTROL_ROLES.get(number, (number, variant))


def view(number: int) -> View:
    role, _ = role_for("base", number)
    suffix = " control" if number in CONTROL_ROLES else ""
    return View(number, NAMES[role - 1] + suffix, (0, 0, 13), (0, 0, 0), 50)

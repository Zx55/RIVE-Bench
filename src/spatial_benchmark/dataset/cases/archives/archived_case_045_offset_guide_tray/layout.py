"""The keyed grip envelope and the partition's point witnesses."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

CASE_ID = "offset_guide_tray"
TITLE = "Keyed guide tray and the knotted partition"
QUERY = "knots_crossed_by_moving_tray_grip"
QUESTION = (
    "Seat the tray on the rails with its brass key in the notch and its black handgrip upright. "
    "Slide it through the partition without turning. Which marked knot centers would the handgrip "
    "pass through? Select all that apply. One or more may be correct."
)
OPTIONS = {letter: f"Knot {letter}" for letter in "ABCD"}
NAMES = (
    "Tray underside",
    "Grip side gauge",
    "Partition and knotted markers",
    "Service tray spare",
)
SOURCE = (1, 2, 3)
CONTROL_ROLES = {11: (1, "omit_key"), 12: (2, "twin"), 13: (3, "omit_knots")}
GRID_MM = 100


def state(name: str) -> Record:
    offset = -80 if name == "omit_key" else 160
    height = [96, 169] if name == "twin" else [170, 240]
    knobs = [[-95, 210], [135, 213], [135, 114], [260, 205]]
    if name == "omit_knots":
        knobs[1][0], knobs[3][0] = 260, 135
    grip = [-100 + offset + 50, -100 + offset + 110, *height]
    answer = "".join(
        letter
        for letter, (x, z) in zip("ABCD", knobs, strict=True)
        if grip[0] <= x <= grip[1] and grip[2] <= z <= grip[3]
    )
    if len(answer) != 1:
        raise ValueError("Each tested tray version must retain one contact.")
    return {
        "offset": offset,
        "height": height,
        "knots": knobs,
        "rect": grip,
        "answer": answer,
    }


def geometry() -> Record:
    return {
        "states": {
            name: state(name) for name in ("base", "twin", "omit_key", "omit_knots")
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

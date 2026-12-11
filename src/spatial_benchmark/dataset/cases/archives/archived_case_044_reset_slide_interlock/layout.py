"""A front cam selects a bank, then one rail clears the seated cover tabs."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

CASE_ID = "reset_slide_interlock"
TITLE = "Resetting the press cover interlock"
QUERY = "covers_that_can_lift_after_reset_actuation"
QUESTION = (
    "Push the reset slide to its last stop and hold it there. Which marked covers can then "
    "be lifted straight out? Select all that apply. One or more may be correct."
)
OPTIONS = {letter: f"Cover {letter}" for letter in "ABCD"}
NAMES = (
    "Front cam and followers",
    "Exposed selector rocker",
    "Unactuated bank guides",
    "Seated covers and claws",
    "Service spare latch",
)
SOURCE = (1, 2, 3, 4)
CONTROL_ROLES = {
    11: (1, "twin"),
    12: (2, "omit_polarity"),
    13: (3, "omit_throw"),
    14: (4, "omit_tabs"),
}
GRID_MM = 100
CLAW_CLEARANCE = 31


def state(name: str) -> Record:
    high = name != "twin"
    reversed_link = name == "omit_polarity"
    upper_rail = 20 if name == "omit_throw" else 110
    lower_rail = 110
    covers = [
        [[True, 0], [False, 110]],
        [[True, 80], [False, 0 if name == "omit_tabs" else 100]],
        [[False, 0], [True, 170]],
        [[True, 20], [True, -12]],
    ]
    selected_upper = high != reversed_link
    answer = "".join(
        letter
        for letter, tabs in zip("ABCD", covers, strict=True)
        if all(
            abs(
                offset
                + (upper_rail if upper_bank else lower_rail)
                * int(upper_bank == selected_upper)
            )
            > CLAW_CLEARANCE
            for upper_bank, offset in tabs
        )
    )
    return {
        "high": high,
        "reversed": reversed_link,
        "upper_throw": upper_rail,
        "lower_throw": lower_rail,
        "covers": covers,
        "answer": answer,
    }


def geometry() -> Record:
    return {
        "states": {
            name: state(name)
            for name in ("base", "twin", "omit_polarity", "omit_throw", "omit_tabs")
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

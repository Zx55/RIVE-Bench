"""Adjust a rigid guard through two measured screw settings and three supports."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

CASE_ID = "three_seat_guard"
TITLE = "Moving crates under a reset guard"
QUERY = "crate_sweep_below_adjusted_three_support_guard"
QUESTION = (
    "Turn each adjuster one marked step along its arrow. A rightward arrow uses the "
    "module's I-to-II travel and a leftward arrow reverses it. The guard stays on its "
    "three supports. Each crate stays level on its guided carrier. Which crates "
    "clear the guard all the way from entry to stop? Test them separately. "
    "Select all that apply."
)
OPTIONS = {letter: f"Crate {letter}" for letter in "ABCD"}
NAMES = (
    "Threaded cylinders",
    "Fitted adjusters",
    "Idle support survey",
    "Crate guides",
    "Crate tops",
    "Keyed carrier guide profiles",
    "Old replacement adjuster",
)
SOURCE = (1, 2, 3, 4, 5, 6)
CONTROL_ROLES = {
    11: (1, "omit_modules"),
    12: (2, "omit_mount"),
    13: (3, "omit_support"),
    14: (4, "omit_lanes"),
    15: (5, "omit_heights"),
    16: (6, "twin"),
}
GRID_MM = 100
RUN_X = 500
FRONT_Y = 400
GUIDE_BREAKS = (260, 350, 455)
GUIDE_SEAT = 40


def state(name: str) -> Record:
    threads = [70 if name == "omit_modules" else -90, 55]
    rotations = [-1 if name == "omit_mount" else 1, 1]
    initial = [570 if name == "omit_support" else 390, 465]
    rear = 550
    lanes = [[55, 45], [65, 170], [230, 50], [220, 275]]
    if name == "omit_lanes":
        lanes[1][1] = 365
    heights = [245, 460, 450, 450]
    if name == "omit_heights":
        heights[2] = 325
    return {
        "threads": threads,
        "rotations": rotations,
        "initial": initial,
        "rear": rear,
        "lanes": lanes,
        "heights": heights,
        "guide_seat": GUIDE_SEAT,
        "guide_profiles": [[40, 30], [95, 170]]
        if name == "twin"
        else [[40, 170], [95, 30]],
    }


def geometry() -> Record:
    return {
        "states": {
            name: state(name)
            for name in (
                "base",
                "twin",
                "omit_modules",
                "omit_mount",
                "omit_support",
                "omit_lanes",
                "omit_heights",
            )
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

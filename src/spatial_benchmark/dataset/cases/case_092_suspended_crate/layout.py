"""Exact planar suspension geometry and candidate peg wells."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

CASE_ID = "suspended_crate"
TITLE = "Planar sling rig and peg clearance"
QUERY = "suspended_crate_pegs_above_rail"
QUESTION = (
    "Hang the crate from its matching slings in the guide plane. Keep the hook at the gold "
    "mark's height, directly above the balance point for the fitted trim cartridge. "
    "Which peg tips are above the grey rail? Select all that apply."
)
OPTIONS = {letter: f"Peg {letter}" for letter in "ABCD"}
NAMES = (
    "Laid-out slings",
    "Fitted crate eyes and pegs",
    "Marked balance point",
    "Guide and rail",
    "Unmatched spare sling",
    "Fitted trim cartridge",
)
SOURCE = (1, 2, 3, 4, 6)
CONTROL_ROLES = {
    11: (1, "omit_sling"),
    12: (2, "omit_tip"),
    13: (3, "omit_mass"),
    14: (4, "omit_wall"),
    15: (6, "twin"),
}
GRID_MM = 100
CALIBRATION_MM = 500
EYES = ((-300, 0), (300, 0))
BASE_TIPS = ((300, -150), (-300, -75), (100, -200), (-100, 80))


def measures(
    apex: tuple[int, int], balance: tuple[int, int], tip: tuple[int, int], drop: int
) -> tuple[int, int]:
    x, y = (a - b for a, b in zip(apex, balance, strict=True))
    dot = x * (tip[0] - apex[0]) + y * (tip[1] - apex[1])
    norm = x * x + y * y
    return dot, drop * drop * norm - dot * dot


def state(variant: str) -> Record:
    apex = (-200, 410) if variant == "omit_sling" else (-200, 500)
    balance_round = (85 if variant == "omit_mass" else -125, -100)
    balance_square = (125, -100)
    fitted = "square" if variant == "twin" else "round"
    balance = balance_square if fitted == "square" else balance_round
    drop = 610 if variant == "omit_wall" else 510
    tips = (
        (BASE_TIPS[0], (-300, 35), *BASE_TIPS[2:])
        if variant == "omit_tip"
        else BASE_TIPS
    )
    results = [measures(apex, balance, tip, drop) for tip in tips]
    answer = "".join(
        letter
        for letter, (dot, margin) in zip("ABCD", results, strict=True)
        if dot >= 0 or margin > 0
    )
    return {
        "apex": list(apex),
        "balance": list(balance),
        "candidate_balance": {
            "round": list(balance_round),
            "square": list(balance_square),
        },
        "fitted_trim": fitted,
        "drop": drop,
        "tips": [list(tip) for tip in tips],
        "eyes": [list(p) for p in EYES],
        "sling_sq": [(apex[0] - x) ** 2 + (apex[1] - y) ** 2 for x, y in EYES],
        "answer": answer,
    }


def geometry() -> Record:
    names = ("base", "twin", "omit_sling", "omit_tip", "omit_mass", "omit_wall")
    return {"states": {name: state(name) for name in names}}


def role_for(variant: str, number: int) -> tuple[int, str]:
    return CONTROL_ROLES.get(number, (number, variant))


def view(number: int) -> View:
    role, _ = role_for("base", number)
    suffix = " control" if number in CONTROL_ROLES else ""
    return View(number, NAMES[role - 1] + suffix, (0, 0, 13), (0, 0, 0), 50)

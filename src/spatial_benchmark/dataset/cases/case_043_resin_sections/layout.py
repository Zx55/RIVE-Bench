"""The resin press, its inspection ports and fixed camera roles."""

from fractions import Fraction
from pathlib import Path
import json

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

CASE_ID = "resin_sections"
TITLE = "Resin billet sections"
QUERY = "resin_section_blue_span"
QUESTION = (
    "The resin block fills its jacket. The ports show the resin behind them. "
    "The blue middle layer meets the other two colors along flat seams. "
    "Make a level cut at the tip of the brass pointer and project the four outlined rectangles "
    "straight down onto the cut face. Inside which rectangles would a continuous blue region "
    "reach both short sides? Select all that apply. One or more may be correct."
)
OPTIONS = dict(zip("ABCD", (f"Rectangle {label}" for label in "ABCD"), strict=True))
CORE = (1, 2, 3, 4, 5)
UNIT = 0.02
ZERO = 0.10
CONTROLS = {102: "square", 103: "diamond", 104: "height", 105: "rotate"}
ADDITIONAL_CONTROLS = {
    (idx + 1) * 10 + role + 100: (role, name)
    for idx, name in enumerate(CONTROLS.values())
    for role in CORE
    if name != CONTROLS.get(role + 100)
}
CAMERAS = {
    1: ((-36, 6.7, 8.45), (0, 6.7, 8.45), 0.325, (90, 0, -90)),
    2: ((48, 5.3, 8.45), (12, 5.3, 8.45), 0.325, (90, 0, 90)),
    3: ((5.3, 48, 8.45), (5.3, 12, 8.45), 0.325, (90, 0, 180)),
    4: ((6, -36, 8.45), (6, 0, 8.45), 0.325, (90, 0, 0)),
    5: ((6, 6, 45), (6, 6, 16), 0.355, (0, 0, 0)),
}
P = tuple[float, float, float]


def xyz(p: P) -> P:
    return (p[0] * UNIT, p[1] * UNIT, ZERO + p[2] * UNIT)


def frac(num: int | float) -> Fraction:
    return Fraction(num).limit_denominator(1000000)


def add_plane(
    plane: list[float], dx: Fraction, dy: Fraction, a: Fraction
) -> list[float]:
    return [
        float(frac(plane[0]) + a),
        float(frac(plane[1]) + dx),
        float(frac(plane[2]) + dy),
    ]


def geometry() -> Record:
    base = json.loads(Path(__file__).with_name("layout.json").read_text())
    lower, upper = base["lower_plane"], base["upper_plane"]
    # Interventions solve for a new plane through two unchanged witness columns.
    twin_upper = add_plane(upper, Fraction(-5, 24), Fraction(-5, 24), Fraction(65, 24))
    square_lower = add_plane(
        lower, Fraction(-7, 48), Fraction(7, 528), Fraction(-7, 528)
    )
    diamond_lower = add_plane(lower, Fraction(0), Fraction(-9, 44), Fraction(9, 44))
    states = {
        "base": {
            "lower": lower,
            "upper": upper,
            "height": base["cut_z"],
            "rotate": False,
        },
        "twin": {
            "lower": lower,
            "upper": twin_upper,
            "height": base["cut_z"],
            "rotate": False,
        },
        "square": {
            "lower": square_lower,
            "upper": upper,
            "height": base["cut_z"],
            "rotate": False,
        },
        "diamond": {
            "lower": diamond_lower,
            "upper": upper,
            "height": base["cut_z"],
            "rotate": False,
        },
        "height": {"lower": lower, "upper": upper, "height": 10, "rotate": False},
        "rotate": {
            "lower": lower,
            "upper": upper,
            "height": base["cut_z"],
            "rotate": True,
        },
    }
    states["twin"]["round_holes"] = [2.31, 2.77, 7.85, 8.31]
    return base | {"states": states}


def view(identifier: int) -> View:
    role, _ = state_for("base", identifier)
    eye, target, _, _ = CAMERAS[role]
    names = (
        "Round port face",
        "Square port face",
        "Diamond port face",
        "Cut datum face",
        "Scribed plan plate",
    )
    name = names[role - 1]
    return View(
        identifier,
        name if identifier < 100 else f"Control {identifier} {name}",
        xyz(eye),
        xyz(target),
        50,
    )


def state_for(variant: str, identifier: int) -> tuple[int, str]:
    if identifier < 100:
        return identifier, variant
    if identifier in CONTROLS:
        return identifier - 100, CONTROLS[identifier]
    return ADDITIONAL_CONTROLS[identifier]


def outline(raw: list[float], rotated: bool) -> list[float]:
    x0, x1, y0, y1 = raw
    return [12 - x1, 12 - x0, 12 - y1, 12 - y0] if rotated else raw

"""A sight pin, one fixed guide slit and a separately surveyed socket rail."""

from fractions import Fraction as Q
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

CASE_ID = "inspection_guide_line"
TITLE = "Sight pin and guide slit"
QUERY = "which_socket_is_closest_to_the_extrapolated_sightline"
QUESTION = (
    "Extend a straight line from the center of the red pin through the center of the turquoise slit. "
    "Which socket center is closest to where the line reaches the far rail? Choose one."
)
OPTIONS = {k: f"Socket {k}" for k in "ABCD"}
CORE = (1, 2)
VIEWS = (*CORE, 3)
K = 0.72
CONTROLS = {"21": "twin", "32": "other_rail"}
ROLES = {
    1: "Red sight pin and mounted slit",
    2: "Fixed far socket row",
    3: "Spare brass guide",
}


def answer(w: Record) -> str:
    px, py = [Q(str(v)) for v in w["pin"]]
    gx, gy = [Q(str(v)) for v in w["guide"]]
    predicted = py + (Q(str(w["rail"])) - px) * (gy - py) / (gx - px)
    return "ABCD"[
        min(enumerate(w["sockets"]), key=lambda item: abs(Q(str(item[1])) - predicted))[
            0
        ]
    ]


def geometry() -> Record:
    base = {
        "pin": [0.9, 0.85],
        "guide": [2.1, 0.50],
        "rail": 5.5,
        "sockets": [-1.5, -0.5, 0.5, 1.5],
    }
    worlds = {
        "base": base,
        "twin": base | {"guide": [2.1, 0.76]},
        "other_rail": base | {"sockets": [-1.5, 1.5, 0.5, -0.5]},
    }
    return {"worlds": worlds, "core": list(CORE), "controls": CONTROLS}


def view(index: int) -> View:
    return View(
        index,
        ROLES[index] if index < 10 else f"Alternate guide {index}",
        (3, 0, 15),
        (3, 0, 0),
        55,
        f"{index:02}",
    )

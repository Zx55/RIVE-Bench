"""Metric authored world for the moving light and round shadow finial."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

CASE_ID = "moving_light_survey"
TITLE = "Moving-light survey"
QUERY = "which_floor_sockets_are_closer_than_the_striped_socket"
QUESTION = (
    "The photos show a round finial's shadow at two lamp stops. "
    "The empty floor survey uses the same square grid. "
    "Which marked sockets are closer than the striped socket to the point directly beneath "
    "the finial's center? Select all that apply. One or more may be correct."
)
OPTIONS = {letter: f"Socket {letter}" for letter in "ABCD"}
CORE = (1, 2, 3, 4)
VIEWS = (*CORE, 5)
PLAN_SCALE = 0.55
SOCKETS = [(4, 2), (5, -1), (8, -0.5), (9.5, 1.5), (6, 4)]
LAMP_Y = (-3, 3)
RECEIVER_X = 12
FINIALS = {
    "base": (6, 1),
    "twin": (9, 0),
    "omit_rust": (9, 3),
    "omit_floor": (6, 1),
    "omit_rail": (6, 1.5),
}
MOVED_SOCKETS = [(1, 2), (6, 0), (8, -0.5), (9.5, 1.5), (6, 4)]
VIEW_ROLES = {
    1: "Lamp-rail survey",
    2: "Teal stop's receiver",
    3: "Rust stop's receiver",
    4: "Registered floor sockets",
    5: "Spare square finial mount",
}
CONTROLS = {
    "21": "omit_rail",
    "32": "twin",
    "43": "omit_rust",
    "54": "omit_floor",
}


def answer(world: Record) -> str:
    x, y = world["finial"]
    options = world["sockets"]
    reference = sum((a - b) ** 2 for a, b in zip((x, y), options[-1], strict=True))
    return "".join(
        k
        for k, (u, v) in zip("ABCD", options, strict=False)
        if (x - u) ** 2 + (y - v) ** 2 < reference
    )


def geometry() -> Record:
    worlds = {
        name: {
            "finial": list(finial),
            "lamp_y": [-2, 4] if name == "omit_rail" else list(LAMP_Y),
            "sockets": [
                list(p) for p in (MOVED_SOCKETS if name == "omit_floor" else SOCKETS)
            ],
        }
        for name, finial in FINIALS.items()
    }
    return {"worlds": worlds, "core": list(CORE), "controls": CONTROLS}


def view(number: int) -> View:
    role = number % 10
    return View(
        number,
        VIEW_ROLES[role] if number < 10 else f"Changed source {number}",
        (3.3, 0, 18),
        (3.3, 0, 0),
        55,
        f"{number:02}",
    )

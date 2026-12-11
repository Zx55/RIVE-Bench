"""Metric camera charts and rigid translated gantry states in millimeters."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

LETTERS = ("A", "B", "C", "D")
SOCKETS = dict(
    zip(LETTERS, ((3350, 420), (3860, 430), (4730, 415), (4540, 720)), strict=True)
)
LANDMARKS = (3150, 5250)
ARM_Y = (415, 835)
RAIL_Z = (2820, 2540)
HEAD_Z = 1540
STOP_TRAVEL = (950, 5110)
LEAD_ORIGIN = (3210, -1070)
SOURCE = (1, 2, 3, 4)
WIDTH = 1260
FRAME = {
    1: ((3.125, -8.0, 2.112), (3.125, 0.0, 2.112), 4.90, 535),
    2: ((3.125, -8.0, 2.112), (3.125, 0.0, 2.112), 4.90, 535),
    3: ((3.125, -8.0, 2.562), (3.125, 0.0, 2.562), 4.90, 305),
    4: ((4.33, -0.56, 8.0), (4.33, -0.56, 0.0), 3.45, 730),
}
BASE_STOPS = ((1300, 3000), (2100, 3290), (3800, 4280))
CONTROLS = ("omit_1", "omit_2", "omit_3", "omit_4")
CAPTURES = {i: ("base", i) for i in SOURCE} | {
    10 * n + view: (name, view) for n, name in enumerate(CONTROLS, 1) for view in SOURCE
}


def world(
    stops: tuple[tuple[int, int], ...], owner: int, offset: int, lead: int
) -> Record:
    return {
        "stops": [list(pair) for pair in stops],
        "owner": owner,
        "offset": offset,
        "lead": lead,
    }


def head(state: Record, phase: int) -> int:
    return state["stops"][phase][state["owner"]] + state["offset"]


def squared_ranges(state: Record) -> dict[str, int]:
    x = head(state, 2)
    return {letter: (x - sx) ** 2 + depth**2 for letter, (sx, depth) in SOCKETS.items()}


def result(state: Record) -> str:
    return "".join(
        letter
        for letter, squared in squared_ranges(state).items()
        if squared <= state["lead"] ** 2
    )


def states() -> dict[str, dict[str, Record]]:
    base = world(BASE_STOPS, 0, 770, 575)
    long = world(BASE_STOPS, 0, 770, 1000)
    return {
        "base": {
            "base": base,
            "omit_1": world(BASE_STOPS, 1, -420, 575),
            "omit_2": world(BASE_STOPS, 1, -930, 575),
            "omit_3": world((*BASE_STOPS[:2], (3090, 4280)), 0, 770, 575),
            "omit_4": long,
        },
        "twin": {"base": long},
    }


def feasible(state: Record) -> bool:
    return (
        state["owner"] in (0, 1)
        and abs(state["offset"]) <= 1010
        and 0 < state["lead"] <= 1010
        and all(
            STOP_TRAVEL[0] <= a
            and a + 270 < b <= STOP_TRAVEL[1]
            and 1000 <= head(state, i) <= 5250
            for i, (a, b) in enumerate(state["stops"])
        )
    )


def geometry() -> Record:
    return {
        "view_roles": {str(i): list(row) for i, row in CAPTURES.items()},
        "states": states(),
        "sockets_mm": {letter: list(xy) for letter, xy in SOCKETS.items()},
        "head_height_mm": HEAD_Z,
        "rail_heights_mm": list(RAIL_Z),
        "arm_channels_depth_mm": list(ARM_Y),
        "anchor_x_mm": list(LANDMARKS),
        "lead_rest_mm": list(LEAD_ORIGIN),
        "frame_width_px": WIDTH,
        "camera_frames": {
            str(i): [list(eye), list(look), width, height]
            for i, (eye, look, width, height) in FRAME.items()
        },
        "region_graph": {"regions": ["gallery_service_bay"], "interfaces": []},
    }


def camera(view: int) -> View:
    _, role = CAPTURES[view]
    eye, look, _, _ = FRAME[role]
    return View(view, f"Gantry view {view:02}", eye, look, 45)

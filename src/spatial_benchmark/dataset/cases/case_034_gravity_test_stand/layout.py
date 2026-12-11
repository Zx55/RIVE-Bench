"""The four isolated controls and the shared metric gravity-stand layout."""

from __future__ import annotations

import json
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record

Point = tuple[float, float, float]
State = dict[str, int | float]

GEOMETRY = json.loads(Path(__file__).with_name("geometry.json").read_text())
FRAME = GEOMETRY["frame"]
PREP_X = -3.65
STATES = {
    "base": GEOMETRY["nominal"],
    **{
        f"omit{number}": GEOMETRY["nominal"] | alteration
        for number, alteration in GEOMETRY["omissions"].items()
    },
}
STATES["twin"] = STATES["omit3"]
CONTROLS = {
    4 * control + photograph: (f"omit{control}", photograph)
    for control in (1, 2, 4)
    for photograph in range(1, 5)
}
PROFILE_HEIGHT = 720
PROFILE_WIDTH = 1280


def turn(point: Point, quarters: int) -> Point:
    x, y, z = point
    for _ in range(quarters % 4):
        x, y = -y, x
    return x, y, z


def deck_z(x: float, direction: int) -> float:
    return FRAME["deck_mid_height"] - direction * x / FRAME["deck_end"] * (
        FRAME["deck_end_height_difference"] / 2
    )


def tip_key(x: float, y: float) -> str:
    return ("far" if y > 0 else "near") + "_" + ("right" if x > 0 else "left")


def cups(state: State) -> dict[str, str]:
    rotation = int(state["collector_quarter_turns"])
    return {
        tip_key(*turn((x, y, 0), rotation)[:2]): GEOMETRY["base_cup_labels"][key]
        for key, (x, y) in FRAME["tip_centers"].items()
    }


def disposition(state: State) -> Record:
    x, y, _ = turn(
        (state["sleeve_u"], state["sleeve_v"], 0),
        int(state["feeder_quarter_turns"]),
    )
    direction = int(state["low_end_sign"])
    tip = tip_key(direction, y)
    return {"drop_xy_m": [x, y], "tip": tip, "answer": cups(state)[tip]}


def geometry() -> Record:
    return GEOMETRY


def framing(photograph: int) -> tuple[int, int]:
    frame = GEOMETRY["cameras"][photograph - 1]
    crop = frame.get("crop_x0_y0_x1_y1", (0, 0, PROFILE_WIDTH, PROFILE_HEIGHT))
    return crop[1], crop[3]

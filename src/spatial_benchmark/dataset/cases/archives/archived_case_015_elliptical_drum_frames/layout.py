"""Registered ellipse widths and keyed receiving collars."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

CASE_ID = "elliptical_drum_frames"
TITLE = "Oval drum and keyed frames"
QUERY = "which_keyed_frames_pass_the_whole_oval_without_rotating"
QUESTION = (
    "Lift the elliptical drum vertically through each frame, with their centers aligned. "
    "Keep the drum and the frame at their shown orientations. "
    "In Image 1, each rail points along the width measured in its matching profile. "
    "The rails and installation keys lie exactly along grid axes or diagonals. "
    "Grid squares and ruler ticks share a unit. The installation keys follow the sides shown horizontal in Image 5. "
    "Which frames clear the whole drum? Select all that apply. One or more may be correct."
)
OPTIONS = {k: f"Frame {k}" for k in "ABCD"}
CORE = (1, 2, 3, 4, 5, 6)
VIEWS = (*CORE, 7)
K = 0.47
ROLES = {
    1: "Survey bay directions",
    2: "Blue width photograph",
    3: "Rust width photograph",
    4: "Teal diagonal photograph",
    5: "Stored collars",
    6: "Installed alignment keys",
    7: "Spare shell",
}
CONTROLS = {
    "22": "width_x",
    "33": "width_y",
    "44": "twin",
    "55": "frame",
    "66": "angle",
    "71": "order",
}
CENTERS = [(-3.4, -3.75), (3.4, -3.75), (-3.4, 3.75), (3.4, 3.75)]
FRAMES = [[2.39, 2.35], [2.90, 2.32], [2.70, 1.90], [2.12, 3.30]]


def answer(w: Record) -> str:
    x, y, plus = w["measures"]
    minus = x + y - plus
    return "".join(
        k
        for k, (a, b), s in zip("ABCD", w["frames"], w["axes"], strict=True)
        if all(
            p * p > h
            for p, h in zip(
                (a, b),
                (x, y) if s == 0 else (plus, minus) if s > 0 else (minus, plus),
                strict=True,
            )
        )
    )


def geometry() -> Record:
    x, y, p = 7.3125, 3.9375, 8.547836
    base = {
        "measures": [x, y, p],
        "frames": FRAMES,
        "axes": [0, 0, 1, -1],
        "station_order": [0, 1, 2],
    }
    worlds = {
        "base": base,
        "twin": base | {"measures": [x, y, x + y - p]},
        "width_x": base | {"measures": [5.42, y, p]},
        "width_y": base | {"measures": [x, 6.0, p]},
        "frame": base | {"frames": [[2.84, 2.35], *FRAMES[1:]]},
        "angle": base | {"axes": [0, 0, 1, 1]},
        "order": base | {"station_order": [0, 2, 1], "measures": [x, p, y]},
    }
    return {"worlds": worlds, "core": list(CORE), "controls": CONTROLS}


def view(index: int) -> View:
    return View(
        index,
        ROLES[index] if index < 10 else f"Alternative observational shot {index}",
        (0, 0, 15),
        (0, 0, 0),
        55,
        f"{index:02}",
    )

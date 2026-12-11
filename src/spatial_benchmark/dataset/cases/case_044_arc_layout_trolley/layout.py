"""Fixed trolley geometry, floor registration, and controlled camera roles."""

from copy import deepcopy
from json import loads
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

CASE_ID = "arc_layout_trolley"
QUERY = "rolling_trolley_initial_gap_decrease"
TITLE = "Arc-layout trolley"
QUESTION = (
    "The two large wheels have fixed axles and roll without sideways slip. "
    "The small ball supports can roll in any direction. From the pictured position, "
    "start rolling the trolley so the center of the brass handle gets closer to the "
    "green floor strip. Which lettered pins initially get closer to their matching "
    "floor discs, comparing centers in plan view? Select all that apply. One or more may be correct."
)
OPTIONS = {letter: f"Pin {letter}" for letter in "ABCD"}
CORE = (1, 2, 3, 4)
STATES = {"base": "base", "twin": "omit_2"}
DATA = loads(Path(__file__).with_name("layout.json").read_text())
ANCHOR_OFFSET = (-0.042, -0.072)
STUDS = (
    (-2, -1, "bronze"),
    (-1, -2, "zinc"),
    (1, 2, "bronze"),
    (2, 2, "zinc"),
)
CAMERAS = {
    1: ((-1.76, -0.03, 0.535), (-0.83, -0.79, 0.228), 40.9, None, 0),
    2: ((-1.35, -0.285, 7.5), (-1.35, -0.285, 0), 50, 4.14, 0),
    3: ((1.70, 1.74, 0.555), (0.70, 1.00, 0.225), 39.1, None, 0),
    4: ((1.33, 0.18, 7.5), (1.33, 0.18, 0), 50, 4.14, 180),
}


def geometry() -> Record:
    settings = {
        k: v
        for k, v in DATA.items()
        if k not in ("cameras", "provisional_bounds", "omissions")
    }
    worlds = {"base": {key: settings[key] for key in ("wheels", "pairs")}}
    for role in CORE:
        name = f"omit_{role}"
        rival = deepcopy(worlds["base"])
        edit = DATA["omissions"][f"{role:02d}"]
        if "wheel" in edit:
            rival["wheels"][edit["wheel"]]["slope"] = edit["slope"]
        else:
            rival["pairs"][edit["disc"]]["disc"] = edit["position"]
        worlds[name] = rival

    return {
        **{
            key: value
            for key, value in settings.items()
            if key not in ("wheels", "pairs")
        },
        "floor_anchor_offset": list(ANCHOR_OFFSET),
        "floor_studs": [list(row) for row in STUDS],
        "worlds": worlds,
    }


def state_for(variant: str, view_id: int) -> tuple[int, str]:
    if view_id < 100:
        return view_id, STATES[variant]
    return view_id % 10, f"omit_{(view_id - 100) // 10}"


def view(index: int) -> View:
    role, state = state_for("base", index)
    eye, aim, lens, *_ = CAMERAS[role]
    return View(index, f"Trolley photograph {role} {state}", eye, aim, lens)


def private_views() -> tuple[View, ...]:
    return tuple(view(100 + 10 * omit + role) for omit in (1, 3, 4) for role in CORE)

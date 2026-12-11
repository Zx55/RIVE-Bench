"""Case snapshot and native source camera ordering."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

from .geometry import layout, rival
from .model import QUESTION as QUESTION

CASE_ID = "mooring_pull"
QUERY = "two_positive_horizontal_anchor_tensions"
TITLE = "Mooring pull"
OPTIONS = {name: f"Cleat pair {name}" for name in "ABCD"}
CORE = (1, 2, 3, 4)
STATES = {"base": "base", "twin": "omit_3"}


def geometry() -> Record:
    base = layout()
    return {
        "worlds": {"base": base, **{f"omit_{n}": rival(base, f"{n:02}") for n in CORE}},
        "floor_pitch_m": 0.65,
        "floor_index_zero_xy_m": [-0.275, -0.195],
    }


def state_for(variant: str, index: int) -> tuple[int, str]:
    if index < 100:
        return index, STATES[variant]
    return index % 10, f"omit_{(index - 100) // 10}"


def view(index: int) -> View:
    role, state = state_for("base", index)
    cam = layout()["cameras"][f"{role:02}"]
    return View(
        index,
        f"Quay photograph {role} {state}",
        tuple(cam["eye"]),
        tuple(cam["aim"]),
        36 / cam["focal_width"],
    )


def private_views() -> tuple[View, ...]:
    return tuple(
        view(100 + 10 * omitted + role) for omitted in (1, 2, 4) for role in CORE
    )

"""Scene state, inspection camera roles and omission variants."""

from spatial_benchmark.dataset.case import View

from .geometry import LAYOUT, ROLES, Record, state

CASE_ID = "tide_mark_trough"
TITLE = "Tide-mark trough"
QUERY = "old_gravity_trough_drop"
CORE = (1, 2, 3, 4, 5)
RELEASE = CORE
WORLD_NAMES = ("base", "omit_1", "omit_2", "omit_3", "omit_4", "omit_5")
TWIN = "omit_5"
BORED_RING_RADIUS = 0.0235
RING_RADIUS = 0.041
RING_THICKNESS = 0.017
POST_RADIUS = 0.014
ARM_RADIUS = 0.012
LINER_CORNERS = {
    "lower_left": (-0.743, 0.049),
    "lower_right": (0.743, 0.049),
    "upper_left": (-0.743, 1.030),
    "upper_right": (0.743, 1.030),
}
POST_STATIONS = {"A": -0.715, "B": -0.317, "C": 0.081, "D": 0.480}
PALETTE_PATCH = {
    "A": (0.43, 0.19, 0.078),
    "B": (0.18, 0.28, 0.10),
    "C": (0.075, 0.21, 0.32),
    "D": (0.25, 0.14, 0.31),
}


def layout() -> Record:
    return LAYOUT | {"worlds": {name: state(name) for name in WORLD_NAMES}}


def role_state(variant: str, view_id: int) -> tuple[int, str]:
    if view_id in CORE:
        return view_id, "base" if variant == "base" else TWIN
    world, role = divmod(view_id, 10)
    return role, WORLD_NAMES[world]


def view(identifier: int) -> View:
    role, state_name = role_state("base", identifier)
    name = ROLES[role - 1]
    if identifier not in CORE:
        name = state_name + "_" + name
    return View(identifier, name, (0.0, 0.0, 6.0), (0.0, 0.0, 0.0), 50.0)


def private_views() -> tuple[View, ...]:
    return tuple(view(world * 10 + role) for world in range(1, 5) for role in CORE)

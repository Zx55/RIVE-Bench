"""Finite geometry roles and local capture-state bindings."""

from spatial_benchmark.dataset.case import View

from .geometry import LAYOUT, ROLES, Record, scene

CASE_ID = "screw_lift_tabs"
TITLE = "Screw-lift tabs"
QUERY = "helical_swept_tab_contact"
CORE = (1, 2, 3, 4, 5)
WORLD_NAMES = ("base", "omit_1", "omit_2", "omit_3", "omit_4", "omit_5")
TWIN = "omit_5"
WAX_DOT_LIMITS = (-0.285, 0.215)
HEIGHT_RULE_MARKS = (0.0, 0.15)
NOSE_THICKNESS = 0.023
BODY_THREADED_LENGTH = 0.64
ARM_OUTER_END = 0.467
SUPPORT_RADIUS = 0.566
AXLE_RADIUS = 0.0052


def layout() -> Record:
    return LAYOUT | {"worlds": {key: scene(key) for key in WORLD_NAMES}}


def role_state(variant: str, view_id: int) -> tuple[int, str]:
    if view_id in CORE:
        return (view_id, "base" if variant == "base" else TWIN)
    idx, role = divmod(view_id, 10)
    return role, WORLD_NAMES[idx]


def view(identifier: int) -> View:
    role, key = role_state("base", identifier)
    name = ROLES[role - 1] if identifier in CORE else f"{key}_{ROLES[role - 1]}"
    return View(identifier, name, (0.0, 0.0, 4.0), (0.0, 0.0, 0.0), 50.0)


def private_views() -> tuple[View, ...]:
    return tuple(view(index * 10 + role) for index in range(1, 5) for role in CORE)

"""Finite geometry roles and local capture-state bindings."""

from spatial_benchmark.dataset.case import View

from .geometry import LAYOUT, ROLE_NAMES, Record, world

CASE_ID = "specimen_hood"
TITLE = "Specimen hood"
QUERY = "specimen_hood_clearance"
CORE = (1, 2, 3, 4)
RELEASE = (*CORE, 5)
WORLD_NAMES = ("base", "omit_1", "omit_2", "omit_3", "omit_4")
TWIN = "omit_4"


def layout() -> Record:
    return LAYOUT | {"worlds": {key: world(key) for key in WORLD_NAMES}}


def role_state(variant: str, view_id: int) -> tuple[int, str]:
    if view_id in RELEASE:
        return (view_id, "base" if variant == "base" else TWIN)
    idx, role = divmod(view_id, 10)
    return role, WORLD_NAMES[idx]


def view(identifier: int) -> View:
    role, key = role_state("base", identifier)
    name = (
        ROLE_NAMES[role - 1].lower().replace(" ", "_")
        if identifier in RELEASE
        else f"{key}_{ROLE_NAMES[role - 1].lower().replace(' ', '_')}"
    )
    return View(identifier, name, (0.0, 0.0, 4.0), (0.0, 0.0, 0.0), 50.0)


def private_views() -> tuple[View, ...]:
    return tuple(view(index * 10 + role) for index in range(1, 4) for role in RELEASE)

"""Layout, capture identities, and physical dimensions for the contact die."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

from .geometry import read, world_for

CONFIG = read()
CASE_ID = "contact_die"
QUERY = "noncommuting_die_tip_contacts"
OPTIONS = CONFIG["options"]
QUESTION = CONFIG["question"]
SOURCES = (1, 2, 3, 4, 5, 7)
RELEASE = (1, 2, 3, 6, 4, 5, 7)
UNIT_M = CONFIG["unit_mm"] / 1000
HALF_M = UNIT_M * CONFIG["die_half_width"]
PITCH_M = 2 * HALF_M
BED_Z = 0.88
DATUMS = (((0.54, -0.41), "amber"), ((-0.41, 0.54), "teal"), ((-0.53, -0.53), "cream"))
GATE_CENTER_M = 0.0375
GATE_DEPTH_M = 0.0080
GATE_HEIGHT_M = 0.011
GATE_CLEAR_M = GATE_CENTER_M - GATE_DEPTH_M / 2 - HALF_M
CAMERA_PRESETS = {
    1: ((0.49, -0.57, 1.253), (0, 0, 0.913), 0.151),
    2: ((-0.49, 0.57, 1.253), (0, 0, 0.913), 0.151),
    3: ((0.09, 0.096, 1.73), (0.09, 0.096, BED_Z), 0.360),
    4: ((0.014, 0.011, 1.49), (0.014, 0.011, BED_Z), 0.146),
    5: ((0.51, -0.65, 1.28), (0, 0, 0.915), 0.154),
    6: ((0.29, -0.47, 1.30), (0, 0, 1.14), 0.210),
    7: ((0, 0, 1.47), (0, 0, BED_Z), 0.150),
}


def geometry() -> Record:
    keys = ("routes", "active_route", "copper", "probes", "probe_turn")
    worlds = {}
    for name in ("base", *(f"omit_{i}" for i in SOURCES)):
        record = world_for(CONFIG, None if name == "base" else f"{int(name[-1]):02d}")
        worlds[name] = {key: record[key] for key in keys}
    return {
        "worlds": worlds,
        "units_mm": CONFIG["unit_mm"],
        "pad_radius": CONFIG["pad_radius"],
        "probe_radius": CONFIG["probe_radius"],
        "die_half_width": CONFIG["die_half_width"],
        "gate_center_mm": 37.5,
        "gate_depth_mm": 8,
        "gate_height_mm": 11,
        "members_recessed": True,
    }


def view_role(variant: str, view: int) -> tuple[int, str]:
    if view < 100:
        return view, "base" if variant == "base" else "omit_7"
    return view % 10, f"omit_{(view - 100) // 10}"


def view(index: int) -> View:
    role, _ = view_role("base", index)
    eye, aim, _ = CAMERA_PRESETS[role]
    return View(index, f"Contact die capture {index}", eye, aim, 50)


def private_views(full: bool) -> tuple[View, ...]:
    ids = [
        100 + 10 * omit + role
        for omit in SOURCES
        for role in (range(1, 8) if full else (omit,))
    ]
    return tuple(map(view, ids))

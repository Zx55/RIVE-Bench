"""Metric prism fixture, candidate camera roles, and one-view controls."""

from copy import deepcopy
from json import loads
from pathlib import Path
from typing import Any

from spatial_benchmark.dataset.case import View

Record = dict[str, Any]
Point = tuple[float, float]
CASE_ID = "prism_cradle"
TITLE = "Prism cradle"
QUERY = "refracted_port_support_triangle"
QUESTION = (
    "The same one of the four collimators made the main red spot in both tests. "
    "The wedges shift their spots toward their striped edges by the distance shown in the reference bay. "
    "Which fitted cradles place its center strictly inside the triangle of brass feet "
    "and let its entire circular collar clear the opening? Select all that apply."
)
OPTIONS = {letter: f"Cradle {letter}" for letter in "ABCD"}
CORE = (1, 2, 3, 4, 5, 6, 8)
RELEASE = (*CORE, 7)
PORTS = ("NW", "NE", "SW", "SE")
PHASES = ("amber", "teal")
ROLES = (
    "bank_amber",
    "card_amber",
    "bank_teal",
    "card_teal",
    "cradles_ab",
    "cradles_cd",
    "context",
    "fitted_clearance",
)
WORLD_NAMES = (
    "base",
    "without_bank_amber",
    "without_card_amber",
    "without_bank_teal",
    "without_card_teal",
    "without_cradles_ab",
    "without_cradles_cd",
    "other_clearance_detent",
)
PRIMARY_TWIN = "other_clearance_detent"
BORE_OFFSETS = {"A": -17, "B": 0, "C": 17, "D": 0}
BORE_RADII = {"A": 46, "B": 61, "C": 46, "D": 61}
COLLAR_RADIUS = 28
BASE_LAYOUT = loads(Path(__file__).with_name("layout.json").read_text())
ENTRY_Z = 71.0
BENCH_Z = -10.0
REFERENCE = "REF"
FIDUCIALS = {
    "red": (-99.0, 97.0),
    "black": (98.0, -96.0),
    "brass": (-99.0, -101.0),
    "ivory": (91.0, 99.0),
}
PEG_PAIR = (-82.0, -101.0)
LENS_Z = 49.0
BAFFLE_Z = ENTRY_Z + 49.0
BAFFLE_HALF_THICKNESS = 0.8
BAFFLE_APERTURE_RADIUS = 3.8
PLATE_BOUNDS = (-110.0, -110.0, 207.0, 110.0)
PHASE_ID = {1: "amber", 2: "amber", 3: "teal", 4: "teal", 7: "amber"}
CRADLE_POSES = {
    "A": (-157, -9, 4),
    "B": (156, 15, 162),
    "C": (-154, -2, 99),
    "D": (155, 14, -82),
}


def geometry() -> Record:
    base = deepcopy(BASE_LAYOUT)
    worlds = {}
    for name in WORLD_NAMES:
        node = {
            key: deepcopy(base[key])
            for key in ("active_port", "banks", "foot_triangles")
        }
        if name not in ("base", PRIMARY_TWIN):
            control = base["omission_controls"][name]
            node["active_port"] = control["active_port"]
            for phase, port, direction in control.get("new_wedges", []):
                node["banks"][phase][port] = direction
            if "new_foot" in control:
                option, index, point = control["new_foot"]
                node["foot_triangles"][option][index] = point
        node["clearance_detent"] = -17 if name == PRIMARY_TWIN else 17
        worlds[name] = node
    return base | {
        "worlds": worlds,
        "reference_port": REFERENCE,
        "fiducials": {key: list(point) for key, point in FIDUCIALS.items()},
        "fiducial_pair": list(PEG_PAIR),
        "plate_bounds": list(PLATE_BOUNDS),
        "entry_z_mm": ENTRY_Z,
        "baffle_z_mm": BAFFLE_Z,
        "baffle_aperture_radius_mm": BAFFLE_APERTURE_RADIUS,
        "collimator_lens_z_mm": LENS_Z,
        "bore_offsets_mm": BORE_OFFSETS,
        "bore_radii_mm": BORE_RADII,
        "collar_radius_mm": COLLAR_RADIUS,
    }


def role_state(variant: str, view_id: int) -> tuple[int, str]:
    if view_id in RELEASE:
        return view_id, "base" if variant == "base" else PRIMARY_TWIN
    variant_index, role = divmod(view_id, 10)
    return role, WORLD_NAMES[variant_index]


def view(identifier: int) -> View:
    role, state = role_state("base", identifier)
    return View(
        identifier,
        ROLES[role - 1] if identifier in RELEASE else f"{state}_{ROLES[role - 1]}",
        (0.0, 0.0, 1.0),
        (0.0, 0.0, 0.0),
        50.0,
    )


def private_views() -> tuple[View, ...]:
    # Render all views of all six interventions. The decoded-pixel audit
    # establishes that only the intended view changes under each intervention.
    return tuple(
        view(10 * index + role)
        for index in range(1, len(WORLD_NAMES))
        if WORLD_NAMES[index] != PRIMARY_TWIN
        for role in RELEASE
    )

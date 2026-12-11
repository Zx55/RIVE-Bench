"""Single metric layout and inspection view roles for the calibration cassette."""

from copy import deepcopy
import json
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

CASE_ID = "calibration_cassette"
QUERY = "registered_tomography_gauge_clearance"
SPEC = json.loads(Path(__file__).with_name("layout.json").read_text())
QUESTION = (
    SPEC["question"].removesuffix(" Select all that apply.")
    + " Select all that apply. One or more may be correct."
)
OPTIONS = SPEC["options"]
SOURCES = (1, 2, 3, 4, 5)
RELEASE = (1, 2, 3, 6, 4, 5)
STATES = ("base", *(f"omit_{i}" for i in SOURCES))
CHART_X0 = -0.25
CHART_Z0 = 0.97
UNIT_M = SPEC["unit_mm"] / 1000
SPAN_M = SPEC["extent_units"] * UNIT_M
CHART_CENTER_Z = CHART_Z0 + SPAN_M / 2
ORTHO_WIDTH = 0.76
# Side radiograph supplementary photograph: its directional rail is outside this tight crop.
EXTRA_EYE = (0.88, -1.02, 1.52)
EXTRA_AIM = (0.13, -0.015, 1.34)


def record_for(role: int) -> Record:
    return SPEC["views"][role - 1]


def geometry() -> Record:
    worlds = {"base": deepcopy(SPEC["world"])}
    for key, changes in SPEC["omit_overrides"].items():
        item = deepcopy(SPEC["world"])
        if "balls" in changes:
            item["balls"] = deepcopy(changes["balls"])
        else:
            label, end, point = changes["guide"]
            item["guides"][label][end] = list(point)
        worlds[f"omit_{int(key)}"] = item
    return {
        "worlds": worlds,
        "unit_mm": SPEC["unit_mm"],
        "extent_units": SPEC["extent_units"],
        "ball_radius_units": SPEC["ball_radius_units"],
        "gauge_radius_units": SPEC["gauge_radius_units"],
        "guide_aperture_radius_units": SPEC["guide_aperture_radius_units"],
        "guide_plate_thickness_units": SPEC["guide_plate_thickness_units"],
    }


def capture_key(variant: str, view_id: int) -> tuple[int, str]:
    if view_id >= 100:
        omitted = (view_id // 10) - 10
        return (view_id % 10, f"omit_{omitted}")
    return (view_id, "base" if variant == "base" else "omit_5")


def private_ids(full_controls: bool) -> tuple[int, ...]:
    if full_controls:
        return tuple(
            100 + omit * 10 + role for omit in range(1, 6) for role in (*SOURCES, 6)
        )
    return tuple(100 + omit * 10 + omit for omit in range(1, 6))


def view(view_id: int) -> View:
    role, _ = capture_key("base", view_id)
    name = f"Capture {view_id:03d}"
    if role == 6:
        return View(view_id, name, EXTRA_EYE, EXTRA_AIM, 87)
    p = (0, 0, CHART_CENTER_Z + 0.002)
    return View(view_id, name, (0, -2.15, p[2]), p, 45)

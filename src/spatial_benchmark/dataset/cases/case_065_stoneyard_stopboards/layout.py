"""Shared cameras and full exact evidence worlds for the maintained stoneyard."""

from dataclasses import dataclass
from functools import cache
from math import cos, radians, sin

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

from .geometry import ROLES, audit

CASE_ID = "stoneyard_stopboards"
TITLE = "Stoneyard basin stop-boards"
QUERY = "constant_head_separation_with_one_closed_throat"
STATES = {"base": "base", "twin": "5"}
ADDITIONAL_STATES = ("1", "2", "3", "4")
EXTRA = {100 + 10 * int(s) + i: (i, s) for s in ADDITIONAL_STATES for i in ROLES}
P3 = tuple[float, float, float]


@dataclass(frozen=True)
class CameraPlan:
    center: P3
    yaw: float
    elevation: float
    width_m: float
    height: int
    label: str

    def basis(self: "CameraPlan") -> tuple[P3, P3, P3]:
        a, b = radians(self.yaw), radians(self.elevation)
        r = (cos(a), sin(a), 0.0)
        u = (-sin(a) * sin(b), cos(a) * sin(b), cos(b))
        n = (sin(a) * cos(b), -cos(a) * cos(b), sin(b))
        return r, u, n


FRAMES = {
    1: CameraPlan(
        (-6.05, 3.08, 0.0), 0, 90, 8.0, 1085, "Branch selector above both basin intakes"
    ),
    2: CameraPlan((4.46, 4.5, 0.37), -11, 54, 12.90, 1210, "Western basins and weirs"),
    3: CameraPlan(
        (12.78, 2.21, 0.55),
        0,
        53,
        15.12,
        940,
        "Eastern basins and embedded gallery mouths",
    ),
    4: CameraPlan((-12.0, 1.6, 0.63), 0, 4, 5.3, 940, "Undisturbed feed head gauge"),
    5: CameraPlan(
        (12.5, -3.0, 0.0),
        180,
        90,
        13.9,
        790,
        "Opened service gallery and seated crossover",
    ),
    6: CameraPlan(
        (-9.0, 10.0, 0.0), 0, 90, 8.2, 750, "Staged stop-boards on their rack"
    ),
}
WIDTH = 1600


@cache
def geometry() -> Record:
    return {
        "worlds": audit(),
        "main_basin_boundaries_m": [0, 5, 10, 15, 20],
        "north_and_south_bounds_m": [0, 5.5, 9.56],
        "crest_profile": "shared sealed troughs with water below every non-gate rim",
        "gallery_port_centers_m": [7.5, 12.5, 17.5],
    }


def which(variant: str, view_id: int) -> tuple[int, str]:
    return (view_id, STATES[variant]) if view_id in ROLES else EXTRA[view_id]


def view(view_id: int) -> View:
    role, _ = which("base", view_id)
    f = FRAMES[role]
    eye = tuple(p + n * 43 for p, n in zip(f.center, f.basis()[2], strict=True))
    name = f.label if role == view_id else f"Control {view_id} {f.label}"
    return View(view_id, name, eye, f.center, 52)

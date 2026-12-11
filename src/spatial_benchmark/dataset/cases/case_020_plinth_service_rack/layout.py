"""Shared rack geometry and fixed camera charts."""

from dataclasses import asdict, dataclass

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View
from spatial_benchmark.dataset.cases.case_020_plinth_service_rack.model import (
    BADGES,
    CHOICES,
    LOCATOR_MARKS,
    LOWER_UNDERSIDE,
    PEDESTALS_X,
    PIN_RADIUS,
    PLATE_SIZE,
    SHOES_X,
    SOCKET_RADIUS,
    SOCKETS,
    TRAY_UNDERSIDE,
    WORLDS,
)

XYZ = tuple[float, float, float]
SOURCES = (1, 2, 3, 4)
CONTROLS = tuple(10 * i + j for i in SOURCES for j in SOURCES)
PLATE_Y = -0.633
PLATE_Z = 0.148
GAUGE_X = 5.10
GAUGE_Z = 0.989
GAUGE_THICK = 0.022
PIN_DEPTH = 0.022
SOCKET_DEPTH = 0.032
FACE_Y = -0.205
ARROW_Y = 0.173
BADGE_LOCATION = (0.172, 0.175)
PEDESTAL_BADGE_Z = 1.30
SHOE_BADGE_Z = 0.29


@dataclass(frozen=True)
class Film:
    width: float
    roll: float
    eye: XYZ
    aim: XYZ
    size: tuple[int, int]


FILM = {
    1: Film(3.63, 0.7, (0, -4.7, 1.73), (0, 0, 1.73), (1730, 654)),
    2: Film(3.63, -0.8, (0, -4.7, 0.72), (0, 0, 0.72), (1730, 612)),
    3: Film(3.13, 0.8, (0, -0.72, 3.38), (0, -0.72, 0), (2140, 650)),
    4: Film(3.13, -1.1, (GAUGE_X, -0.685, 3.42), (GAUGE_X, -0.685, 0), (2140, 655)),
}


def geometry() -> Record:
    return {
        "units": "mm",
        "pegs": {
            "pin_radius": PIN_RADIUS,
            "socket_radius": SOCKET_RADIUS,
            "projection": round(PIN_DEPTH * 1000),
            "depth": round(SOCKET_DEPTH * 1000),
            "patterns": [[list(pt) for pt in pattern] for pattern in SOCKETS],
        },
        "contacts": {
            "tray_underside": TRAY_UNDERSIDE,
            "crossbar_underside": LOWER_UNDERSIDE,
            "front_y": round(FACE_Y * 1000),
            "pedestal_centers_x": list(PEDESTALS_X),
            "shoe_centers_x": list(SHOES_X),
            "shoe_ids": list(BADGES),
        },
        "plates": {
            "chart": [list(mark) for mark in LOCATOR_MARKS],
            "size": list(PLATE_SIZE),
            "plate_y": round(PLATE_Y * 1000),
            "plate_z": round(PLATE_Z * 1000),
        },
        "worlds": {
            name: {
                **{field: list(values) for field, values in asdict(world).items()},
                "answer": world.answers()[0],
                "reached": world.contacted_shoe(),
                "verdicts": dict(zip(CHOICES, world.verdicts(), strict=True)),
            }
            for name, world in WORLDS.items()
        },
    }


def world_name(variant: str, view: int) -> str:
    if view in SOURCES and variant in {"base", "twin"}:
        return "base" if variant == "base" else "omit-2"
    if variant == "base" and view in CONTROLS:
        return f"omit-{view // 10}"
    raise ValueError(f"Unknown plinth capture {variant}/{view}.")


def camera(view: int) -> View:
    film = FILM[view % 10]
    return View(view, f"plinth_service_camera_{view:02}", film.eye, film.aim, 45)

"""Metric state, camera positions, and physical leave-one-out interventions."""

from fractions import Fraction
from pathlib import Path

from spatial_benchmark.dataset.artifacts import read_json
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

LAYOUT = read_json(Path(__file__).with_name("geometry.json"))
SIZE = (1280, 960)
ORIGINALS = tuple(range(1, 5))
SHOTS = {
    1: ("Diamond-hole suspension", (-0.09, -12.0, 1.64), (-0.09, 0.0, 1.64), 171.0, 0),
    2: ("Clipped-corner suspension", (0.10, -12.0, 1.64), (0.10, 0.0, 1.64), 171.0, 0),
    3: ("Level dry fit", (0.8, 0.6, 10.06), (0.8, 0.6, 1.06), 144.0, 7),
    4: ("Tray sockets", (0.8, 0.6, 10.06), (0.8, 0.6, 1.06), 144.0, -12),
}
CAPTURES = {view: ("base", view) for view in ORIGINALS} | {
    4 + (omit - 1) * 4 + view: (f"omit_{omit}", view)
    for omit in ORIGINALS
    for view in ORIGINALS
}
SIGN_MIDPOINT = (0.0, 0.0, 1.62)
BASE_Z = 1.06
SIGN_FRONT = 0.020
CORD_DEPTH = 0.051
SOCKET_DATUM = -0.001


def state(variant: str, intervention: str = "base") -> Record:
    """A variant has one immutable sign and one immutable tray across all views."""
    overrides = {"base": {}} | {
        f"omit_{i}": row for i, row in LAYOUT["alternate"].items()
    }
    which = "omit_4" if variant == "twin" else intervention
    alt = overrides[which]

    return {
        "center": alt.get("center", LAYOUT["sign"]["center"]),
        "position": LAYOUT["tray"][alt.get("position", "position")],
        "bases": alt.get("bases", LAYOUT["tray"]["bases"]),
    }


def project_center(data: Record) -> tuple[Fraction, Fraction]:
    x, y = map(Fraction, data["center"])
    origin_x, origin_y = data["position"]["origin"]
    direction = data["position"]["direction"]
    return origin_x + direction * x, origin_y + direction * y


def answer(data: Record) -> str:
    x, _ = project_center(data)
    rails = data["bases"]
    return "".join(
        letter
        for letter, (a, b) in LAYOUT["tray"]["options"].items()
        if rails[a - 1] < x < rails[b - 1]
    )


def geometry() -> Record:
    return LAYOUT | {
        "states": {
            "base": {
                key: state("base", key)
                for key in ("base", "omit_1", "omit_2", "omit_3", "omit_4")
            },
            "twin": {"base": state("twin")},
        },
        "cameras": {
            str(key): [name, list(eye), list(target), lens, roll]
            for key, (name, eye, target, lens, roll) in SHOTS.items()
        },
        "scene_planes": {
            "sign_front_from_midplane_m": SIGN_FRONT,
            "minimum_cord_depth_from_midplane_m": CORD_DEPTH,
            "tray_z_m": BASE_Z,
            "socket_datum_from_tray_m": SOCKET_DATUM,
        },
    }


def camera(identifier: int) -> View:
    intervention, original = CAPTURES[identifier]
    name, eye, target, lens, _roll = SHOTS[original]
    name = name if identifier == original else f"{name} {intervention}"
    return View(identifier, name, eye, target, lens)

"""Reference geometry for the garden camera prototype."""

import json
from dataclasses import asdict, dataclass, replace
from fractions import Fraction
from itertools import product

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

Span = tuple[int, int]
XY = tuple[int, int]
Crossings = tuple[Fraction, ...]

OPTION_IDS = "ABCD"
WALL_FACES = (-60, 60)


@dataclass(frozen=True)
class World:
    east: Span
    north: Span
    cameras: tuple[XY, XY, XY, XY]
    openings: tuple[Span, Span]


BASE = World(
    east=(4100, 6100),
    north=(2100, 3600),
    cameras=((500, -4700), (2700, -2100), (5840, -3650), (8600, -2400)),
    openings=((2840, 4810), (4980, 7350)),
)
WORLDS = {
    "base": BASE,
    "omit-1": replace(BASE, east=(5520, 7520)),
    "omit-2": replace(BASE, north=(5860, 6900)),
    "omit-3": replace(
        BASE, cameras=(BASE.cameras[0], (1500, -2100), BASE.cameras[2], (7860, -3810))
    ),
    "omit-4": replace(BASE, openings=((2150, 4700), (5200, 7000))),
}
EXPECTED = {
    "base": "B",
    "omit-1": "C",
    "omit-2": "BC",
    "omit-3": "D",
    "omit-4": "AB",
}


def crossing(camera: XY, point: XY, face: int) -> Fraction:
    cx, cy = camera
    px, py = point
    if not cy < face < py:
        raise ValueError("The screen must separate each mount from the whole bed.")
    return cx + (px - cx) * Fraction(face - cy, py - cy)


def crossings(camera: XY, east: Span, north: Span) -> Crossings:
    return tuple(
        crossing(camera, point, face)
        for point, face in product(product(east, north), WALL_FACES)
    )


def gap_margin(crossed: Crossings, gap: Span) -> Fraction:
    return min(min(crossed) - gap[0], gap[1] - max(crossed))


def margin(crossed: Crossings, openings: tuple[Span, Span]) -> Fraction:
    return max(gap_margin(crossed, gap) for gap in openings)


def answer(world: World) -> str:
    return "".join(
        name
        for name, camera in zip(OPTION_IDS, world.cameras, strict=True)
        if margin(crossings(camera, world.east, world.north), world.openings) > 0
    )


def center_openings(world: World) -> list[str | None]:
    target = tuple((min(axis) + max(axis)) // 2 for axis in (world.east, world.north))
    result = []
    for camera in world.cameras:
        path = tuple(crossing(camera, target, face) for face in WALL_FACES)
        allowed = [
            str(i)
            for i, opening in enumerate(world.openings, 1)
            if gap_margin(path, opening) > 0
        ]
        result.append(allowed[0] if allowed else None)
    return result


RIM_Z = 1000
SIGHT_Z = RIM_Z + 50
TRELLIS_TOP_Z = 1980
TRELLIS_X = (-800, 11400)
FILM_WIDTH = 12.3
SOURCE = (1, 2, 3, 4)
PRIVATE = tuple(range(5, 21))
SIZE = (1380, 318)
OVERHEAD_SIZE = (1380, 710)

VIEWS = {
    1: ("Southern hatch elevation", (5.30, 0.63, 1.40), (5.30, 1.36, 1.40)),
    2: ("Eastern hatch elevation", (9.31, 4.50, 1.40), (8.65, 4.50, 1.40)),
    3: ("Exterior paving survey", (5.30, -3.70, 7.4), (5.30, -3.70, 0.00)),
    4: ("Permanent trellis elevation", (5.30, -0.65, 1.40), (5.30, 0.00, 1.40)),
}

QUESTION = (
    "The terracotta rim is horizontal and rectangular, with sides parallel to the "
    "shared one-metre paving grid. The windbreak-hatch surveys are square-on. Place "
    "a marker 5 cm above each outer corner and a camera directly over each mount's "
    "gold center, at marker height. After removing the windbreaks, the opaque "
    "trellis is the only obstruction. It stays within 10 cm of Y0 on either side; "
    "its bays run straight through at marker height. From which mounts can all four "
    "markers be seen through a single bay? Select all that apply. One or more may "
    "be correct."
)
OPTIONS = {letter: f"Mount {letter}" for letter in OPTION_IDS}


def role_for(view: int) -> int:
    return (view - 1) % 4 + 1


def world_name(variant: str, view: int) -> str:
    if view in SOURCE:
        return "base" if variant == "base" else "omit-1"
    return f"omit-{(view - 1) // 4}"


def point_mm(point: tuple[int, int, int]) -> tuple[float, float, float]:
    x, y, z = point
    return x / 1000, y / 1000, z / 1000


def camera(view: int) -> View:
    label, position, target = VIEWS[role_for(view)]
    if view not in SOURCE:
        label = f"Matched control {view} · {label}"
    return View(view, label, position, target, 50.0)


def geometry() -> Record:
    worlds = {}
    for name, world in WORLDS.items():
        if answer(world) != EXPECTED[name]:
            raise ValueError(f"The checked answer changed in variant {name}.")
        worlds[name] = asdict(world) | {
            "answer": answer(world),
            "center_ray_openings": center_openings(world),
        }

    return json.loads(
        json.dumps(
            {
                "worlds": worlds,
                "rim_top_z_mm": RIM_Z,
                "marker_z_mm": SIGHT_Z,
                "trellis_top_z_mm": TRELLIS_TOP_Z,
                "trellis_limits_x_mm": TRELLIS_X,
                "screen_faces_y_mm": WALL_FACES,
                "photo_width_m": FILM_WIDTH,
            }
        )
    )

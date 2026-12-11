"""One potting table and three possible past placements and fixtures."""

from collections.abc import Sequence
from dataclasses import dataclass
from math import hypot, sqrt

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

Point = tuple[int, int]
Matrix = tuple[Point, Point]

FEET = ((-30, -16), (24, -25), (-20, 26))
FOOT_RADIUS_CM = 3
FOOT_BORE_CM = 1.85
TABLE_HALF_CM = (80, 60)
STAND_HALF_CM = (37, 32)
HANGING_RING_RADIUS_CM = 1.33
HANGING_RING_BORE_CM = 0.82
STAND_ROLL = (1, 1, -1)
SCALE = 5
POT_RADIUS_CM = 10
SOURCES = (1, 2)
PRIVATE = (21, 22)
ORTHO_WIDTH_M = {1: 1.72, 2: 1.01}
POT_CENTERS = {
    "A": (49, -42),
    "B": (51, 45),
    "C": (-48, 46),
    "D": (-48, -40),
}
WORLD_HEAD = (2, -3)
OPTS = {
    "A": "The terracotta pot",
    "B": "The blue pot",
    "C": "The cream pot",
    "D": "The sage-green pot",
}
QUESTION = (
    "The plant stand was lifted straight up, leaving three wet rings where its feet "
    "had been. The second photo shows the stand's underside. Before it was lifted, "
    "which pot's center was horizontally closest to "
    "the center of the stand's brass hanging ring? Choose one."
)
QUERY = "potting_stand"


@dataclass(frozen=True)
class Placement:
    rotation: Matrix
    clasp: Point
    answer: str


WORLDS = {
    "base": Placement(((3, -4), (4, 3)), (30, 2), "B"),
    "turned": Placement(((-3, 4), (-4, -3)), (30, 2), "D"),
    "clasp_shift": Placement(((3, -4), (4, 3)), (6, 29), "C"),
}


def transform(rotation: Matrix, p: Point) -> Point:
    return (
        rotation[0][0] * p[0] + rotation[0][1] * p[1],
        rotation[1][0] * p[0] + rotation[1][1] * p[1],
    )


def on_table(rotation: Matrix, p: Point) -> Point:
    x, y = transform(rotation, p)
    return x + SCALE * WORLD_HEAD[0], y + SCALE * WORLD_HEAD[1]


def exact_distance_sq(target: Point, pot: Point) -> int:
    return (target[0] - SCALE * pot[0]) ** 2 + (target[1] - SCALE * pot[1]) ** 2


def check_layout(placement: Placement) -> Record:
    r = placement.rotation
    assert r[0][0] * r[1][1] - r[0][1] * r[1][0] == SCALE**2
    assert sum(a * b for a, b in zip(r[0], r[1], strict=True)) == 0
    assert all(sum(v * v for v in row) == SCALE**2 for row in r)
    assert all(
        max(abs(p[axis]) for p in FEET) + FOOT_RADIUS_CM < edge
        for axis, edge in enumerate(STAND_HALF_CM)
    )
    for edge, row, shift in zip(TABLE_HALF_CM, r, WORLD_HEAD, strict=True):
        extent = sum(abs(a) * b for a, b in zip(row, STAND_HALF_CM, strict=True))
        assert abs(shift) + extent / SCALE < edge
    assert abs(placement.clasp[0]) + 2.2 < STAND_HALF_CM[0]
    assert abs(placement.clasp[1]) + 2.0 < STAND_HALF_CM[1]

    clearances = {}
    for name, (x, y) in POT_CENTERS.items():
        dx, dy = x - WORLD_HEAD[0], y - WORLD_HEAD[1]
        lx = (r[0][0] * dx + r[1][0] * dy) / SCALE
        ly = (r[0][1] * dx + r[1][1] * dy) / SCALE
        off = (
            max(0, abs(lx) - STAND_HALF_CM[0]),
            max(0, abs(ly) - STAND_HALF_CM[1]),
        )
        clearances[name] = round(hypot(*off) - POT_RADIUS_CM, 3)
    assert min(clearances.values()) > 0

    cx, cy = -6, 3
    support = []
    for (x1, y1), (x2, y2) in zip(FEET, (*FEET[1:], FEET[0]), strict=True):
        dx, dy = x2 - x1, y2 - y1
        support.append((dx * (cy - y1) - dy * (cx - x1)) / hypot(dx, dy))
    assert min(support) > 4

    target = on_table(r, placement.clasp)
    distances = {
        name: exact_distance_sq(target, pot) for name, pot in POT_CENTERS.items()
    }
    assert all(
        distances[placement.answer] < value
        for name, value in distances.items()
        if name != placement.answer
    )
    return {
        "table_clearance_to_pots_cm": clearances,
        "center_of_mass_support_margin_cm": round(min(support), 3),
        "former_hanging_ring_cm": [coordinate / SCALE for coordinate in target],
        "distances_cm": {
            key: round(sqrt(dist) / SCALE, 6) for key, dist in distances.items()
        },
    }


def geometry() -> Record:
    return {
        "feet_cm": [list(point) for point in FEET],
        "foot_radius_cm": FOOT_RADIUS_CM,
        "foot_bore_cm": FOOT_BORE_CM,
        "pot_centers_cm": {name: list(point) for name, point in POT_CENTERS.items()},
        "pot_radius_cm": POT_RADIUS_CM,
        "table_half_sizes_cm": list(TABLE_HALF_CM),
        "stand_half_sizes_cm": list(STAND_HALF_CM),
        "hanging_ring_radius_cm": HANGING_RING_RADIUS_CM,
        "hanging_ring_bore_cm": HANGING_RING_BORE_CM,
        "historical_rotation_denominator": SCALE,
        "historical_translation_cm": list(WORLD_HEAD),
        "underside_roll": "physical half-turn about the stand's local y axis",
        "worlds": {
            name: {
                "rotation": [list(row) for row in spec.rotation],
                "ring_cm": list(spec.clasp),
                "answer": spec.answer,
                "exact": check_layout(spec),
            }
            for name, spec in WORLDS.items()
        },
    }


def view(number: int) -> View:
    role = number % 10
    label = {1: "Potting table after lifting", 2: "Stand viewed from its underside"}[
        role
    ]
    if number in PRIVATE:
        label += " · clasp completion"
    return View(number, label, (0, 0, 3.3), (0, 0, 0), 72)


def role_world(variant: str, number: int) -> tuple[int, str]:
    role = number % 10
    if number in PRIVATE:
        return role, "clasp_shift"
    return role, "base" if variant == "base" else "turned"


def at_height(point: Sequence[float], z: float) -> tuple[float, float, float]:
    return point[0] / 100, -point[1] / 100, z

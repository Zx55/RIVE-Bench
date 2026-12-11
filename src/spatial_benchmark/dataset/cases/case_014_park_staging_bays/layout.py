"""Exact metric geometry for the seven-view park-staging prototype."""

from dataclasses import dataclass, replace
from fractions import Fraction
from itertools import combinations, pairwise
from typing import Self

from spatial_benchmark.dataset.case import View as SharedView

Point = tuple[int, int]
Segment = tuple[Point, Point]

# Coordinates are in millimeters; +x follows the overall walkway progression.
ROUTE = (
    (0, -380),
    (900, -380),
    (2220, 520),
    (4010, 520),
    (4740, 150),
    (6060, 150),
    (6510, 90),
    (7240, -280),
    (8230, -280),
    (9080, 410),
    (10740, 410),
    (11650, -460),
    (13200, -460),
    (14410, 270),
    (15510, 270),
    (16860, -570),
    (17650, -570),
    (18720, 560),
    (20110, 560),
    (20950, -190),
    (22060, -190),
    (22810, 450),
    (24000, 450),
)
BANK_START = (31500, -240)
BANK_END = (44500, -240)
BANK_ROUTE = (BANK_START, BANK_END)
BAYS = {"A": 34400, "B": 37000, "C": 42400, "D": 39600}
FRAME_HEIGHT = 1600
DRAIN_HALF_SPAN = 5200
DRAIN_RETURN_Y = -6600
DRAIN_WIDTH = 147


@dataclass(frozen=True)
class View:
    id: int
    name: str
    center: Point
    width: int
    height: int
    roll: float
    size: tuple[int, int]


VIEWS = (
    View(1, "Arrival plaza", (2670, -130), 6630, 4150, -8.5, (1120, 701)),
    View(2, "Rain deck", (16890, -100), 6660, 4170, 10.0, (1120, 701)),
    View(3, "Ticket kiosk", (7220, 150), 6650, 4150, 8.0, (1120, 701)),
    View(4, "Survey socket", (21900, 140), 6510, 4080, -7.5, (1120, 702)),
    View(5, "Hedge bend", (12020, -120), 6670, 4170, -10.0, (1120, 700)),
    View(6, "Equipment bank pavement", (37670, -630), 14060, 4470, 0.0, (1400, 445)),
)
TRAVERSAL_ORDER = (1, 3, 5, 2, 4)


@dataclass(frozen=True)
class World:
    name: str
    walkway_drains: tuple[int, ...]
    bank_drain_exit: int
    beam_undersides: dict[str, int]

    def drain_positions(self: Self) -> tuple[int, ...]:
        # The extra return lies beyond the socket and before the bank entrance.
        return_before_bank = (27400,) if len(self.walkway_drains) % 2 else ()
        return (*self.walkway_drains, *return_before_bank, 33100, self.bank_drain_exit)

    def curve(self: Self) -> tuple[Point, ...]:
        x_positions = self.drain_positions()
        polygon = [(x_positions[0], -DRAIN_HALF_SPAN)]
        for index, x in enumerate(x_positions):
            span_end = DRAIN_HALF_SPAN if index % 2 == 0 else -DRAIN_HALF_SPAN
            polygon.append((x, span_end))
            if index + 1 < len(x_positions):
                polygon.append((x_positions[index + 1], span_end))
        polygon.extend(
            [(x_positions[-1], DRAIN_RETURN_Y), (x_positions[0], DRAIN_RETURN_Y)]
        )
        return tuple(polygon)


BASE = World(
    "base",
    (1600, 3650, 4950, 12250, 16500, 18000, 21200),
    41100,
    {"A": 1370, "B": 1860, "C": 1910, "D": 1780},
)


def without_crossing(x: int, view_id: int) -> World:
    return replace(
        BASE,
        name=f"omit_{view_id}",
        walkway_drains=tuple(drain for drain in BASE.walkway_drains if drain != x),
    )


CONTROLS = {
    1: without_crossing(1600, 1),
    2: without_crossing(16500, 2),
    3: replace(
        BASE, name="omit_3", walkway_drains=tuple(sorted((*BASE.walkway_drains, 7450)))
    ),
    4: without_crossing(21200, 4),
    5: without_crossing(12250, 5),
    6: replace(BASE, name="omit_6", bank_drain_exit=43850),
    7: replace(
        BASE, name="omit_7", beam_undersides={**BASE.beam_undersides, "D": 1390}
    ),
}


def det(u: Point, v: Point) -> int:
    return u[0] * v[1] - u[1] * v[0]


def sub(a: Point, b: Point) -> Point:
    return (a[0] - b[0], a[1] - b[1])


def orient(a: Point, b: Point, p: Point) -> int:
    return det(sub(b, a), sub(p, a))


def segments_touch(s: Segment, t: Segment) -> bool:
    a, b = s
    c, d = t
    if any(
        max(a[axis], b[axis]) < min(c[axis], d[axis])
        or max(c[axis], d[axis]) < min(a[axis], b[axis])
        for axis in (0, 1)
    ):
        return False
    return (
        orient(a, b, c) * orient(a, b, d) <= 0
        and orient(c, d, a) * orient(c, d, b) <= 0
    )


def closed_edges(curve: tuple[Point, ...]) -> tuple[Segment, ...]:
    return tuple(pairwise((*curve, curve[0])))


def simple_polygon(curve: tuple[Point, ...]) -> bool:
    if len(curve) < 3 or len(set(curve)) != len(curve):
        return False
    edges = closed_edges(curve)
    return all(
        not segments_touch(edges[i], edges[j])
        for i, j in combinations(range(len(edges)), 2)
        if j != i + 1 and (i, j) != (0, len(edges) - 1)
    )


def intersections(
    path: tuple[Point, ...], curve: tuple[Point, ...]
) -> tuple[tuple[Fraction, Fraction], ...]:
    hits = []
    for a, b in pairwise(path):
        for c, d in closed_edges(curve):
            u, v = sub(b, a), sub(d, c)
            divisor = det(u, v)
            if not segments_touch((a, b), (c, d)):
                continue
            if not divisor:
                raise ValueError(
                    f"Path coincides with or grazes the drain at {a, b, c, d}."
                )
            s = Fraction(det(sub(c, a), v), divisor)
            t = Fraction(det(sub(c, a), u), divisor)
            if not 0 < s < 1 or not 0 < t < 1:
                raise ValueError(
                    f"A crossing is at a vertex or endpoint: {a, b, c, d}."
                )
            hits.append((a[0] + s * u[0], a[1] + s * u[1]))
    if len(hits) != len(set(hits)):
        raise ValueError("Two path fragments meet the drain at the same point.")
    return tuple(sorted(hits))


def inside(p: Point, curve: tuple[Point, ...]) -> bool:
    x, y = p
    intersections_from_left = 0
    for (a, b), (c, d) in closed_edges(curve):
        if (b > y) == (d > y):
            continue
        crossing_x = a + Fraction((y - b) * (c - a), d - b)
        if crossing_x == x:
            raise ValueError(f"Point {p} is on the drain centerline.")
        intersections_from_left += crossing_x < x
    return intersections_from_left % 2 == 1


def verdicts(world: World) -> dict[str, bool]:
    curve = world.curve()
    if not simple_polygon(curve):
        raise ValueError(f"The drain is not a simple closed polygon in {world.name}.")
    if inside(ROUTE[0], curve) or inside(BANK_START, curve):
        raise ValueError(f"An outside anchor lies inside in {world.name}.")
    socket_inside = inside(ROUTE[-1], curve)
    if socket_inside != (len(intersections(ROUTE, curve)) % 2 == 1):
        raise ValueError("The exact plan and crossing parity disagree.")
    return {
        bay: inside((x, BANK_START[1]), curve) == socket_inside
        and world.beam_undersides[bay] > FRAME_HEIGHT
        for bay, x in BAYS.items()
    }


def answer(world: World) -> str:
    return "".join(bay for bay, accepted in verdicts(world).items() if accepted)


# Shared state and cameras for Blender, scene JSON and the proof recipe.
LETTERS = tuple(BAYS)
BAY_NAMES = {"A": "Green", "B": "Amber", "C": "Red", "D": "Blue"}
ORIGINALS = tuple(range(1, 8))
CONTROL_IDS = tuple(10 * change + view for change in ORIGINALS for view in ORIGINALS)
TWIN = replace(CONTROLS[6], name="twin")
DIMENSIONS = {**{v.id: v.size for v in VIEWS}, 7: (1450, 330)}
PORTAL_FRONT_Y = 2280
PORTAL_POST_SPAN = 850
BEAM_DEPTH = 140
GROUND_TILE = (680, 620)
GROUND_EXTENT = (-1360, -8060, 46240, 8060)
SHARED_STUDS = ((5210, -910), (5480, -1190), (5685, -889))
REPEATED_OFFSET = (2500, -430)
REPEATED_STUDS = tuple(
    (x + REPEATED_OFFSET[0], y + REPEATED_OFFSET[1]) for x, y in SHARED_STUDS
)
# The same stocked drainage module appears on both bends. The short repair
# leg ends on opposite sides of the long seam in the two installed repairs.
REPAIR_ELBOW = (5565, -629)
REPAIR_JOINTS = {
    "shared": (*REPAIR_ELBOW, -1),
    "next_bend": (
        REPAIR_ELBOW[0] + REPEATED_OFFSET[0],
        REPAIR_ELBOW[1] + REPEATED_OFFSET[1],
        1,
    ),
}
REPAIR_RUN = 205
REPAIR_RETURN = 174
JOINS = {
    "1-3": (
        SHARED_STUDS,
        "Three cream floor studs and the handed repair joint beside the shared bend and grate.",
    ),
    "3-5": (
        ((9390, 1130), (9705, 1722), (10040, 1100)),
        "Terracotta planter, low round stone and adjacent tan grout.",
    ),
    "5-2": (
        ((13930, 1090), (14510, 1405), (14830, 1100)),
        "The two dark replacement stone patches beside the same bend.",
    ),
    "2-4": (
        ((18940, 1120), (19180, 1475), (19620, 1620)),
        "Round service lid between two yellow paving blocks.",
    ),
}


def source_for_view(view: int) -> int:
    return view if view in ORIGINALS else view % 10


def state_for_view(variant: str, view: int) -> World:
    control = view // 10
    if control:
        return CONTROLS[control]
    return BASE if variant == "base" else TWIN


def shot(original: int) -> dict[str, object]:
    if original == 7:
        return {
            "eye": (37.86, -12.0, 2.50),
            "aim": (37.86, 2.28, 2.50),
            "roll": 0.0,
            "width_m": 14.1,
            "size": DIMENSIONS[7],
        }
    view = VIEWS[original - 1]
    cx, cy = (v / 1000 for v in view.center)
    return {
        "eye": (cx, cy - (1.29 if original < 6 else 1.04), 10.60),
        "aim": (cx, cy, 0.0),
        "roll": view.roll,
        "width_m": view.width / 1000,
        "size": view.size,
    }


def camera(identifier: int) -> SharedView:
    source = source_for_view(identifier)
    parameters = shot(source)
    name = f"park-{identifier:02d}"
    return SharedView(identifier, name, parameters["eye"], parameters["aim"], 50.0)


def samples(path: tuple[Point, ...], step_mm: int = 33) -> tuple[Point, ...]:
    points = []
    for a, b in pairwise(path):
        size = max(1, (abs(b[0] - a[0]) + abs(b[1] - a[1]) + step_mm - 1) // step_mm)
        for i in range(size):
            points.append(
                tuple(round(p + (q - p) * i / size) for p, q in zip(a, b, strict=True))
            )
    return (*points, path[-1])


def route_y(path: tuple[Point, ...], x: int) -> float:
    a, b = next((a, b) for a, b in pairwise(path) if a[0] <= x <= b[0])
    return a[1] + (x - a[0]) * (b[1] - a[1]) / (b[0] - a[0])


def world_record(world: World) -> dict[str, object]:
    return {
        "name": world.name,
        "loop": world.curve(),
        "walkway_crossings": [int(x) for x, _ in intersections(ROUTE, world.curve())],
        "bank_crossings": [int(x) for x, _ in intersections(BANK_ROUTE, world.curve())],
        "socket_inside": inside(ROUTE[-1], world.curve()),
        "bank_inside": {
            bay: inside((x, BANK_START[1]), world.curve()) for bay, x in BAYS.items()
        },
        "beams": world.beam_undersides,
        "answer": answer(world),
    }


def geometry() -> dict[str, object]:
    # Match the JSON shape directly when checked from a frozen configuration.
    import json

    return json.loads(
        json.dumps(
            {
                "units": "mm",
                "walkway": ROUTE,
                "bank": BANK_ROUTE,
                "bay_centers": BAYS,
                "frame_height": FRAME_HEIGHT,
                "portal_front": PORTAL_FRONT_Y,
                "drain_width": DRAIN_WIDTH,
                "joins": JOINS,
                "repair_joints_mm": REPAIR_JOINTS,
                "repeated_studs_mm": REPEATED_STUDS,
                "sources": {str(view): shot(view) for view in ORIGINALS},
                "base": world_record(BASE),
                "twin": world_record(TWIN),
                "controls": {
                    str(view): world_record(world) for view, world in CONTROLS.items()
                },
            }
        )
    )


LAYOUT = geometry()

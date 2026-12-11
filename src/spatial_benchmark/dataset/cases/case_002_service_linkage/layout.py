"""Metric specification for the fixed-guide service fixture."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, replace
from math import hypot, sqrt
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

OPTIONS = ("B", "A", "C", "D")
PUCKS = ((226, 247), (594, 267), (354, 283), (210, -210))
UPPER_FRAME = ((-145, -280), (948, -280), (-145, 330), (948, 330))
TRAY_FRAME = ((-78, -242), (630, -242), (-78, 428), (630, 428))
SHOE_HOME = -80
SHOE_X_HALF = 46
SHOE_Y_OFFSET = 26
SHOE_Y_HALF = 44
PUCK_RADIUS = 18


@dataclass(frozen=True)
class World:
    square_link: int = 300
    round_link: int = 484
    pin_span: int = 600
    branch: int = 1
    far_detent: int = 296
    dock_offset: int = 0
    pucks: tuple[tuple[int, int], ...] = PUCKS


BASE = World()
WORLDS = {
    "base": BASE,
    "twin": replace(BASE, branch=-1),
    "omit_1": replace(BASE, square_link=218),
    "omit_2": replace(BASE, round_link=384),
    "omit_3": replace(BASE, pin_span=708),
    "omit_4": replace(BASE, branch=-1),
    "omit_5": replace(BASE, far_detent=85),
    "omit_6": replace(BASE, dock_offset=235),
    "omit_7": replace(BASE, pucks=((-9, 237), *BASE.pucks[1:])),
}
VIEW_KEYS = (
    ("square_link",),
    ("round_link",),
    ("pin_span",),
    ("branch",),
    ("far_detent",),
    ("dock_offset",),
    ("pucks",),
)


def joint(world: World) -> tuple[float, float]:
    d = world.pin_span
    p = world.square_link
    q = world.round_link
    x = (p * p - q * q + d * d) / (2 * d)
    h2 = p * p - x * x
    assert h2 > 0
    return x, world.branch * sqrt(h2)


def shoe_rectangle(
    world: World, travel: tuple[int, int] | None = None
) -> tuple[float, float, float, float]:
    x, y = joint(world)
    first, last = travel if travel is not None else (SHOE_HOME, world.far_detent)
    assert first <= last
    return (
        x + first - SHOE_X_HALF,
        x + last + SHOE_X_HALF,
        y + SHOE_Y_OFFSET - SHOE_Y_HALF,
        y + SHOE_Y_OFFSET + SHOE_Y_HALF,
    )


def signed_gap(
    point: tuple[float, float], rectangle: tuple[float, float, float, float]
) -> float:
    x, y = point
    x0, x1, y0, y1 = rectangle
    dx = max(x0 - x, 0, x - x1)
    dy = max(y0 - y, 0, y - y1)
    return hypot(dx, dy) - PUCK_RADIUS


def poses(world: World) -> tuple[tuple[float, float], ...]:
    return tuple((x + world.dock_offset, y) for x, y in world.pucks)


def verdicts(world: World, travel: tuple[int, int] | None = None) -> dict[str, float]:
    rectangle = shoe_rectangle(world, travel)
    return {
        option: round(signed_gap(point, rectangle), 6)
        for option, point in zip(OPTIONS, poses(world), strict=True)
    }


def answer(gaps: dict[str, float]) -> str:
    return "".join(sorted(option for option, gap in gaps.items() if gap <= 0))


def geometry() -> Record:
    records = {}
    for name, world in WORLDS.items():
        x, y = joint(world)
        assert abs(hypot(x, y) - world.square_link) < 1e-9
        assert abs(hypot(x - world.pin_span, y) - world.round_link) < 1e-9
        assert world.branch * y >= 160
        assert 0 < x < world.pin_span
        wrong_branch_depth = min(x - 15, 520 - x, abs(y) - 160, 410 - abs(y))
        assert wrong_branch_depth > 0

        data = asdict(world)
        gaps = verdicts(world)
        home = verdicts(world, (SHOE_HOME, SHOE_HOME))
        far = verdicts(world, (world.far_detent, world.far_detent))
        records[name] = {
            "world": data,
            "circle_intersections_mm": ((x, abs(y)), (x, -abs(y))),
            "selected_elbow_mm": (x, y),
            "wrong_elbow_center_block_depth_mm": wrong_branch_depth,
            "selected_links_guard_gap_min_mm": 135,
            "swept_rectangle_mm": shoe_rectangle(world),
            "home_rectangle_mm": shoe_rectangle(world, (SHOE_HOME, SHOE_HOME)),
            "far_rectangle_mm": shoe_rectangle(
                world, (world.far_detent, world.far_detent)
            ),
            "pucks_docked_mm": poses(world),
            "signed_disk_gap_mm": gaps,
            "answer": answer(gaps),
            "home_answer": answer(home),
            "far_answer": answer(far),
        }

        if name.startswith("omit_"):
            i = int(name.split("_")[1]) - 1
            changed_keys = {
                key for key, value in data.items() if asdict(BASE)[key] != value
            }
            assert changed_keys == set(VIEW_KEYS[i]), changed_keys
            assert answer(gaps) != records["base"]["answer"]
            assert answer(gaps)
    assert records["base"]["answer"] == "BC"
    assert not records["base"]["home_answer"] and not records["base"]["far_answer"]
    return json.loads(
        json.dumps(
            {
                "worlds": records,
                "upper_anchors": UPPER_FRAME,
                "tray_anchors": TRAY_FRAME,
                "shoe_frame": {
                    "pivot": (0, 0),
                    "first_stop": SHOE_HOME,
                    "half_width": SHOE_X_HALF,
                    "cross_offset": SHOE_Y_OFFSET,
                    "half_depth": SHOE_Y_HALF,
                },
                "puck_radius": PUCK_RADIUS,
                "cameras": FILM,
            }
        )
    )


QUESTION = (
    "The square- and round-headed links fit their corresponding outer pins and "
    "share one covered pin. Their center-to-center lengths are unchanged. The "
    "selector gate traps the covered pin on the open side of the line between the "
    "outer pins. The ruler's major ticks are 50 mm apart.\n\n"
    "With its pictured face up, the bracket's lined bore seats on the covered pin "
    "and its arrow points from the square pin toward the round pin. The bore stays "
    "fixed while the shoe slides. The two pale detents mark its center at the "
    "stops, and its bottom face has the same outline as its visible face. The pucks "
    "stay fixed to the tray when it is removed and uncovered. The lower fixture "
    "frame stays fixed directly below the matching upper frame marks. The pucks are "
    "flush and contact does not stop the shoe.\n\n"
    "Which pucks would the rectangular bottom face touch between the two stops, "
    "including the stops themselves? Select all that apply. One or more may be "
    "correct."
)
CHOICES = {"A": "Blue", "B": "Red", "C": "Amber", "D": "Green"}
SOURCE = tuple(range(1, 8))
PRIVATE = tuple(10 * omit + role for omit in SOURCE for role in SOURCE)
SIZE = (1536, 1072)
# x, y, height, orthographic span, roll
FILM = {
    1: (301, 2, 1900, 1020, 0),
    2: (319, 2, 1900, 1120, 0),
    3: (400, 28, 2400, 1340, 0),
    4: (1460, 2, 2100, 854, 0),
    5: (98, -2, 1960, 830, 0),
    6: (457, 30, 2110, 1510, 0),
    7: (278, 78, 1700, 1075, 180),
}
EXPECTED = {
    "base": "BC",
    "twin": "D",
    "omit_1": "B",
    "omit_2": "B",
    "omit_3": "B",
    "omit_4": "D",
    "omit_5": "B",
    "omit_6": "B",
    "omit_7": "C",
}


def camera(view: int) -> View:
    x, y, z, _, _ = FILM[view % 10]
    return View(
        view,
        f"fixed_guide_{view:02d}",
        (x / 1000, y / 1000, z / 1000),
        (x / 1000, y / 1000, 0),
        45.0,
    )


def world_name(variant: str, view: int) -> str:
    if view in SOURCE:
        return "base" if variant == "base" else "twin"
    if variant == "base" and view in PRIVATE:
        return f"omit_{view // 10}"
    raise ValueError(f"Unexpected capture {variant}/{view}.")

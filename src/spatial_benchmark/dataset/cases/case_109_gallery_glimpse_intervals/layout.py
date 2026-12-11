"""Independent floor paths and thin partition sections for the gallery."""

from fractions import Fraction
from itertools import product

from spatial_benchmark.dataset.authoring.room_survey import (
    BRASS,
    IVORY,
    RUST,
    STEEL,
    TEAL,
    WOOD,
    Survey,
)
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout
from spatial_benchmark.dataset.authoring.workshop_fixture.marking import (
    COLORS,
    grid,
    mark,
)

CASE_ID = "gallery_glimpse_intervals"
TITLE = "One continuous glimpse through bent gallery routes"
QUESTION = (
    "On which marked paths can you see the lit white tag for exactly one "
    "uninterrupted stretch of positive length? Follow each marked bend, "
    "keeping your eyes level with the tag. Choose all that apply."
)
OPTIONS = {c: f"Path {c}" for c in "ABCD"}
QUERY = "room_gallery_glimpse_intervals"
ROUTE_NAMES = tuple(f"{c}{i}{a}" for c in "ABCD" for i in range(3) for a in "xy")
NAMES = (
    "near_x",
    "far_x",
    "tag_x",
    "tag_y",
    "near0",
    "near1",
    "left0",
    "left1",
    "right0",
    "right1",
    *ROUTE_NAMES,
)
BASE = dict(
    zip(
        NAMES,
        (
            5,
            8,
            12,
            0,
            -5,
            5,
            -4,
            -1,
            1,
            4,
            0,
            -6,
            3,
            -6,
            3,
            -3,
            1,
            -5,
            3,
            -5,
            3,
            6,
            0,
            -2,
            3,
            -2,
            3,
            1,
            0,
            -11,
            3,
            -11,
            3,
            0,
        ),
        strict=True,
    )
)
TWIN = BASE | {"near0": -1}
CONTROLS = {
    "lower_jamb_shift": (TWIN, "B"),
    "unrestricted_near_partition": (BASE | {"near0": -9, "near1": 9}, "A"),
}

Point = tuple[int, int]
Wall = tuple[int, tuple[tuple[int, int], ...]]
Interval = tuple[Fraction, Fraction]


def route(state: dict[str, int], letter: str) -> tuple[Point, Point, Point]:
    def point(i: int) -> Point:
        return (state[f"{letter}{i}x"], state[f"{letter}{i}y"])

    return point(0), point(1), point(2)


def walls(state: dict[str, int]) -> tuple[Wall, Wall]:
    return (
        (state["near_x"], ((state["near0"], state["near1"]),)),
        (
            state["far_x"],
            ((state["left0"], state["left1"]), (state["right0"], state["right1"])),
        ),
    )


def signed_sight(point: Point, target: Point, x: int, edge: int) -> int:
    ex, ey = point
    tx, ty = target
    return (tx - x) * ey + (x - ex) * ty - (tx - ex) * edge


def sight_intervals(
    p: Point, q: Point, target: Point, partitions: tuple[Wall, Wall]
) -> list[Interval]:
    windows = []
    for near, far in product(partitions[0][1], partitions[1][1]):
        lo, hi = Fraction(0), Fraction(1)
        for (x, _), (lower, upper) in zip(partitions, (near, far), strict=True):
            for edge, sign in ((lower, 1), (upper, -1)):
                f = sign * signed_sight(p, target, x, edge)
                g = sign * signed_sight(q, target, x, edge)
                if f == g:
                    if f <= 0:
                        hi = Fraction(-1)
                elif g > f:
                    lo = max(lo, Fraction(-f, g - f))
                else:
                    hi = min(hi, Fraction(f, f - g))
        if lo < hi:
            windows.append((lo, hi))
    return windows


def count_components(state: dict[str, int], letter: str) -> int:
    p, q, r = route(state, letter)
    target = (state["tag_x"], state["tag_y"])
    partitions = walls(state)
    left = sight_intervals(p, q, target, partitions)
    right = sight_intervals(q, r, target, partitions)
    joins = all(
        any(
            signed_sight(q, target, x, lower) > 0 > signed_sight(q, target, x, upper)
            for lower, upper in slots
        )
        for x, slots in partitions
    )
    return len(left) + len(right) - int(joins)


def answer(state: dict[str, int]) -> str:
    return "".join(k for k in "ABCD" if count_components(state, k) == 1)


def paths(state: dict[str, int]) -> Plate:
    plate = Plate("Indexed survey of the four marked gallery routes", 18.5, 9.9)
    for i, (choice, color) in enumerate(zip("ABCD", COLORS, strict=True)):
        ox, oy, pitch = -7.7 + 4.4 * i, -3.6, 0.36
        axes = grid(plate, choice, (ox, oy), 5, 20, pitch)
        points = route(state, choice)
        physical = [(ox + x * pitch, oy + (y + 12) * pitch) for x, y in points]
        for p, q in zip(physical[:-1], physical[1:], strict=True):
            plate.strip(p, q, color=color, z=0.333, width=0.106)
        for j, ((x, y), ink) in enumerate(
            zip(points, (STEEL, color, BRASS), strict=True)
        ):
            stem = f"{choice}{j}"
            mark(plate, stem, axes, (x, y + 12), ink, keys=(stem + "x", stem + "y"))
            plate.measurements[stem + "y"]["start"] = -12
        plate.label((ox + 0.85, 4.23), f"PATH {choice}", size=0.37)
        plate.label((ox + 0.96, -4.48), "X 0 TO 5 / Y -12 TO 8", size=0.28)
    return plate


def doors(state: dict[str, int], near: bool) -> Plate:
    obs = Survey(
        "Near partition observation" if near else "Far partition and white tag",
        (2, 9, -10, 8) if near else (6, 14, -7, 7),
        theme="slate" if near else "limestone",
    )
    obs.axis("x", 2 if near else 6, 9 if near else 14)
    obs.axis("y", -10 if near else -7, 8 if near else 7)
    kx = "near_x" if near else "far_x"
    x = state[kx]
    keys = ("near0", "near1") if near else ("left0", "left1", "right0", "right1")
    edges = [state[k] for k in keys]
    bottom, top = (-9.4, 7.15) if near else (-6.2, 6.2)
    for a, b in zip((bottom, *edges[1::2]), (*edges[::2], top), strict=True):
        if a < b:
            obs.wall((x, a), (x, b), WOOD, thickness=0.09, height=0.73)
    obs.mark(kx, (x, bottom), color=BRASS, z=1.07)
    obs.read(kx, kx, "x", x)
    for field, h in zip(keys, edges, strict=True):
        obs.mark(field, (x, h), color=IVORY, z=1.05)
        obs.read(field, field, "y", h)
    obs.text(
        (x, top + 0.55), ("NEAR JAMB " if near else "FAR PARTITION ") + f"X={x}", z=1.09
    )
    if not near:
        tx, ty = state["tag_x"], state["tag_y"]
        obs.rect((tx + 0.37, ty), (1.1, 1.65), TEAL, height=0.39)
        obs.mark(
            "white_tag",
            (tx, ty),
            color=(249, 249, 246),
            label=f"WHITE TAG X={tx}",
            z=0.74,
        )
        obs.read("tag_x", "white_tag", "x", tx)
        obs.read("tag_y", "white_tag", "y", ty)
    return obs.plate


def mockup() -> Plate:
    obs = Survey("Spare visitor-gallery scale model", (-2, 7, -5, 5), theme="linen")
    for a, b in ((-4.6, -2), (-1, 1.36), (2.12, 4.6)):
        obs.wall((2, a), (2, b), WOOD, height=0.43)
    obs.rect((-0.91, -1), (1.42, 4.16), STEEL, height=0.37)
    obs.mark("red_tag", (4.12, 0), color=RUST)
    obs.text((-0.06, -4.52), "SPARE MODEL / RUST TAG", size=0.25)
    return obs.plate


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(
        NAMES,
        worlds,
        lambda variant: [
            paths(worlds[variant]),
            doors(worlds[variant], True),
            doors(worlds[variant], False),
            mockup(),
        ],
        answer,
    )

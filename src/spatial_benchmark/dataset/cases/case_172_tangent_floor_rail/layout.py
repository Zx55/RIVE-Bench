"""Measured geometry and physical observations for Tangent floor rail."""

from spatial_benchmark.dataset.authoring.room_survey import Survey
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout
from spatial_benchmark.dataset.authoring.mechanical_register import foil

from fractions import Fraction
from spatial_benchmark.dataset.authoring.room_survey import (
    BRASS,
    IVORY,
    STEEL,
    TEAL,
    WOOD,
)
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import PAINT

CASE_ID = "tangent_floor_rail"
PERMUTATION = "ACBD"
FIXTURE_LABELS = dict(zip("ABCD", ("I", "II", "III", "IV"), strict=True))
OPTIONS = {
    option: f"Table {FIXTURE_LABELS[key]}"
    for option, key in zip("ABCD", "ACBD", strict=True)
}

State = dict[str, int]
BASE = dict(
    orientation=0,
    socketX=4,
    socketY=4,
    loXA=-1,
    hiXA=0,
    loYA=3,
    hiYA=5,
    loXB=3,
    hiXB=6,
    loYB=3,
    hiYB=5,
    loXC=-7,
    hiXC=-6,
    loYC=5,
    hiYC=6,
    loXD=1,
    hiXD=3,
    loYD=6,
    hiYD=8,
    band=1,
)
TWIN = BASE | {"orientation": 1}
CONTROL_WORLDS = {
    "omit_view_1": TWIN,
    "omit_view_2": BASE | {"loXD": 0, "hiXD": 1, "hiYD": 6, "loYD": 5},
    "omit_view_3": BASE | {"band": 11},
}


def solve(state: State) -> str:
    sx, sy = state["socketX"], state["socketY"]
    vertical = state["orientation"] == 1
    r = Fraction(sx * sx + sy * sy, 2 * (sx if vertical else sy))
    run = Fraction(state["band"], 4)
    cx, cy = (r, Fraction(0)) if vertical else (Fraction(0), r)

    def clears(c: str) -> bool:
        extents = tuple(
            (state["lo" + axis + c], state["hi" + axis + c], center)
            for axis, center in (("X", cx), ("Y", cy))
        )
        nearest = sum(
            max(left - center, center - right, 0) ** 2
            for left, right, center in extents
        )
        farthest = sum(
            max(abs(left - center), abs(right - center)) ** 2
            for left, right, center in extents
        )
        return r > run and (farthest < (r - run) ** 2 or nearest > (r + run) ** 2)

    return "".join(c for c in "ABCD" if clears(c))


def starter(state: State) -> Plate:
    view = Survey("Installed track starter", (-3.1, 4.4, -3, 4.0), theme="clay")
    view.axis("x", -2, 4)
    view.rect((0, 0), (2.0, 2.0), WOOD, height=0.65)
    view.rect((0, 0), (1.72, 1.72), STEEL, height=0.24, foot=0.88)
    orientation = state["orientation"]
    end = (0.0, 3.25) if orientation else (3.25, 0.0)
    view.segment((0, 0), end, TEAL, width=0.31, height=1.15)
    for pos in (-0.73, 0.73):
        view.accent((pos, pos), BRASS)
    view.mark("starterCode", (orientation, -2.25), color=IVORY, z=0.43)
    view.text((2.6, -2.25), "0 HORIZONTAL / 1 VERTICAL", size=0.24)
    view.read("orientation", "starterCode", "x", orientation)
    return view.plate


def floor(state: State) -> Plate:
    view = Survey(
        "Fixed sockets and tabletop outlines", (-8.2, 7.2, -1.2, 9.1), theme="limestone"
    )
    view.axis("x", -8, 7)
    view.axis("y", -1, 9)
    view.rect((0, 0), (0.8, 0.8), STEEL, height=0.43)
    view.mark(
        "socket",
        (state["socketX"], state["socketY"]),
        color=BRASS,
        z=0.64,
        label="SOCKET",
        label_offset=(0.25, 0.45),
    )
    view.read("socketX", "socket", "x", state["socketX"])
    view.read("socketY", "socket", "y", state["socketY"])
    for c, tint in zip("ABCD", PAINT, strict=False):
        lx, rx, ly, ry = (state[prop + c] for prop in ("loX", "hiX", "loY", "hiY"))
        for a, b in (
            ((lx, ly), (rx, ly)),
            ((rx, ly), (rx, ry)),
            ((rx, ry), (lx, ry)),
            ((lx, ry), (lx, ly)),
        ):
            view.segment(a, b, tint, width=0.12, height=0.29)
        view.text(((lx + rx) / 2, (ly + ry) / 2), FIXTURE_LABELS[c], z=0.87, size=0.49)
        for prefix, x, y in (("lo", lx, ly), ("hi", rx, ry)):
            view.mark(prefix + c, (x, y), z=0.86)
            view.read(prefix + "X" + c, prefix + c, "x", x)
            view.read(prefix + "Y" + c, prefix + c, "y", y)
    return view.plate


def rail_width(state: State) -> Plate:
    view = Survey(
        "Rail section and fitted gauge", (-1.4, 2.4, -1.2, 1.9), theme="slate"
    )
    view.axis("x", -4, 8, values_per_tick=4)
    r = state["band"] / 4
    view.rect((0, 0.43), (2 * r, 0.68), TEAL, height=0.35)
    view.mark("center", (0, 0.42), color=IVORY, label="CENTERLINE", z=0.63)
    view.mark("rim", (r, 0.42), color=BRASS, z=0.63)
    view.read("band", "rim", "x", state["band"], ticks=4)
    return view.plate


def plates(state: State) -> list[Plate]:
    return [
        starter(state),
        floor(state),
        rail_width(state),
        foil(
            "Spare starter at storage bench",
            identity="VERTICAL TRACK / NOT ON FLOOR SOCKET",
            shape="fork",
            span=7.3,
            offsets=(-2.61, 1.33),
            theme=0,
        ),
    ]


def answer(state: State) -> str:
    return "".join(sorted(PERMUTATION["ABCD".index(c)] for c in solve(state)))


CONTROLS = {name: (state, answer(state)) for name, state in CONTROL_WORLDS.items()}


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(tuple(BASE), worlds, lambda variant: plates(worlds[variant]), answer)

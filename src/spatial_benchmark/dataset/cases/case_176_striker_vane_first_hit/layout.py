"""Measured geometry and physical observations for Striker vane first hit."""

from spatial_benchmark.dataset.authoring.room_survey import Survey
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout

from math import cos, pi, sin
from spatial_benchmark.dataset.authoring.room_survey import (
    BRASS,
    IVORY,
    STEEL,
    TEAL,
    WOOD,
)

CASE_ID = "striker_vane_first_hit"
PERMUTATION = "BACD"
FIXTURE_LABELS = dict(zip("ABCD", ("I", "II", "III", "IV"), strict=True))
OPTIONS = {
    option: f"Setup {FIXTURE_LABELS[key]}"
    for option, key in zip("ABCD", "BACD", strict=True)
}

State = dict[str, int]
VANES = (
    (((1, 6), (0, 0)), ((3, 4), (0, 0))),
    (((1, 9), (5, 4)), ((3, 4), (0, 0))),
    (((11, 4), (0, 0)), ((4, 5), (0, 0))),
    (((2, 4), (0, 0)), ((1, 6), (4, 4))),
)
BASE = {"reach": 7, "sense": 1}
for c, pair in zip("ABCD", VANES, strict=True):
    for name, pins in zip(("amber", "blue"), pair, strict=True):
        for j, (a, r) in enumerate(pins, 1):
            BASE[f"{c}{name}{j}a"] = a
            BASE[f"{c}{name}{j}r"] = r
TWIN = BASE | {"reach": 5}
CONTROL_WORLDS = {
    "omit_view_1": TWIN,
    "omit_view_2": BASE | {"Bamber1r": 6},
    "omit_view_3": BASE | {"Camber1a": 1},
}


def solve(s: State) -> str:
    def first(c: str, color: str) -> int:
        events = []
        for j in (1, 2):
            a = s[f"{c}{color}{j}a"]
            r = s[f"{c}{color}{j}r"]
            if a and 0 < r < s["reach"]:
                events.append(a * s["sense"] % 12)
        return min(events, default=12)

    return "".join(c for c in "ABCD" if first(c, "amber") < first(c, "blue") < 12)


def live_arm(s: State) -> Plate:
    view = Survey("Mounted striker arm", (-2.2, 9.7, -2.1, 4.4), theme="clay")
    view.axis("x", -2, 9)
    view.accent((0, 0.24), STEEL, radius=0.69)
    view.rect((s["reach"] / 2, 0.24), (s["reach"], 0.42), TEAL, height=0.31)
    view.mark("reach", (s["reach"], 0.24), label="ARM TIP", z=0.69)
    view.read("reach", "reach", "x", s["reach"])
    view.text((0.3, 1.49), "SEATED SQUARE ARBOR / ZERO")
    sense = s["sense"]
    view.segment((-2, 3.13), (2, 3.13), STEEL, width=0.42, height=0.35)
    view.arrow((-sense, 3.13), (sense, 3.13), BRASS)
    view.mark("sense", (sense, 3.13), z=0.52)
    view.read("sense", "sense", "x", sense)
    view.text((4.55, 3.13), "RIGHT ARROW = COUNTERCLOCKWISE", size=0.23)
    return view.plate


def index_rack(s: State, pair: str) -> Plate:
    view = Survey(
        f"Vane mounts {pair}",
        (-7.2, 7.2, -4.1, 4.4),
        theme="slate" if pair == "AB" else "clay",
    )
    center_y = 0.07
    amber = (247, 157, 61)
    blue = (64, 155, 233)
    for c, center_x in zip(pair, (-3.5, 3.5), strict=True):
        center = center_x, center_y
        view.accent(center, STEEL, radius=3.25)
        view.accent(center, (84, 96, 84), radius=3.09)
        for k in range(12):
            theta = k * pi / 6
            dx, dy = cos(theta), sin(theta)
            view.segment(
                (center_x + 0.38 * dx, center_y + 0.38 * dy),
                (center_x + 3.03 * dx, center_y + 3.03 * dy),
                WOOD,
                width=0.036,
                height=0.36,
            )
            for rt in (1, 3, 5, 7, 9):
                px, py = center_x + rt * 0.3 * dx, center_y + rt * 0.3 * dy
                view.rect((px, py), (0.051, 0.051), IVORY, height=0.017, foot=0.365)
        view.mark(c + "Center", center, z=0.50, color=IVORY)
        view.mark(c + "Ten", (center_x + 3, center_y), z=0.51, color=IVORY)
        view.text((center_x + 2.76, center_y - 0.42), "0° / 10", size=0.18, z=0.45)
        view.text((center_x, 3.72), f"FIXTURE {FIXTURE_LABELS[c]}", size=0.43)
        for color, tint in (("amber", amber), ("blue", blue)):
            for i in (1, 2):
                prefix = f"{c}{color}{i}"
                a, r = s[prefix + "a"], s[prefix + "r"]
                if r:
                    theta, rho = a * pi / 6, r * 0.3
                    x, y = center_x + rho * cos(theta), center_y + rho * sin(theta)
                    view.rect((x, y), (0.21, 0.21), WOOD, height=0.17, foot=0.41)
                    view.mark(prefix, (x, y), color=tint, z=0.62, size=0.083)
    view.text(
        (0, -3.81), "30° BETWEEN SPOKES / RADIAL TICKS AT 1, 3, 5, 7, 9", size=0.23
    )
    return view.plate


def parked_arm() -> Plate:
    view = Survey(
        "Storage cradle for a short striker arm", (-2.4, 8.0, -2.8, 3.5), theme="linen"
    )
    view.axis("x", -2, 7)
    view.rect((2.5, -0.32), (6.9, 1.7), WOOD, height=0.37)
    for x in (0.64, 4.42):
        view.rect((x, 0.16), (0.35, 1.24), STEEL, height=0.32, foot=0.59)
    view.rect((2.5, 0.26), (5.0, 0.49), TEAL, height=0.24, foot=0.94)
    view.plate.disk(view.xy(0, 0.26), 0.37, STEEL, z=1.22)
    view.plate.disk(view.xy(0, 0.26), 0.15, WOOD, z=1.26)
    view.text((1.61, 1.98), "SHORT STRIKER / ROUND SHAFT", size=0.33, z=0.60)
    view.rect((5.71, 2.48), (0.81, 0.53), BRASS, height=0.28)
    view.rect((6.42, -1.58), (0.62, 0.37), STEEL, height=0.43)
    return view.plate


def plates(s: State) -> list[Plate]:
    return [live_arm(s), index_rack(s, "AB"), index_rack(s, "CD"), parked_arm()]


def answer(state: State) -> str:
    return "".join(sorted(PERMUTATION["ABCD".index(c)] for c in solve(state)))


CONTROLS = {name: (state, answer(state)) for name, state in CONTROL_WORLDS.items()}


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(tuple(BASE), worlds, lambda variant: plates(worlds[variant]), answer)

"""Measured geometry and physical observations for Counter gear with gated green receptacle."""

from spatial_benchmark.dataset.authoring.room_survey import Survey
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout

from math import cos, pi, sin
from spatial_benchmark.dataset.authoring.mechanical_register import (
    RegisterReading,
    gear_face,
    register,
)
from spatial_benchmark.dataset.authoring.room_survey import (
    BRASS,
    IVORY,
    RUST,
    STEEL,
    TEAL,
    WOOD,
)

CASE_ID = "counter_gear_first_white"
PERMUTATION = "BCDA"
FIXTURE_LABELS = dict(zip("ABCD", ("I", "II", "III", "IV"), strict=True))
OPTIONS = {
    option: f"Setup {FIXTURE_LABELS[key]}"
    for option, key in zip("ABCD", "DABC", strict=True)
}

State = dict[str, int]
BASE = dict(
    sense=1,
    whitePeriod=12,
    greenPeriod=6,
    wA=8,
    gA=3,
    wB=2,
    gB=1,
    wC=8,
    gC=1,
    wD=10,
    gD=5,
    loA=3,
    hiA=9,
    stopA=19,
    loB=1,
    hiB=3,
    stopB=15,
    loC=5,
    hiC=17,
    stopC=19,
    loD=1,
    hiD=11,
    stopD=19,
)
TWIN = BASE | {"sense": -1}
CONTROL_WORLDS = {
    "omit_view_1": TWIN,
    "omit_view_2": BASE | {"gC": 2},
    "omit_view_3": BASE | {"stopD": 21},
}


def solve(s: State) -> str:
    def admitted(c: str) -> bool:
        sign = s["sense"]
        wp, gp = s["whitePeriod"], s["greenPeriod"]
        w = 2 * (s["w" + c] * sign % wp)
        g = s["g" + c] * sign % gp
        events = [2 * (g + k * gp) for k in range(wp // gp)]
        return (
            0 < w < s["stop" + c]
            and sum(max(0, s["lo" + c]) < t < min(w, s["hi" + c]) for t in events) == 1
        )

    return "".join(c for c in "ABCD" if admitted(c))


def coupled(s: State) -> Plate:
    rows = (
        RegisterReading("sense", "DRIVE DIRECTION / SIGNED", "rail"),
        RegisterReading("whitePeriod", "WHITE DRIVE TICKS PER TURN", "gear"),
        RegisterReading("greenPeriod", "GREEN DRIVE TICKS PER TURN", "gear"),
    )
    bounds = {r.key: (-2, 14) for r in rows}

    def connection(plate: Plate, p: State, center: tuple[float, float]) -> None:
        x, y = center
        gear_face(plate, (x - 1.9, y), 0.83, 12)
        gear_face(plate, (x + 1.9, y), 0.68, 9)
        sign = p["sense"]
        for wing in (-1, 1):
            plate.strip(
                (x - 1.8, y + 0.49 * wing),
                (x + 1.79, y - 0.42 * wing * sign),
                TEAL,
                width=0.11,
                z=0.82,
            )
        plate.label((x + 3.72, y), "SEATED BELT", size=0.29)
        plate.label((x - 4.1, y), "ACTIVE DRIVE", size=0.29)

    return register(
        "Working belt and two driven wheels",
        rows,
        s,
        bounds,
        note="+1 = FORWARD INDEX / -1 = REVERSE INDEX",
        fitting="square",
        illustration=connection,
    )


def pins(s: State) -> Plate:
    rows = tuple(
        RegisterReading(k + c, f"{FIXTURE_LABELS[c]} {name} STRIKE PHASE", "gear")
        for c in "ABCD"
        for k, name in (("w", "WHITE"), ("g", "GREEN"))
    )
    bounds = {r.key: (0, 12 if r.key[0] == "w" else 6) for r in rows}
    return register(
        "Strike pin index at the common start",
        rows,
        s,
        bounds,
        note="PHASE TICKS AT MOUNTED PINS / MATCH SETUP NUMBERS",
        theme=1,
    )


def timed(s: State) -> Plate:
    view = Survey("Receiving slots and stops", (-1.4, 12.0, -0.8, 7.1), theme="linen")
    view.axis("x", 0, 23, values_per_tick=2)
    for i, c in enumerate("ABCD"):
        y = 5.64 - i * 1.55
        a, b, t = (s[k + c] / 2 for k in ("lo", "hi", "stop"))
        view.text((-0.75, y), FIXTURE_LABELS[c], size=0.43)
        view.rect((5.43, y), (10.9, 0.37), STEEL, height=0.18)
        view.rect(((a + b) / 2, y), (b - a, 0.36), TEAL, height=0.23, foot=0.39)
        view.rect((t, y), (0.28, 0.61), RUST, height=0.31)
        for key, x, color in (("lo", a, IVORY), ("hi", b, IVORY), ("stop", t, BRASS)):
            tag = key + c
            view.mark(tag, (x, y), color=color, z=0.67)
            view.read(tag, tag, "x", s[tag], ticks=2)
    view.text((5.37, 6.59), "GREEN SLOT / ORANGE HARD STOP", size=0.39)
    return view.plate


def parked_belt() -> Plate:
    view = Survey(
        "Straight indexing belt on storage pegs", (-6.6, 6.5, -4, 4.2), theme="slate"
    )
    view.rect((0, 0.2), (9.4, 5.0), WOOD, height=0.33)
    left, right = -2.36, 2.34
    radius = 1.08
    for y in (-radius, radius):
        view.segment((left, y), (right, y), TEAL, width=0.24, height=0.71)
    for x, turn in ((left, pi / 2), (right, -pi / 2)):
        points = [
            (x + radius * cos(turn + j * pi / 12), radius * sin(turn + j * pi / 12))
            for j in range(13)
        ]
        for a, b in zip(points, points[1:]):
            view.segment(a, b, TEAL, width=0.24, height=0.71)
        view.rect((x, 0), (0.42, 0.55), BRASS, height=0.68, foot=0.48)
        view.accent((x, 0), STEEL, radius=0.31)
    view.text((0.14, 2.56), "STRAIGHT SPARE BELT", size=0.43, z=0.60)
    view.rect((4.66, -2.89), (0.77, 0.53), STEEL, height=0.37)
    return view.plate


def plates(s: State) -> list[Plate]:
    return [coupled(s), pins(s), timed(s), parked_belt()]


def answer(state: State) -> str:
    return "".join(sorted(PERMUTATION["ABCD".index(c)] for c in solve(state)))


CONTROLS = {name: (state, answer(state)) for name, state in CONTROL_WORLDS.items()}


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(tuple(BASE), worlds, lambda variant: plates(worlds[variant]), answer)

"""Measured geometry and physical observations for Fork latch intersection."""

from spatial_benchmark.dataset.authoring.room_survey import Survey
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout
from spatial_benchmark.dataset.authoring.mechanical_register import foil

from spatial_benchmark.dataset.authoring.room_survey import (
    BRASS,
    IVORY,
    RUST,
    STEEL,
    TEAL,
)

CASE_ID = "fork_latch_intersection"
PERMUTATION = "CBAD"
FIXTURE_LABELS = dict(zip("ABCD", ("I", "II", "III", "IV"), strict=True))
OPTIONS = {
    option: f"Setup {FIXTURE_LABELS[key]}"
    for option, key in zip("ABCD", "CBAD", strict=True)
}

State = dict[str, int]
BASE = dict(
    lane=0,
    reach=1,
    latchA=0,
    latchB=0,
    latchC=3,
    latchD=0,
    footA=2,
    inA=0,
    outA=9,
    footB=7,
    inB=0,
    outB=9,
    footC=2,
    inC=0,
    outC=10,
    footD=-6,
    inD=0,
    outD=9,
    height=4,
)
TWIN = BASE | {"lane": 3}
CONTROL_WORLDS = {
    "omit_view_1": TWIN,
    "omit_view_2": BASE | {"footB": 3},
    "omit_view_3": BASE | {"height": 1},
}


def solve(p: State) -> str:
    return "".join(
        c
        for c in "ABCD"
        if p["in" + c] < p["foot" + c] + p["height"] < p["out" + c]
        and abs(p["lane"] - p["latch" + c]) < p["reach"]
    )


def lanes(p: State) -> Plate:
    view = Survey("Live guide and latch lanes", (-2.6, 6.1, -3.3, 3.1), theme="clay")
    view.axis("x", -2, 5)
    for i, c in enumerate("ABCD"):
        y = 0.91 - i * 0.80
        x = p["latch" + c]
        view.rect((1.7, y), (5.4, 0.33), STEEL, height=0.15)
        view.rect((x, y), (0.41, 0.49), RUST, height=0.29)
        tag = "latch" + c
        view.mark(tag, (x, y), z=0.59)
        view.read(tag, tag, "x", x)
        view.text((-1.68, y), FIXTURE_LABELS[c], size=0.33)
    view.rect((p["lane"], 2.17), (0.52, 0.61), TEAL, height=0.33)
    view.mark("lane", (p["lane"], 2.17), label="FITTED GUIDE", z=0.64)
    view.read("lane", "lane", "x", p["lane"])
    view.segment((0, -2.4), (p["reach"], -2.4), RUST, width=0.15, height=0.41)
    view.mark("reach", (p["reach"], -2.4), label="CONTACT REACH", z=0.52)
    view.read("reach", "reach", "x", p["reach"])
    return view.plate


def ramps(p: State) -> Plate:
    view = Survey(
        "Bay posts and rising guide profiles",
        (-7.6, 15.2, -1.1, 10.4),
        theme="limestone",
    )
    view.axis("x", -7, 15)
    for i, c in enumerate("ABCD"):
        y = 7.78 - i * 2.39
        foot, left, right = (p[k + c] for k in ("foot", "in", "out"))
        view.text((-7.1, y + 0.48), FIXTURE_LABELS[c], size=0.34)
        view.segment((-7.2, y), (foot, y), TEAL, width=0.10, height=0.35)
        view.segment((foot, y), (foot + 6, y + 1.08), TEAL, width=0.10, height=0.35)
        view.segment(
            (foot + 6, y + 1.08), (14.6, y + 1.08), TEAL, width=0.11, height=0.35
        )
        for x in (left, right):
            view.rect((x, y + 0.38), (0.21, 1.09), STEEL, height=0.21)
        for key, x, h in (
            ("foot", foot, y),
            ("in", left, y + 0.61),
            ("out", right, y + 0.61),
        ):
            tag = key + c
            view.mark(tag, (x, h), color=IVORY if key == "foot" else BRASS, z=0.55)
            view.read(tag, tag, "x", x)
    view.text((3.1, 9.58), "GUIDE RISE: 1 HEIGHT UNIT PER TRAVEL UNIT", size=0.31)
    return view.plate


def gauge(p: State) -> Plate:
    view = Survey(
        "Section of the upward-only latch", (-2.3, 5.0, -1.2, 6.6), theme="slate"
    )
    view.axis("y", 0, 6)
    h = p["height"]
    view.rect((2.38, h / 2), (0.42, h), STEEL, height=0.4)
    view.rect((1.66, h), (1.89, 0.29), RUST, height=0.45)
    view.mark("height", (0.76, h), label="ORANGE LATCH", z=0.72)
    view.read("height", "height", "y", h)
    view.arrow((0.75, 0.8), (0.75, max(1.05, h - 0.24)), TEAL)
    view.text((2.1, 5.87), "UPWARD TRIP / LEVEL RAIL ZERO")
    return view.plate


def plates(p: State) -> list[Plate]:
    return [
        lanes(p),
        ramps(p),
        gauge(p),
        foil(
            "Detached replacement fork guide",
            identity="SPARE GUIDE / KEY OUT OF RECEIVER",
            shape="fork",
            span=7.1,
            offsets=(-2.1, 1.7),
            theme=0,
        ),
    ]


def answer(state: State) -> str:
    return "".join(sorted(PERMUTATION["ABCD".index(c)] for c in solve(state)))


CONTROLS = {name: (state, answer(state)) for name, state in CONTROL_WORLDS.items()}


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(tuple(BASE), worlds, lambda variant: plates(worlds[variant]), answer)

"""Frozen survey geometry for both ends of the stripe on the round kiosk."""

from math import cos, pi, sin

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.room_survey import (
    BRASS,
    IVORY,
    RUST,
    STEEL,
    STONE,
    TEAL,
    WOOD,
    Survey,
)
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout

CASE_ID = "curved_kiosk_stripe"
TITLE = "Both ends of the stripe on the round kiosk"
QUESTION = "From which floor position can you see both white ends of the stripe on the opaque round kiosk? The eyes and stripe are at the same height. Choose one."
OPTIONS = {"A": "Position A", "B": "Position B", "C": "Position C", "D": "Position D"}
QUERY = "room_curved_kiosk_stripe"
NAMES = (
    "px",
    "py",
    "qx",
    "qy",
    "radius",
    "ax",
    "ay",
    "bx",
    "by",
    "cx",
    "cy",
    "dx",
    "dy",
)
BASE = {
    "px": 5,
    "py": 0,
    "qx": 0,
    "qy": 5,
    "radius": 5,
    "ax": 8,
    "ay": 8,
    "bx": 12,
    "by": 2,
    "cx": 3,
    "cy": 12,
    "dx": -7,
    "dy": 10,
}
TWIN = BASE | {"px": -5}
CONTROLS = {
    name: (BASE | changes, label)
    for name, changes, label in [
        ("stripe_moved", {"px": 0, "py": -5, "qx": 5, "qy": 0, "by": -9}, "B"),
        ("line_move", {"ax": 3, "cx": 8}, "C"),
    ]
}


def answer(s: dict[str, int]) -> str:
    r = s["radius"] ** 2
    out = ""
    for k in "abcd":
        x, y = s[k + "x"], s[k + "y"]
        if r < s["px"] * x + s["py"] * y and r < s["qx"] * x + s["qy"] * y:
            out += k.upper()
    return out


def body(obs: Survey, r: int) -> None:
    obs.accent((0, 0), STEEL, radius=r * obs.scale)
    obs.plate.disk(obs.xy(0, 0), (r - 0.14) * obs.scale, TEAL, z=0.282)
    obs.rect((0.17, -1.48), (1.51, 0.82), WOOD, height=0.21)
    for x in (-0.19, 0.19, 0.57):
        obs.rect((x, -1.54), (0.13, 0.51), RUST, height=0.07, foot=0.44)
    obs.mark("center", (0, 0), color=BRASS, size=0.12, z=0.57)


def end_view(s: dict[str, int], end: bool) -> Plate:
    name = "q" if end else "p"
    obs = Survey(
        "North kiosk end, tape and fixed three-slotted plinth"
        if end
        else "Other stripe end and the same plinth",
        (-6.15, 6.15, -2.61, 6.1) if end else (-6.15, 6.15, -3.11, 2.95),
        theme="slate" if end else "clay",
    )
    obs.axis("x", -5, 5)
    obs.axis("y", -2, 5 if end else 2)
    body(obs, s["radius"])
    r = s["radius"]
    for i in range(11):
        angle = (
            (i * 4.6 + 42 if end else i * 4.6 if s["px"] > 0 else 180 - i * 4.6)
            * pi
            / 180
        )
        nxt = angle + (4.66 if end or s["px"] > 0 else -4.66) * pi / 180
        obs.segment(
            (r * cos(angle), r * sin(angle)),
            (r * cos(nxt), r * sin(nxt)),
            WOOD,
            width=0.13,
            height=0.48,
        )
    x, y = s[name + "x"], s[name + "y"]
    obs.mark(name, (x, y), color=IVORY, z=0.61, label="END")
    obs.read(name + "x", name, "x", x)
    obs.read(name + "y", name, "y", y)
    if end:
        obs.segment((0, 0), (5, 0), STONE, width=0.052, height=0.429)
        obs.mark("rim", (r, 0), color=BRASS, z=0.6)
        obs.read("radius", "rim", "x", r)
    obs.text((-0.05, -2.17), "THREE-SLOT PLINTH", size=0.28, z=0.66)
    return obs.plate


def lineup(s: dict[str, int]) -> Plate:
    obs = Survey(
        "Actual visitor positions around the round kiosk",
        (-8, 13, -0.8, 13),
        theme="linen",
    )
    obs.axis("x", -7, 12)
    obs.axis("y", 0, 12)
    body(obs, s["radius"])
    for k, color in zip("abcd", (WOOD, RUST, TEAL, STEEL), strict=True):
        x, y = s[k + "x"], s[k + "y"]
        obs.accent((x, y), color, radius=0.26)
        obs.mark(k, (x, y), color=IVORY, label=k.upper())
        obs.read(k + "x", k, "x", x)
        obs.read(k + "y", k, "y", y)
    return obs.plate


def plates(s: dict[str, int]) -> list[Plate]:
    extra = Survey(
        "Fluted elliptical prop displayed in the alcove", (-7, 7, -5, 5), theme="slate"
    )
    for i in range(26):
        a = 2 * pi * i / 26
        side = 1 + 0.14 * sin(5 * a)
        extra.accent((5 * side * cos(a), 3.3 * side * sin(a)), WOOD, radius=0.31)
    extra.rect((0, 0), (7.26, 4.8), TEAL, height=0.34)
    return [end_view(s, False), end_view(s, True), lineup(s), extra.plate]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(NAMES, worlds, lambda variant: plates(worlds[variant]), answer)

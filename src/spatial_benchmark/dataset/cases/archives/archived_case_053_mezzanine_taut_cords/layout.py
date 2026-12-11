"""Frozen survey geometry for taut cords below a sloping two-flight mezzanine."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.room_survey import (
    BRASS,
    RUST,
    STEEL,
    STONE,
    WOOD,
    Survey,
)
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout

CASE_ID = "mezzanine_taut_cords"
TITLE = "Taut cords below a sloping two-flight mezzanine"
QUESTION = "Which taut cords can join their pictured anchors without touching either flight above them? Choose all that apply."
OPTIONS = {"A": "Cord A", "B": "Cord B", "C": "Cord C", "D": "Cord D"}
QUERY = "room_mezzanine_taut_cords"
NAMES = ("start", "join", "end", "al", "ar", "bl", "br", "cl", "cr", "dl", "dr")
BASE = {
    "start": 10,
    "join": 5,
    "end": 8,
    "al": 7,
    "ar": 6,
    "bl": 6,
    "br": 2,
    "cl": 3,
    "cr": 8,
    "dl": 2,
    "dr": 6,
}
TWIN = BASE | {"join": 4}
CONTROLS = {
    name: (BASE | changes, label)
    for name, changes, label in [
        ("low_approach", {"start": 5}, "D"),
        ("raised_far", {"end": 10}, "BCD"),
    ]
}


def answer(s: dict[str, int]) -> str:
    z0, j, z1 = (s[key] for key in NAMES[:3])
    out = ""
    for k in "abcd":
        a, b = s[k + "l"], s[k + "r"]
        if 4 * a < 3 * z0 + j and 5 * a + 3 * b < 8 * j and 6 * b < j + 5 * z1:
            out += k.upper()
    return out


def flight(s: dict[str, int], right: bool) -> Plate:
    obs = Survey(
        "Right flight beyond the common support"
        if right
        else "Left flight ending on the common support",
        (3, 11.0, 0, 11.0) if right else (-0.6, 5.55, 0, 11.0),
        theme="linen" if right else "slate",
    )
    obs.axis("x", 4, 10) if right else obs.axis("x", 0, 4)
    obs.axis("y", 0, 10)
    a, b = (
        ((4, s["join"]), (10, s["end"])) if right else ((0, s["start"]), (4, s["join"]))
    )
    from math import hypot

    dx, dy = b[0] - a[0], b[1] - a[1]
    width = 0.46
    t = width / (2 * obs.scale * hypot(dx, dy))
    lower_edge_start = a[0] - t * dy, a[1] + t * dx
    lower_edge_end = b[0] - t * dy, b[1] + t * dx
    obs.segment(lower_edge_start, lower_edge_end, WOOD, width=width, height=0.52)
    obs.segment((a[0], a[1] + 1.2), (b[0], b[1] + 1.2), STEEL, width=0.105, height=0.41)
    for i in range(1, 6):
        x, y = tuple(x + i / 6 * (y - x) for x, y in zip(a, b, strict=True))
        obs.segment((x, y + 0.11), (x, y + 1.2), STEEL, width=0.056, height=0.47)
    for k, (x, y) in zip(
        ("joint", "far") if right else ("near", "joint"), (a, b), strict=True
    ):
        obs.mark(k, (x, y), color=BRASS, z=0.63)
        if k == "joint":
            obs.rect((x, y + 0.42), (0.40, 0.83), RUST, height=0.29)
        if not right or k == "far":
            obs.read({"near": "start", "joint": "join", "far": "end"}[k], k, "y", y)
    return obs.plate


def anchors(s: dict[str, int]) -> Plate:
    obs = Survey(
        "Two named anchor columns on the wall behind the landing",
        (0, 10, 0, 9),
        theme="clay",
    )
    obs.axis("y", 0, 8)
    obs.axis("x", 1, 9)
    for x in (1, 9):
        obs.rect((x, 4.4), (0.42, 7.9), STEEL, height=0.34)
    tones = ((202, 147, 63), (70, 150, 146), (155, 110, 177), (99, 143, 191))
    for k, c in zip("abcd", tones, strict=True):
        for side, x in zip("lr", (1, 9), strict=True):
            key = k + side
            y = s[key]
            if sum(s[other + side] == y for other in "abcd") > 1:
                x += -0.14 if k == "a" else 0.14
            obs.mark(key, (x, y), color=c, z=0.64)
            obs.text((x - (0.42 if side == "r" else -0.42), y), k.upper(), size=0.29)
            obs.read(key, key, "y", y)
    return obs.plate


def plates(s: dict[str, int]) -> list[Plate]:
    extra = Survey(
        "Looking along the handrail in front of the landing",
        (0, 9, 0, 10),
        theme="linen",
    )
    extra.segment((1, 4), (8, 9), WOOD, width=0.27, height=0.63)
    for i in range(4):
        x = 1.5 + 2 * i
        extra.segment(
            (x, 4 + (x - 1) * 5 / 7), (x, 0.7), STEEL, width=0.094, height=0.43
        )
    extra.rect((3.5, 0.8), (6.29, 0.44), STONE, height=0.43)
    return [flight(s, False), flight(s, True), anchors(s), extra.plate]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(NAMES, worlds, lambda variant: plates(worlds[variant]), answer)

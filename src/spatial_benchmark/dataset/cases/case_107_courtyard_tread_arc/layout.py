"""Frozen survey geometry for reconstruct the curved wheel track in the courtyard."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.room_survey import (
    BRASS,
    IVORY,
    STEEL,
    TEAL,
    WOOD,
    Survey,
)
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout

CASE_ID = "courtyard_tread_arc"
TITLE = "Reconstruct the curved wheel track in the courtyard"
QUESTION = "Which marked cap centres does the outside wheel cover along the lower half of the circular turn? The blue chalk stripe follows the marked centre of that wheel. Choose all that apply."
OPTIONS = {"A": "Cap A", "B": "Cap B", "C": "Cap C", "D": "Cap D"}
QUERY = "room_courtyard_tread_arc"
NAMES = ("outer_y", "mid_y", "tread", "ax", "ay", "bx", "by", "cx", "cy", "dx", "dy")
BASE = {
    "outer_y": 4,
    "mid_y": 0,
    "tread": 11,
    "ax": 1,
    "ay": 3,
    "bx": 4,
    "by": 2,
    "cx": 7,
    "cy": 1,
    "dx": 4,
    "dy": -2,
}
TWIN = BASE | {"tread": 5}
CONTROLS = {
    name: (BASE | changes, label)
    for name, changes, label in [
        ("narrower_arc", {"mid_y": 1}, "ABC"),
        ("cap_reposition", {"by": 0}, "ABC"),
    ]
}


def answer(s: dict[str, int]) -> str:
    b, m, w = (s[k] for k in NAMES[:3])
    d = 2 * (b - m)
    center = b * b + 16 - m * m
    radius = center - m * d
    low, hi = 10 * radius - w * d, 10 * radius + w * d
    out = ""
    for k in "abcd":
        x, y = s[k + "x"], s[k + "y"]
        test = 100 * (((x - 4) * d) ** 2 + (y * d - center) ** 2)
        if y * d < center and max(low, 0) ** 2 < test < hi**2:
            out += k.upper()
    return out


def patches(s: dict[str, int]) -> Plate:
    obs = Survey(
        "Three matched patches of blue chalk at the hedge",
        (-1, 10, -1, 6),
        theme="limestone",
    )
    obs.axis("y", 0, 5)
    obs.axis("x", 0, 8)
    for i, (x, h) in enumerate(((0, s["outer_y"]), (4, s["mid_y"]), (8, s["outer_y"]))):
        obs.segment((x - 0.4, h), (x + 0.4, h), TEAL, width=0.12)
        obs.mark("mark" + str(i), (x, h), color=(51, 126, 199), z=0.39)
        if i < 2:
            obs.read(("outer_y", "mid_y")[i], "mark" + str(i), "y", h)
    obs.rect((2.2, 4), (2.2, 1.61), TEAL, height=0.73)
    obs.rect((6.18, 3.4), (2.2, 1.61), TEAL, height=0.86)
    obs.rect((4, -0.69), (1.17, 0.31), WOOD, height=0.39)
    return obs.plate


def wheel(s: dict[str, int]) -> Plate:
    obs = Survey(
        "Mounted tread width measured at the blue chalk applicator",
        (-1.65, 1.65, -0.85, 1.35),
        theme="slate",
    )
    obs.axis("x", 0, 13, values_per_tick=10)
    w = s["tread"] / 10
    obs.rect((0, 0.3), (2 * w, 0.71), STEEL, height=0.26)
    for r in (-0.18, 0.01, 0.20, 0.39, 0.58):
        obs.segment((-w, r), (w, r), WOOD, width=0.093, height=0.54)
    obs.segment((0, -0.14), (0, 0.7), TEAL, width=0.122, height=0.6)
    obs.mark("rim", (w, 0.3), color=BRASS, z=0.66)
    obs.read("tread", "rim", "x", s["tread"], ticks=10)
    obs.text((0, 0.93), "BLUE STRIPE")
    return obs.plate


def caps(s: dict[str, int]) -> Plate:
    obs = Survey(
        "The surveyed cap centres on the lower courtyard tiles",
        (-0.67, 8.67, -2.67, 4.27),
        theme="clay",
    )
    obs.axis("x", 0, 8)
    obs.axis("y", -2, 4)
    for k in "abcd":
        x, y = s[k + "x"], s[k + "y"]
        obs.accent((x, y), STEEL, radius=0.2)
        obs.mark(k, (x, y), color=IVORY, label=k.upper())
        obs.read(k + "x", k, "x", x)
        obs.read(k + "y", k, "y", y)
    obs.rect((7.26, 3.31), (1.73, 1.06), WOOD, height=0.57)
    obs.rect((1.24, -0.7), (1.01, 1.26), TEAL, height=0.47)
    return obs.plate


def plates(s: dict[str, int]) -> list[Plate]:
    spare = Survey(
        "Scribed rail on the fixed garden swing", (-1, 9, -2, 5.5), theme="linen"
    )
    for i in range(14):
        x = i * 0.47 + 0.42
        y = 0.39 + 0.075 * (x - 3.5) ** 2
        spare.rect((x, y), (0.55, 0.105), STEEL, height=0.22)
    spare.rect((8.18, 3.1), (0.86, 1.59), WOOD, height=0.67)
    return [patches(s), wheel(s), caps(s), spare.plate]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(NAMES, worlds, lambda variant: plates(worlds[variant]), answer)

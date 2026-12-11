"""Reconstruct a stage lamp from shadow pins and check flag envelopes."""

from fractions import Fraction as F

from spatial_benchmark.dataset.authoring.optics_survey import (
    BRASS,
    IVORY,
    RUST,
    SHADOW,
    STEEL,
    WOOD,
    OpticalSurvey,
    spare_plate,
)
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout

CASE_ID = "lamp_pin_calibration_shade"
TITLE = "Lamp Pin Calibration Shade"
DISPLAY = "BACD"
BASE = dict(
    p1=-8,
    h1=2,
    f1=-12,
    p2=14,
    h2=3,
    f2=20,
    lo=-1,
    hi=12,
    al=-12,
    ah=-8,
    bl=-2,
    bh=2,
    cl=10,
    ch=14,
    dl=16,
    dh=22,
)
TWIN = BASE | {"lo": 4, "hi": 14}
CONTROLS = {
    "spare_shade": (TWIN, "CD"),
    "alternate_with_pin_one": (BASE | {"p2": 12, "h2": 3, "f2": 24}, "ACD"),
    "alternate_with_pin_two": (BASE | {"p1": -4, "h1": 2, "f1": -10}, "ABC"),
}


def answer(s: dict[str, int]) -> str:
    a = F(s["p1"] - s["f1"], s["h1"])
    b = F(s["p2"] - s["f2"], s["h2"])
    height = F(s["f2"] - s["f1"], a - b)
    lamp = s["f1"] + a * height
    out = []
    for c, display in zip("abcd", DISPLAY, strict=True):
        pts = [s[c + end] for end in "lh"]
        projected = [x + F(4, height) * (lamp - x) for x in pts]
        if all(s["lo"] < x < s["hi"] for x in projected):
            out.append(display)
    return "".join(sorted(out))


def pin(s: dict[str, int], i: int) -> Plate:
    p = OpticalSurvey(
        f"RAISED SHADE / PIN {i}",
        (-8, 13, -2, 6),
        x_ticks=2,
        theme="slate" if i == 1 else "clay",
    )
    pinx, height, shadowx = s[f"p{i}"], s[f"h{i}"], s[f"f{i}"]
    p.rect((2.3, -0.49), (19.4, 0.82), WOOD, height=0.19)
    p.rail((-7 * 2, 0), (12 * 2, 0), BRASS, width=0.09)
    p.rect((pinx / 2, height / 2), (0.25, height), STEEL, height=0.32, foot=0.52)
    p.plate.disk(p.xy(pinx / 2, height), 0.22, IVORY, z=0.73)
    shadow_start, shadow_end = sorted((pinx / 2, shadowx / 2))
    p.rect(
        ((shadow_start + shadow_end) / 2, 0.18),
        (shadow_end - shadow_start, 0.29),
        SHADOW,
        height=0.09,
        foot=0.68,
    )
    p.witness(f"pin{i}", (pinx, height), x=f"p{i}", y=f"h{i}", label="Pin tip", z=1.18)
    p.witness(f"f{i}", (shadowx, 0), x=f"f{i}", label="Shadow tip", z=1.18)
    p.text((5.2, 4.50), "Pin and floor section", size=0.28)
    return p.plate


def shade(s: dict[str, int]) -> Plate:
    p = OpticalSurvey(
        "FITTED SHADE / SLOT AT Z=4", (-4, 11, 0, 7), x_ticks=2, theme="linen"
    )
    lo, hi = s["lo"] / 2, s["hi"] / 2
    p.rect((3.5, 3.37), (13.5, 2.66), STEEL, height=0.27)
    p.rect(((lo + hi) / 2, 3.41), (hi - lo, 0.78), SHADOW, height=0.05, foot=0.57)
    for x in (-2.65, 9.4):
        p.rect((x, 3.38), (0.44, 1.21), BRASS, height=0.48)
    p.witness("lo", (s["lo"], 3.41), x="lo", z=1.18)
    p.witness("hi", (s["hi"], 3.41), x="hi", z=1.18)
    p.text((3.52, 4.71), "Fitted bay / double pin", size=0.30)
    return p.plate


def flags(s: dict[str, int]) -> Plate:
    p = OpticalSurvey("STAGE FLOOR / FLAGS", (-8, 13, 0, 8), x_ticks=2, theme="clay")
    for c, display, y in zip("abcd", DISPLAY, (2.8, 4.55, 2.85, 4.50), strict=True):
        lo, hi = s[c + "l"] / 2, s[c + "h"] / 2
        p.rect(((lo + hi) / 2, y), (hi - lo, 0.71), RUST, height=0.10, foot=0.33)
        for end in "lh":
            p.witness(c + end, (s[c + end], y), x=c + end, z=1.18)
        p.text(((lo + hi) / 2, y + 0.68), display, size=0.34)
    p.rail((-7.5 * 2, 1.37), (12.4 * 2, 1.37), WOOD, width=0.24)
    return p.plate


def plates(s: dict[str, int]) -> list[Plate]:
    return [
        pin(s, 1),
        pin(s, 2),
        shade(s),
        flags(s),
        spare_plate("SPARE STAGE SHADE", "Single-key bench stock", fixture="mask"),
    ]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(tuple(BASE), worlds, lambda v: plates(worlds[v]), answer)

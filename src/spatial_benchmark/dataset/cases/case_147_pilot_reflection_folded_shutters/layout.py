"""Recover a hidden diagonal mirror from its reflected pilot and trace both legs."""

from fractions import Fraction as F
from typing import TypeAlias

from spatial_benchmark.dataset.authoring.optics_survey import (
    BRASS,
    IVORY,
    LIGHT,
    SILVER,
    STEEL,
    WOOD,
    OpticalSurvey,
    spare_plate,
)
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout
from spatial_benchmark.dataset.authoring.workshop_fixture.marking import COLORS

CASE_ID = "pilot_reflection_folded_shutters"
State: TypeAlias = dict[str, int]
NAMES = (
    "emX",
    "emY",
    "pilotX",
    "spotY",
    "entryLo",
    "entryHi",
    "exitLo",
    "exitHi",
    "mirrorLo",
    "mirrorHi",
    *(name + c for c in "ABCD" for name in ("eye", "tag")),
)
COMMON = dict(
    zip(
        NAMES,
        (12, 12, 6, 0, -4, 4, 8, 16, -12, 9, -2, 20, 0, 6, 2, 11, 8, 9),
        strict=True,
    )
)


def from_installed_offset(k: int) -> State:
    # The sensor samples the real upper pilot's reflected beam. Its recorded
    # coordinate comes from the virtual emitter under the actual installation.
    height = F(COMMON["pilotX"] * (COMMON["emX"] - k), COMMON["emY"] + k)
    if height.denominator != 1:
        raise ValueError("The pilot spot must fall on the visible registered ticks.")
    return COMMON | {"spotY": int(height)}


BASE = from_installed_offset(6)
TWIN = from_installed_offset(24)
CONTROLS = {
    "other_pilot": (TWIN, "BC"),
    "other_emitter": (BASE | {"emX": 18}, "C"),
    "different_eye_D": (BASE | {"eyeD": 4}, "ACD"),
    "wide_entry": (BASE | {"entryHi": 9}, "ACD"),
    "wide_exit": (BASE | {"exitLo": 5}, "ABC"),
    "short_pane": (BASE | {"mirrorHi": 4}, "C"),
}


def reflector(s: State) -> F:
    return F(
        s["pilotX"] * s["emX"] - s["spotY"] * s["emY"],
        s["pilotX"] + s["spotY"],
    )


def crossings(s: State, c: str) -> tuple[F, F, F]:
    k = reflector(s)
    eye, tag = s["eye" + c], s["tag" + c]
    run, rise = 20 + k, tag - k - eye
    relative = rise / run
    hit = (k + eye) / (1 - relative) - k
    return eye + relative * 4, k + eye + relative * (10 + k), hit


def answer(s: State, *, omit: str = "") -> str:
    accepted = []
    for c in "ABCD":
        near, far, hit = crossings(s, c)
        if all(
            s[prefix + "Lo"] < x < s[prefix + "Hi"] or prefix == omit
            for prefix, x in (("entry", near), ("exit", far), ("mirror", hit))
        ):
            accepted.append(c)
    return "".join(accepted)


def pilot_emitter(s: State) -> Plate:
    p = OpticalSurvey(
        "UPPER PILOT / REGISTERED TEST EYE AND EMITTER", (-3, 16, -4, 16), theme="slate"
    )
    p.rect((0, 0), (1.07, 0.8), STEEL, height=0.33)
    p.mark("testEye", (0, 0), color=IVORY, label="TEST EYE", z=0.68)
    x, y = s["emX"], s["emY"]
    p.rect((x, y), (1.76, 1.52), WOOD, height=0.33)
    p.witness("emitter", (x, y), x="emX", y="emY", label="EMITTER", color=LIGHT, z=0.78)
    return p.plate


def detector(s: State) -> Plate:
    p = OpticalSurvey(
        "UPPER PILOT CARD / REFLECTED SPOT", (-2, 12, -6, 6), theme="linen"
    )
    x, y = s["pilotX"], s["spotY"]
    p.wall((x, -5), (x, 5), SILVER, thickness=0.16, height=0.33)
    p.rect((x, -4.68), (1.60, 0.65), WOOD, height=0.32)
    p.rect((x, 4.68), (1.60, 0.65), WOOD, height=0.32)
    p.witness("pilot", (x, y), x="pilotX", y="spotY", color=LIGHT, label="SPOT", z=0.76)
    return p.plate


def task_stations(s: State) -> Plate:
    p = OpticalSurvey(
        "LOWER EYES X=0 AND TAGS Y=20 / SHARED PLAN", (-4, 27, -6, 24), theme="clay"
    )
    p.rail((0, -4), (0, 9), STEEL, width=0.12)
    p.rail((5, 20), (22, 20), STEEL, width=0.14)
    for c, color in zip("ABCD", COLORS, strict=True):
        y, x = s["eye" + c], s["tag" + c]
        p.accent((0, y), color, radius=0.23)
        p.rect((x, 20), (0.69, 1.07), color, height=0.26)
        p.witness(
            "eye" + c, (0, y), y="eye" + c, label=c, color=IVORY, offset=(0.28, 0.08)
        )
        p.witness(
            "tag" + c, (x, 20), x="tag" + c, label=c, color=IVORY, offset=(0.15, 0.26)
        )
    return p.plate


def entry(s: State) -> Plate:
    p = OpticalSurvey("ENTRY SHUTTER / X=4", (-2, 10, -10, 12), theme="slate")
    low, high = s["entryLo"], s["entryHi"]
    p.wall((4, -9.6), (4, low), STEEL, thickness=0.10, height=0.42)
    p.wall((4, high), (4, 11.6), STEEL, thickness=0.10, height=0.42)
    for k, y in (("entryLo", low), ("entryHi", high)):
        p.witness(k, (4, y), y=k, z=0.86)
    return p.plate


def exit(s: State) -> Plate:
    p = OpticalSurvey("EXIT SHUTTER / Y=10", (-1, 24, 4, 16), theme="linen")
    low, high = s["exitLo"], s["exitHi"]
    p.wall((-0.56, 10), (low, 10), STEEL, thickness=0.10, height=0.42)
    p.wall((high, 10), (23.55, 10), STEEL, thickness=0.10, height=0.42)
    for k, x in (("exitLo", low), ("exitHi", high)):
        p.witness(k, (x, 10), x=k, z=0.86)
    return p.plate


def mirror_limits(s: State) -> Plate:
    p = OpticalSurvey("TRAVEL GUIDE / PANE SPAN IN Y", (-7, 19, -15, 12), theme="clay")
    lo, hi = s["mirrorLo"], s["mirrorHi"]
    p.rail((-4, -5), (12, 11), STEEL, width=0.38)
    p.rail((-3, -6), (13, 10), WOOD, width=0.18)
    p.text((7.2, -9.3), "45 DEGREE GUIDE", size=0.27)
    p.rect((-5, (lo + hi) / 2), (1.05, hi - lo), WOOD, height=0.25)
    for k, y in (("mirrorLo", lo), ("mirrorHi", hi)):
        p.witness(k, (-5, y), y=k, color=BRASS, z=0.89)
    p.text((-4.5, -13.7), "PANE LIMITS", size=0.25)
    return p.plate


def plates(s: State) -> list[Plate]:
    return [
        pilot_emitter(s),
        detector(s),
        task_stations(s),
        entry(s),
        exit(s),
        mirror_limits(s),
        spare_plate(
            "DISCONNECTED FLAT TEST PANE", "Bench fixture only", fixture="housing"
        ),
    ]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(NAMES, worlds, lambda v: plates(worlds[v]), answer)

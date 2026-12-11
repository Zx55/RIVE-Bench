"""Point lamp calibration and finite unions through two seated screens."""

from fractions import Fraction as F
from typing import TypeAlias

from spatial_benchmark.dataset.authoring.optics_survey import (
    BRASS,
    IVORY,
    RUST,
    SHADOW,
    STEEL,
    TEAL,
    WOOD,
    OpticalSurvey,
    horizontal_candidates,
    spare_plate,
)
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout

CASE_ID = "two_screen_whole_strip_light"
SCREEN_THICKNESS = 0.10
SCREEN_HALF_DEPTH = F(11, 138)
State: TypeAlias = dict[str, int]
NAMES = (
    "pinX",
    "pinY",
    "cardY",
    "shadowX",
    "near",
    "far",
    *(p + str(i) for p in ("n", "f") for i in range(4)),
    *(a + b for a in "ABCD" for b in "01"),
)
COMMON = dict(
    zip(
        NAMES,
        (2, 1, 3, 0, 4, 8, -4, -1, 2, 6, -6, -2, 2, 8, -8, -5, 13, 14, 4, 5, -7, 10),
        strict=True,
    )
)


def with_lamp(x: int) -> State:
    d = F(COMMON["cardY"], COMMON["pinY"])
    shadow = x + d * (COMMON["pinX"] - x)
    if shadow.denominator != 1:
        raise ValueError("The physical shadow must land on the registered card scale.")
    return COMMON | {"shadowX": int(shadow)}


BASE = with_lamp(0)
TWIN = with_lamp(3)
CONTROLS = {
    "other_lamp": (TWIN, "C"),
    "other_near_seat": (BASE | {"near": 7}, "C"),
    "other_far_seat": (BASE | {"far": 6}, "AB"),
    "wider_near": (BASE | {"n2": 1}, "AC"),
    "wider_far": (BASE | {"f3": 11}, "AB"),
    "shorter_strip_D": (BASE | {"D0": -7, "D1": -4}, "AD"),
}


def lamp(s: State) -> F:
    return F(s["cardY"] * s["pinX"] - s["pinY"] * s["shadowX"], s["cardY"] - s["pinY"])


def windows(s: State, prefix: str) -> list[tuple[F, F]]:
    source = lamp(s)
    center = s["near" if prefix == "n" else "far"]
    faces = (center - SCREEN_HALF_DEPTH, center + SCREEN_HALF_DEPTH)
    projected = [
        [source + 12 / depth * (s[prefix + str(i)] - source) for depth in faces]
        for i in range(4)
    ]
    return [(max(projected[i]), min(projected[i + 1])) for i in (0, 2)]


def answer(s: State, *, mode: str = "whole") -> str:
    near, far = (windows(s, prefix) for prefix in ("n", "f"))
    layers = (near,) if mode == "near" else (far,) if mode == "far" else (near, far)
    keep = []
    for c in "ABCD":
        a, b = s[c + "0"], s[c + "1"]
        if mode == "endpoints":
            passed = all(
                any(lo < x < hi for lo, hi in layer) for x in (a, b) for layer in layers
            )
        elif mode == "envelope":
            passed = all(layer[0][0] < a <= b < layer[-1][1] for layer in layers)
        else:
            passed = all(any(lo < a <= b < hi for lo, hi in layer) for layer in layers)
        if passed:
            keep.append(c)
    return "".join(keep)


def screen(s: State, prefix: str) -> Plate:
    near = prefix == "n"
    p = OpticalSurvey(
        "NEAR SCREEN / TWO SLOTS" if near else "FAR SCREEN / TWO SLOTS",
        (-10, 12, 0, 7),
        theme="slate" if near else "linen",
    )
    color = TEAL if near else RUST
    vv = [s[prefix + str(i)] for i in range(4)]
    for lo, hi in ((-9.65, vv[0]), (vv[1], vv[2]), (vv[3], 11.48)):
        p.wall(
            (lo, 3.56),
            (hi, 3.56),
            color,
            thickness=SCREEN_THICKNESS,
            height=0.40,
        )
    for i, x in enumerate(vv):
        key = prefix + str(i)
        # The local Y axis on this section plate is descriptive. Only the
        # four actual X edge coordinates are registered in the source.
        p.mark(key, (x, 3.56), color=IVORY, z=0.87)
        p.read(key, key, "x", x)
    return p.plate


def depth(s: State) -> Plate:
    p = OpticalSurvey(
        "SIDE RULER / SEATED SCREEN DEPTHS", (-1, 10, -2, 14), theme="clay"
    )
    for x, row, color, label, alternatives in (
        (2, "near", TEAL, "NEAR", (4, 7)),
        (6, "far", RUST, "FAR", (6, 8)),
    ):
        p.rail((x, 0), (x, 12), STEEL, width=0.20)
        for y in alternatives:
            p.rect((x, y), (0.62, 0.73), WOOD, height=0.21, foot=0.53)
        y = s[row]
        p.rect((x, y), (0.85, 0.43), color, height=0.46, foot=0.66)
        p.witness(row, (x, y), y=row, color=BRASS, label=label, z=1.18)
    p.text((5, -0.82), "LAMP Y=0", size=0.25)
    p.text((5, 12.55), "RECEIVER Y=12", size=0.25)
    return p.plate


def shadow_card(s: State) -> Plate:
    p = OpticalSurvey(
        "REMOVABLE PILOT PIN AND SHADOW CARD", (-3, 10, -2, 5), theme="linen"
    )
    p.rect((1.5, 0), (5.1, 0.68), WOOD, height=0.28)
    p.rail((-0.34, 0), (3.31, 0), STEEL, width=0.31)
    for x in (0, 3):
        p.rect((x, 0), (0.41, 0.47), TEAL, height=0.25, foot=0.60)
    p.text((4.53, -0.46), "HIDDEN LAMP RAIL / Y=0", size=0.23)
    x, y = s["pinX"], s["pinY"]
    p.accent((x, y), BRASS, radius=0.22)
    p.witness("cal_pin", (x, y), x="pinX", y="pinY", label="PIN", color=BRASS, z=0.67)
    x, y = s["shadowX"], s["cardY"]
    p.wall((-1.8, y), (8.8, y), IVORY, thickness=0.15, height=0.32)
    p.witness(
        "dark_mark",
        (x, y),
        x="shadowX",
        y="cardY",
        label="SHADOW",
        color=SHADOW,
        z=0.71,
    )
    p.text((4.02, 4.23), "SET ASIDE AFTER CALIBRATION", size=0.23)
    return p.plate


def plates(s: State) -> list[Plate]:
    return [
        horizontal_candidates(
            s, title="RECEIVER / FULL STRIPS", bounds=(-10, 16, 0, 8)
        ),
        screen(s, "n"),
        screen(s, "f"),
        depth(s),
        shadow_card(s),
        spare_plate(
            "UNSEATED STORAGE SCREEN", "No mounted locating foot", fixture="mask"
        ),
    ]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(NAMES, worlds, lambda v: plates(worlds[v]), answer)

"""Oblique sight through a sliding near panel and a keyed far panel."""

from fractions import Fraction as F

from spatial_benchmark.dataset.authoring.optics_survey import (
    BRASS,
    IVORY,
    RUST,
    STEEL,
    WOOD,
    OpticalSurvey,
    spare_plate,
)
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout

CASE_ID = "two_detented_sight_panels"
TITLE = "Two Detented Sight Panels"
DISPLAY = "CBAD"
BASE = dict(
    a=3,
    b=9,
    c=15,
    d=21,
    near_lo=0,
    near_hi=6,
    detent=2,
    far_l0=0,
    far_h0=8,
    far_l1=12,
    far_h1=16,
    rear_end=16,
)
TWIN = BASE | {"detent": 0}
CONTROLS = {
    "loose_detent": (TWIN, "AC"),
    "swapped_far_panel": (BASE | {"rear_end": 0}, "BD"),
}


def answer(s: dict[str, int]) -> str:
    choices = []
    for c, display in zip("abcd", DISPLAY, strict=True):
        t = s[c]
        front = F(t, 3) - s["detent"]
        rear = F(2 * t, 3)
        if s["rear_end"]:
            rear = s["rear_end"] - rear
        if s["near_lo"] < front < s["near_hi"] and (
            s["far_l0"] < rear < s["far_h0"] or s["far_l1"] < rear < s["far_h1"]
        ):
            choices.append(display)
    return "".join(sorted(choices))


def target_wall(s: dict[str, int]) -> Plate:
    p = OpticalSurvey(
        "FIXED SIGHT AND BACK WALL REGISTER", (-2, 24, 0, 10), theme="slate"
    )
    for y, x_depth in ((1.7, 0), (3.6, 4), (5.72, 8), (8.1, 12)):
        p.rail((-0.9, y), (22.8, y), STEEL, width=0.28)
        p.text((-0.85, y + 0.55), f"X={x_depth}", size=0.29, z=1.06)
    p.rect((0, 1.7), (0.78, 0.60), BRASS, height=0.52)
    p.text((1.4, 0.85), "Sight at Y=0", size=0.29, z=1.06)
    for c, display in zip("abcd", DISPLAY, strict=True):
        x = s[c]
        p.rect((x, 8.1), (0.94, 0.80), WOOD, height=0.32, foot=0.50)
        p.witness(c, (x, 8.1), x=c, z=1.18)
        p.text((x, 9.02), display, size=0.32, z=1.06)
    return p.plate


def cutouts(
    s: dict[str, int], prefix: str, slots: tuple[tuple[str, str], ...]
) -> Plate:
    highest = 8 if prefix == "NEAR" else 17
    p = OpticalSurvey(
        f"{prefix} PANEL / LOOSE INNER FACE", (-2, highest + 2, 0, 7), theme="linen"
    )
    p.rect((highest / 2, 3.37), (highest + 1.42, 2.54), STEEL, height=0.33)
    for lo, hi in slots:
        a, b = s[lo], s[hi]
        p.rect(((a + b) / 2, 3.45), (b - a, 0.67), (36, 48, 51), height=0.04, foot=0.57)
        for key, val, y in ((lo, a, 3.45), (hi, b, 3.45)):
            p.witness(key, (val, y), x=key, color=IVORY, z=1.18)
    if prefix == "FAR":
        for dy in (-0.31, 0.31):
            p.rect((0, 1.67 + dy), (0.74, 0.31), RUST, height=0.38)
        far_datum(p, 16, 1.56)
    else:
        p.rect((0, 1.57), (0.34, 1.06), BRASS, height=0.39)
        near_datum(p, 0, 0.80)
    p.text((2.1, 1.60), "Slit offset zero", size=0.27, z=1.06)
    return p.plate


def far_datum(p: OpticalSurvey, extent: int, y: float) -> None:
    p.rect((0, y), (0.40, 0.36), WOOD, height=0.22, foot=0.43)
    for dx in (-0.18, 0.18):
        p.plate.disk(p.xy(extent + dx, y), 0.13, BRASS, z=0.69)


def near_datum(p: OpticalSurvey, x: int, y: float) -> None:
    for dy in (-0.16, 0.16):
        p.plate.disk(p.xy(x, y + dy), 0.10, RUST, z=0.73)


def near_seat(s: dict[str, int]) -> Plate:
    p = OpticalSurvey("NEAR PANEL / SEATED DOVETAIL", (-2, 8, 0, 6), theme="clay")
    p.rect((3, 3.05), (8.85, 2.58), WOOD, height=0.21)
    p.rail((-0.75, 3.15), (6.5, 3.15), STEEL, width=0.40)
    for x in (0, 2):
        p.rect((x, 3.16), (0.52, 0.73), (51, 65, 73), height=0.32, foot=0.59)
    x = s["detent"]
    p.rect((x, 3.15), (0.34, 1.06), BRASS, height=0.42, foot=0.68)
    p.witness("detent", (x, 3.15), x="detent", z=1.18)
    near_datum(p, 0, 1.34)
    p.text((x + 0.85, 4.68), "Mated zero", size=0.29, z=1.06)
    return p.plate


def far_seat(s: dict[str, int]) -> Plate:
    p = OpticalSurvey("FAR PANEL / SEATED REAR KEY", (-2, 18, 0, 9), theme="slate")
    p.rect((8, 4.38), (17.52, 2.75), STEEL, height=0.33)
    x = s["rear_end"]
    for y in (3.93, 4.90):
        p.rect((x, y), (0.74, 0.47), RUST, height=0.30, foot=0.50)
    p.witness("rear_end", (x, 4.38), x="rear_end", z=1.18)
    far_datum(p, 16, 2.39)
    p.text(
        (x + (1.14 if x == 0 else -1.14), 6.63), "Slit offset zero", size=0.30, z=1.06
    )
    return p.plate


def plates(s: dict[str, int]) -> list[Plate]:
    return [
        target_wall(s),
        cutouts(s, "NEAR", (("near_lo", "near_hi"),)),
        near_seat(s),
        cutouts(s, "FAR", (("far_l0", "far_h0"), ("far_l1", "far_h1"))),
        far_seat(s),
        spare_plate("OPEN BENCH PANEL", "Bench hinge, unmounted", fixture="mask"),
    ]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(tuple(BASE), worlds, lambda v: plates(worlds[v]), answer)

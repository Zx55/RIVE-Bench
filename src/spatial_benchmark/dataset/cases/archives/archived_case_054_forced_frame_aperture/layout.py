"""Two collinear eyepiece seats and the complete projective outline checks."""

from fractions import Fraction as F
from typing import TypeAlias

from spatial_benchmark.dataset.authoring.optics_survey import (
    BRASS,
    IVORY,
    STEEL,
    TEAL,
    WOOD,
    OpticalSurvey,
    spare_plate,
)
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout
from spatial_benchmark.dataset.authoring.workshop_fixture.marking import COLORS

CASE_ID = "forced_frame_aperture"
TITLE = "Whole plaques through the fitted sight hole"
QUESTION = (
    "The fitted eyepiece lies on the line through both white marks. "
    "Which colored outlines are entirely visible through the opening from that eyepiece? "
    "Select all that apply."
)
OPTIONS = {c: f"Outline {c}" for c in "ABCD"}
QUERY = "room_forced_frame_aperture"
MASK_HALF_DEPTH = F(2, 25)
MASK_THICKNESS = float(2 * MASK_HALF_DEPTH)
State: TypeAlias = dict[str, int]
NAMES = (
    "ny",
    "nz",
    "fy",
    "fz",
    "ylo",
    "yhi",
    "zlo",
    "zhi",
    *(c + k for c in "ABCD" for k in ("y0", "y1", "z0", "z1")),
    "seat",
)
BASE = dict(
    zip(
        NAMES,
        (
            0,
            21,
            6,
            33,
            -3,
            3,
            18,
            24,
            2,
            13,
            31,
            37,
            5,
            10,
            28,
            45,
            -6,
            1,
            30,
            36,
            3,
            8,
            32,
            36,
            -6,
        ),
        strict=True,
    )
)
TWIN = BASE | {"seat": 0}
CONTROLS = {
    "other_seat": (TWIN, "AD"),
    "shifted_near_mark": (BASE | {"ny": 5}, "C"),
    "shifted_far_mark": (BASE | {"fy": -3}, "C"),
    "wider_mask": (BASE | {"yhi": 5}, "AD"),
    "narrower_outline_A": (BASE | {"Ay1": 10}, "AD"),
}


def projected(s: State, target: int, axis: str, depth: F) -> F:
    near, far = (s[k + axis] for k in "nf")
    sight_at_depth = near + (depth - 3) * (far - near) / 6
    return sight_at_depth + (depth - s["seat"]) * (target - far) / (9 - s["seat"])


def fits_face(s: State, c: str, depth: F, midpoint: bool) -> bool:
    for axis in "yz":
        a, b = (projected(s, s[c + axis + k], axis, depth) for k in "01")
        if midpoint:
            a = b = (a + b) / 2
        if not s[axis + "lo"] < a <= b < s[axis + "hi"]:
            return False
    return True


def answer(s: State, *, midpoint: bool = False) -> str:
    faces = (3 - MASK_HALF_DEPTH, 3 + MASK_HALF_DEPTH)
    return "".join(
        c for c in OPTIONS if all(fits_face(s, c, x, midpoint) for x in faces)
    )


def sight(s: State, far: bool) -> Plate:
    prefix = "f" if far else "n"
    name = "FAR WHITE SIGHT / X=9" if far else "NEAR WHITE SIGHT / X=3"
    low, high = (26, 40) if far else (14, 28)
    p = OpticalSurvey(name, (-8, 15, low, high), theme="slate" if far else "linen")
    y, z = s[prefix + "y"], s[prefix + "z"]
    p.rect((y, (z + low + 1) / 2), (0.78, z - low - 1), TEAL, height=0.33)
    p.accent((y, z), BRASS, radius=0.24)
    p.witness(prefix, (y, z), x=prefix + "y", y=prefix + "z", color=IVORY, z=0.82)
    p.text((y + 2.36, z + 0.80), "SIGHT MARK", size=0.24)
    return p.plate


def mask(s: State) -> Plate:
    p = OpticalSurvey("INSTALLED WINDOW / X=3", (-8, 8, 14, 28), theme="clay")
    yl, yh, zl, zh = (s[k] for k in ("ylo", "yhi", "zlo", "zhi"))
    for x0, x1, z0, z1 in (
        (-7.4, yl, 15, 27),
        (yh, 7.4, 15, 27),
        (yl, yh, 15, zl),
        (yl, yh, zh, 27),
    ):
        p.rect(
            ((x0 + x1) / 2, (z0 + z1) / 2),
            (x1 - x0, z1 - z0),
            WOOD,
            height=MASK_THICKNESS * p.scale,
        )
    witness_height = 0.235 + MASK_THICKNESS * p.scale + 0.021
    p.witness("bottom", (yl, zl), x="ylo", y="zlo", color=BRASS, z=witness_height)
    p.witness("top", (yh, zh), x="yhi", y="zhi", color=BRASS, z=witness_height)
    return p.plate


def outlines(s: State) -> Plate:
    p = OpticalSurvey("OUTLINE SURVEY / X=9", (-9, 17, 26, 49), theme="slate")
    for c, color in zip(OPTIONS, COLORS, strict=True):
        y0, y1, z0, z1 = (s[c + k] for k in ("y0", "y1", "z0", "z1"))
        corners = ((y0, z0), (y1, z0), (y1, z1), (y0, z1))
        for a, b in zip(corners, (*corners[1:], corners[0]), strict=True):
            p.rail(a, b, color, width=0.10)
        p.witness(c + "0", corners[0], x=c + "y0", y=c + "z0", color=color, z=0.88)
        p.witness(c + "1", corners[2], x=c + "y1", y=c + "z1", color=color, z=0.88)
        p.text((y1 + 0.60, z1 + 0.48), c, size=0.35, z=0.76)
    return p.plate


def fitted_seat(s: State) -> Plate:
    p = OpticalSurvey("FITTED EYEPIECE / DEPTH RAIL", (-10, 5, 0, 7), theme="linen")
    p.rect((-2.5, 3.24), (12.28, 2.51), WOOD, height=0.33)
    p.rail((-8, 3.4), (3, 3.4), STEEL, width=0.27)
    for x, text in ((-6, "REAR"), (0, "FRONT")):
        p.rect((x, 3.4), (1.30, 1.39), STEEL, height=0.22, foot=0.57)
        p.text((x, 5.31), text, size=0.28)
    x = s["seat"]
    p.rect((x, 3.4), (0.82, 1.77), BRASS, height=0.33, foot=0.79)
    p.witness("seat", (x, 3.4), x="seat", label="FITTED", color=IVORY, z=1.22)
    return p.plate


def plates(s: State) -> list[Plate]:
    return [
        sight(s, False),
        sight(s, True),
        mask(s),
        outlines(s),
        fitted_seat(s),
        spare_plate("UNFITTED PACKAGING FRAME", "Hanging clip sample", fixture="rack"),
    ]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(NAMES, worlds, lambda v: plates(worlds[v]), answer)

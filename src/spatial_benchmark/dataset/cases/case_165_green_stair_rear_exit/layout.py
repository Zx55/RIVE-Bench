"""Registered stair landing and separate finite sightline gates."""

from fractions import Fraction as F

from spatial_benchmark.dataset.authoring.optics_survey import (
    BRASS,
    IVORY,
    RUST,
    STEEL,
    TEAL,
    WOOD,
    OpticalSurvey,
    spare_plate,
)
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout

CASE_ID = "green_stair_rear_exit"
TITLE = "Green Stair Rear Exit"
BASE = dict(
    rail_notch=1,
    lower_tie=6,
    upper_tie=0,
    polarity=1,
    a=-9,
    b=-3,
    c=3,
    d=9,
    near_lo=-9,
    near_hi=1,
    far_lo=-5,
    far_hi=5,
    sign_lo=-4,
    sign_hi=4,
)
TWIN = BASE | {"upper_tie": 6}
CONTROLS = {
    "incorrect_tie": (BASE | {"rail_notch": -1}, "A"),
    "reverse_frame": (BASE | {"polarity": -1}, "C"),
    "without_stops": (BASE | {"a": -5}, "AB"),
    "without_sign_edges": (BASE | {"sign_lo": -1, "sign_hi": 1}, "AB"),
    "center_only": (BASE | {"sign_lo": 0, "sign_hi": 0}, "AB"),
    "without_near_gate": (BASE | {"near_lo": -11, "near_hi": 11}, "BC"),
    "without_far_gate": (BASE | {"far_lo": -11, "far_hi": 11}, "AB"),
}


def offset(s: dict[str, int]) -> int:
    return s["lower_tie"] if s["rail_notch"] < 0 else s["upper_tie"]


def section(s: dict[str, int], stop: int, x: int) -> tuple[F, F]:
    """Project both sign ends onto the plane at X=x."""
    return (
        F((12 - x) * stop + x * s["sign_lo"], 12),
        F((12 - x) * stop + x * s["sign_hi"], 12),
    )


def answer(s: dict[str, int]) -> str:
    choices = []
    for c in "abcd":
        world_y = offset(s) + s["polarity"] * s[c]
        near_lo, near_hi = section(s, world_y, 4)
        far_lo, far_hi = section(s, world_y, 8)
        if (
            s["near_lo"] < near_lo <= near_hi < s["near_hi"]
            and s["far_lo"] < far_lo <= far_hi < s["far_hi"]
        ):
            choices.append(c.upper())
    return "".join(choices)


def rail(s: dict[str, int]) -> Plate:
    p = OpticalSurvey(
        "VISITOR STAIRS / HANDRAIL KEYS", (-5, 5, 0, 6), theme="limestone"
    )
    for i in (-1, 1):
        x = i * 2.3
        for y in (1.4, 2.05, 2.7, 3.35, 4.0):
            p.rect((x, y), (2.3, 0.58), WOOD, height=0.38)
        color = TEAL if i == s["rail_notch"] else RUST
        p.rail((x - 1.18, 1.22), (x - 1.18, 4.40), color, width=0.24)
        p.rect((i, 4.25), (0.47, 0.55), color, height=0.42)
        p.text((i, 4.83), "II" if i > 0 else "I", size=0.29, z=1.06)
    p.witness(
        "rail_notch", (s["rail_notch"], 4.25), x="rail_notch", color=IVORY, z=1.18
    )
    return p.plate


def ties(s: dict[str, int]) -> Plate:
    p = OpticalSurvey("UNDER LANDING / TIE RAIL", (-3, 8, 0, 6), theme="slate")
    p.rect((2.65, 3.1), (9.12, 3.35), STEEL, height=0.22)
    for field, symbol, y in (("lower_tie", "I", 2.27), ("upper_tie", "II", 3.78)):
        x = s[field]
        p.rail((-1.45, y), (7, y), WOOD, width=0.24)
        p.rect((x, y), (0.54, 0.82), BRASS, height=0.33, foot=0.54)
        p.witness(field, (x, y), x=field, z=1.18)
        p.text((x + 0.56, y + 0.56), symbol, size=0.30, z=1.06)
    return p.plate


def frame(s: dict[str, int]) -> Plate:
    p = OpticalSurvey("REAR FLOOR SEAM / MATCHED KEYS", (-4, 4, 0, 6), theme="linen")
    p.rect((0, 2.85), (6.43, 2.35), WOOD, height=0.25)
    p.rail((-3, 2.82), (3, 2.82), STEEL, width=0.35)
    p.rect((0, 2.82), (0.27, 0.62), RUST, height=0.26, foot=0.53)
    direction = s["polarity"]
    for dy in (-0.24, 0.24):
        p.rect((direction, 2.82 + dy), (0.50, 0.25), BRASS, height=0.30, foot=0.45)
    p.witness("polarity", (direction, 2.82), x="polarity", z=1.18)
    p.text((direction, 4.30), "Double notch", size=0.28, z=1.06)
    p.text((0, 1.2), "Arch datum", size=0.30, z=1.06)
    return p.plate


def stops(s: dict[str, int]) -> Plate:
    p = OpticalSurvey("LANDING / MARKED STOPS", (-11, 11, 0, 6), theme="clay")
    p.rect((0, 2.92), (20, 2.88), WOOD, height=0.25)
    p.rail((-10, 4), (10, 4), TEAL, width=0.25)
    for c in "abcd":
        x = s[c]
        p.rect((x, 3), (0.87, 0.97), STEEL, height=0.16, foot=0.48)
        p.witness(c, (x, 3), x=c, z=1.18)
        p.text((x, 2), c.upper(), size=0.32, z=1.06)
    for for_y in (2.70, 3.25):
        p.rect((1, for_y), (0.37, 0.22), BRASS, height=0.16, foot=0.53)
    p.text((1, 1.22), "Double notch", size=0.27, z=1.06)
    return p.plate


def gates(s: dict[str, int]) -> Plate:
    p = OpticalSurvey("MEASURED EXIT SECTION", (-1, 14, -12, 12), theme="slate")
    for x, prefix, color in ((4, "near", STEEL), (8, "far", WOOD)):
        lo, hi = s[prefix + "_lo"], s[prefix + "_hi"]
        p.wall((x, -11.4), (x, lo), color, thickness=0.11, height=0.47)
        p.wall((x, hi), (x, 11.4), color, thickness=0.11, height=0.47)
        p.witness(prefix + "_lo", (x, lo), y=prefix + "_lo", z=1.18)
        p.witness(prefix + "_hi", (x, hi), y=prefix + "_hi", z=1.18)
        p.text((x + 0.60, 10.70), f"X={x}", size=0.24, z=1.06)
    lo, hi = s["sign_lo"], s["sign_hi"]
    p.rect((12, (lo + hi) / 2), (0.51, hi - lo), TEAL, height=0.40)
    p.witness("sign_lo", (12, lo), y="sign_lo", z=1.18)
    p.witness("sign_hi", (12, hi), y="sign_hi", z=1.18)
    p.text((12, hi + 1.27), "Exit sign / X=12", size=0.23, z=1.06)
    p.text((1.2, -10.6), "STOP LINE X=0", size=0.25, z=1.06)
    return p.plate


def plates(s: dict[str, int]) -> list[Plate]:
    return [
        rail(s),
        ties(s),
        frame(s),
        stops(s),
        gates(s),
        spare_plate(
            "UPPER STAIR / WHITE RAIL", "Independent service opening", fixture="rack"
        ),
    ]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(tuple(BASE), worlds, lambda v: plates(worlds[v]), answer)

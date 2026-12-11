"""Dressed orthographic source surveys for the frozen spatial case."""

from spatial_benchmark.dataset.authoring.room_survey import (
    BRASS,
    IVORY,
    RUST,
    STEEL,
    TEAL,
    WOOD,
    Survey,
)
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout

CASE_ID = "opposed_refraction_grates"
QUERY = "room_opposed_refraction_grates"
TITLE = "Opposed sightings through flush pond grates"
QUESTION = "Which grates would let you see the submerged tag along both opposed hood directions? The first hood saw it through the marked water-entry point. The second hood slides along the rail. The grates sit flush with the water surface. Use air index 1 and water index 4/3. Choose all that apply."
OPTIONS = {c: f"Grate {c}" for c in "ABCD"}


NAMES = (
    "entry",
    "depth",
    "run",
    "rise",
    *(f"{c}{i}" for c in "ABCD" for i in range(4)),
)
BASE = dict(
    zip(
        NAMES,
        (0, 8, 4, 3, -2, 2, 10, 14, -1, 1, 4, 8, -5, -1, 10, 16, -2, 2, 19, 23),
        strict=True,
    )
)
TWIN = BASE | {"depth": 4}
CONTROLS = {"changed_water_depth": (TWIN, "B")}


def answer(s: dict[str, int]) -> str:
    result = ""
    first = 2 * s["entry"]
    second = first + 3 * s["depth"]
    for c in "ABCD":
        a, b, d, e = (2 * s[c + str(k)] for k in range(4))
        if a < first < b and d < second < e:
            result += c
    return result


def staff(s: dict[str, int]) -> Plate:
    obs = Survey(
        "Installed depth staff and flush grate cutaway", (-2, 10, -2, 11), theme="slate"
    )
    obs.axis("y", -2, 11)
    dep = s["depth"]
    obs.rect((4, dep / 2), (7, dep), STEEL, height=0.19)
    obs.segment((-1.1, 0), (7.9, 0), TEAL, width=0.13, height=0.49)
    obs.segment((-1.1, dep), (7.9, dep), WOOD, width=0.14, height=0.45)
    obs.segment((2.1, 0), (5.7, 0), RUST, width=0.22, height=0.54)
    obs.mark("floor", (6.8, dep), color=BRASS, label="TAG FLOOR LEVEL", z=0.64)
    obs.read("depth", "floor", "y", dep)
    obs.text((5.7, -1.15), "GRATE FACE FLUSH WITH WATER")
    obs.text((7.3, 9.7), "DEPTH / DOWN")
    return obs.plate


def hoods(s: dict[str, int]) -> Plate:
    obs = Survey(
        "Calibrated opposite hoods and first water entry",
        (-8, 10, -2, 6),
        theme="limestone",
    )
    obs.axis("x", -8, 10)
    obs.axis("y", -2, 6)
    x = s["entry"]
    run, rise = s["run"], s["rise"]
    obs.segment((-8, 0), (10, 0), TEAL, width=0.09, height=0.32)
    obs.arrow((x - run, rise), (x, 0), TEAL)
    obs.mark("first", (x, 0), color=BRASS, label="FIRST ENTRY", z=0.57)
    obs.read("entry", "first", "x", x)
    # The separate bench guide has its baseline at the common signed origin.
    obs.segment((0, 5), (run, 5), WOOD, width=0.12, height=0.44)
    obs.mark("run", (run, 5), color=BRASS, label="RUN", z=0.61)
    obs.mark("rise", (-3, rise), color=BRASS, label="RISE", z=0.62)
    obs.read("run", "run", "x", run)
    obs.read("rise", "rise", "y", rise)
    obs.arrow((8.6, 4), (4.6, 1), TEAL)
    obs.text((7.45, 4.75), "OPPOSED DIRECTION ONLY", size=0.29)
    return obs.plate


def grates(s: dict[str, int]) -> Plate:
    obs = Survey(
        "Four alternative slat assemblies on the water datum",
        (-7, 25, -2, 10),
        theme="clay",
    )
    obs.axis("x", -7, 25)
    for i, c in enumerate("ABCD"):
        y = 2.25 * i
        a, b, d, e = (s[c + str(k)] for k in range(4))
        for lo, hi in ((-7, a), (b, d), (e, 25)):
            obs.wall((lo, y), (hi, y), WOOD, thickness=0.27, height=0.49)
        obs.text((-5.7, y + 0.57), f"GRATE {c}", size=0.3)
        for k, x in enumerate((a, b, d, e)):
            nm = c + str(k)
            obs.mark(nm, (x, y), color=IVORY, z=0.79)
            obs.read(nm, nm, "x", x)
    obs.text((8.5, 9.16), "MATCH THE SAME BANK DATUM")
    return obs.plate


def geometry() -> Record:
    w = {"base": BASE, "twin": TWIN}
    return layout(
        NAMES, w, lambda v: [staff(w[v]), hoods(w[v]), grates(w[v]), spare()], answer
    )


def spare() -> Plate:
    obs = Survey("Spare short maintenance grate", (-3, 10, -4, 5), theme="clay")
    for x in (0, 1.6, 3.2, 4.8):
        obs.wall((x, -1.5), (x, 2.4), WOOD, thickness=0.24, height=0.64)
    obs.rect((5.0, 2.8), (1.12, 0.56), TEAL, height=0.60)
    obs.text((3.1, -3.0), "SHORT GRATE / OFFSET HANDLE")
    return obs.plate

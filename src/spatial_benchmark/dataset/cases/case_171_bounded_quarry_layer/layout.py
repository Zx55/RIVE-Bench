"""Register two quarry sections and test finite segment intersections."""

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

CASE_ID = "bounded_quarry_layer"
TITLE = "Bounded Quarry Layer"
DISPLAY = "DABC"
BOLTS = (
    ((8, -6, -6), (-6, -6, -3)),
    ((3, -6, 9), (3, 3, -6)),
    ((0, 3, 3), (-6, -8, -6)),
    ((0, 8, 0), (3, 0, 3)),
)
BASE = dict(
    x0=2, x4=6, y0=2, y4=6, phase=1, layer=2, lo_x=-4, hi_x=4, lo_y=-4, hi_y=4
) | {
    f"{c}{i}{axis}": v
    for c, pair in zip("abcd", BOLTS, strict=True)
    for i, p in enumerate(pair)
    for axis, v in zip("xyz", p, strict=True)
}
TWIN = BASE | {"phase": -1}
CONTROLS = {"reflected_face": (TWIN, "BC"), "other_layer": (BASE | {"layer": -2}, "AC")}


def bolt(s: dict[str, int], c: str, i: int) -> tuple[int, int, int]:
    k = f"{c}{i}"
    return s[k + "x"], s[k + "y"], s[k + "z"]


def answer(s: dict[str, int]) -> str:
    mx, my = F(s["x4"] - s["x0"], 4), s["phase"] * F(s["y4"] - s["y0"], 4)
    choices = []
    for c, display in zip("abcd", DISPLAY, strict=True):
        a, b = bolt(s, c, 0), bolt(s, c, 1)
        da, db = [p[2] - mx * p[0] - my * p[1] - s["layer"] for p in (a, b)]
        if da * db >= 0:
            continue
        t = da / (da - db)
        x, y = (a[i] + t * (b[i] - a[i]) for i in range(2))
        if s["lo_x"] < x < s["hi_x"] and s["lo_y"] < y < s["hi_y"]:
            choices.append(display)
    return "".join(sorted(choices))


def stratum(s: dict[str, int], axis: str) -> Plate:
    p = OpticalSurvey(
        f"QUARRY FACE / LOCAL {axis.upper()} SECTION",
        (-6, 6, -8, 8),
        theme="clay" if axis == "x" else "limestone",
    )
    p.rect((0, 0), (11.44, 14.12), WOOD, height=0.24)
    slope = F(s[axis + "4"] - s[axis + "0"], 4)
    for intercept in (-2, 2):
        p.segment(
            (-5, intercept - 5 * slope),
            (5, intercept + 5 * slope),
            SHADOW,
            width=0.26,
            height=0.58,
        )
    for j in (0, 4):
        field = axis + str(j)
        p.witness(field, (j, s[field]), y=field, color=IVORY, z=1.18)
    for dx in (-0.18, 0.18):
        p.rect((-5.25 + dx, -5.27), (0.20, 0.57), BRASS, height=0.19, foot=0.53)
    p.text((0, -6.80), "Local clamp register", size=0.32, z=1.06)
    return p.plate


def key(s: dict[str, int]) -> Plate:
    p = OpticalSurvey("TWO FACES / SIGNED COMMON KEY", (-5, 5, 0, 7), theme="slate")
    p.rect((0, 3.55), (8.72, 2.52), STEEL, height=0.25)
    p.segment((-3.9, 3.62), (3.9, 3.62), WOOD, width=0.28, height=0.59)
    x = s["phase"]
    for v in (-0.19, 0.19):
        p.rect((x + v, 3.60), (0.19, 0.62), BRASS, height=0.25, foot=0.53)
    p.witness("phase", (x, 3.6), x="phase", z=1.18)
    p.rect((0, 3.6), (0.22, 0.76), RUST, height=0.25, foot=0.51)
    p.text((x, 5.34), "Face key", size=0.32, z=1.06)
    p.text((-3.13, 1.62), "Common minus", size=0.23, z=1.06)
    p.text((3.13, 1.62), "Common plus", size=0.23, z=1.06)
    return p.plate


def seam(s: dict[str, int]) -> Plate:
    p = OpticalSurvey("PALE SEAM / CENTRAL BORING", (-5, 5, -5, 5), theme="linen")
    p.rect((0, 0), (8.6, 7.6), WOOD, height=0.28)
    for z in (-2, 2):
        p.segment((-4, z), (4, z), SHADOW, width=0.29, height=0.61)
    z = s["layer"]
    p.segment((-2.1, z - 1.63), (0, z), IVORY, width=0.115, height=0.65)
    p.witness("layer", (0, z), y="layer", color=IVORY, z=1.18)
    p.text((1.53, z + 0.56), "Pale seam contact", size=0.29, z=1.06)
    return p.plate


def survey(s: dict[str, int], vertical: str) -> Plate:
    ymin, ymax = (-11, 11) if vertical == "y" else (-10, 11)
    p = OpticalSurvey(
        f"BOLTS / X{vertical.upper()} REGISTER", (-11, 11, ymin, ymax), theme="slate"
    )
    if vertical == "y":
        xr = (s["lo_x"], s["hi_x"])
        yr = (s["lo_y"], s["hi_y"])
        for x in xr:
            p.rail((x, yr[0]), (x, yr[1]), RUST, width=0.12)
            p.witness(
                "lo_x" if x == xr[0] else "hi_x",
                (x, yr[0]),
                x="lo_x" if x == xr[0] else "hi_x",
                z=1.18,
            )
        for y in yr:
            p.rail((xr[0], y), (xr[1], y), RUST, width=0.12)
            p.witness(
                "lo_y" if y == yr[0] else "hi_y",
                (xr[1], y),
                y="lo_y" if y == yr[0] else "hi_y",
                z=1.18,
            )
    for c, display in zip("abcd", DISPLAY, strict=True):
        for i in (0, 1):
            key = f"{c}{i}"
            x, y = s[key + "x"], s[key + vertical]
            p.plate.disk(p.xy(x, y), 0.13, BRASS, z=0.65)
            read_x = {"x": key + "x"} if vertical == "y" else {}
            p.witness(
                key, (x, y), **read_x, **{"y": key + vertical}, color=IVORY, z=1.18
            )
            p.text((x + 0.53, y + 0.69), f"{display}{i + 1}", size=0.27, z=1.06)
    return p.plate


def plates(s: dict[str, int]) -> list[Plate]:
    return [
        stratum(s, "x"),
        stratum(s, "y"),
        key(s),
        seam(s),
        survey(s, "y"),
        survey(s, "z"),
        spare_plate(
            "CORE SAMPLE / STORAGE CRADLE", "Nearby sample, grey vein", fixture="rack"
        ),
    ]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(tuple(BASE), worlds, lambda v: plates(worlds[v]), answer)

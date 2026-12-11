"""Indexed working geometry and separate photographed registration views."""

from math import cos, pi, sin

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    BRASS,
    CREAM,
    Plate,
    layout,
)
from spatial_benchmark.dataset.authoring.survey_exhibit.survey_features import Axis
from spatial_benchmark.dataset.authoring.workshop_fixture.marking import (
    ALLOY,
    AMBER,
    BLACK,
    COLORS,
    IRON,
    RED,
    TEAL,
    arrow,
    offcut,
    rail,
    tag,
)

CASE_ID = "turning_cover_apertures"
TITLE = "Turning cover apertures"
QUERY = CASE_ID
QUESTION = (
    "Which circular apertures stay fully covered throughout the mounted plate's movement between the two stops?"
    + " Select all that apply. One or more may be correct."
)
OPTIONS = {letter: f"Aperture {letter}" for letter in "ABCD"}

FIELDS = ("wide", "tall", "radius", "cw", *(a + p for a in "ABCD" for p in "xy"))
BASE = dict(zip(FIELDS, (28, 20, 4, 0, 20, 8, 36, 6, 30, 14, 2, 14), strict=True))
TWIN = BASE | {"cw": 1}
CONTROLS = {
    "opposite_quarter": (TWIN, "AD"),
    "taller_cover": (BASE | {"tall": 26}, "ABCD"),
    "c_d_mounts_swap": (BASE | {"Cx": 2, "Dx": 30}, "AD"),
}


def answer(s: dict[str, int]) -> str:
    out = []
    width = s["wide"] - s["radius"]
    height = s["tall"] - s["radius"]
    if min(width, height) < 0:
        return ""

    for a in "ABCD":
        x, y = s[a + "x"] - 16, s[a + "y"]
        max_end = max(x * x, y * y)
        radial = x * x + y * y
        x_max = radial if ((x * y > 0) != bool(s["cw"])) else max_end
        y_max = radial if ((x * y > 0) == bool(s["cw"])) else max_end
        if x_max <= width**2 and y_max <= height**2:
            out.append(a)
    return "".join(out)


def cover(s: dict[str, int]) -> Plate:
    plate = Plate("Working rectangular cover and centered spigot", 22, 17)
    tag(plate, (0, 7.68), "PINNED COVER / START", size=0.53)
    p = 0.30
    w, h = s["wide"] * p, s["tall"] * p
    plate.rect((0, 0), (2 * w, 2 * h), ALLOY, depth=0.26, z=0.19)
    plate.disk((0, 0), 0.30, BRASS, z=0.45)
    plate.strip((-w, -h), (w, -h), IRON, width=0.12, z=0.33)
    plate.strip((-w, -h), (-w, h), IRON, width=0.12, z=0.33)
    angle = Axis("wide", "x", 0, -7.11, p, 31)
    cross = Axis("tall", "y", 0, -9.72, p, 23)
    angle.draw(plate, z=0.43)
    cross.draw(plate, z=0.43)
    angle.read(plate, "wide", s["wide"], -6.55, AMBER, z=0.51)
    cross.read(plate, "tall", s["tall"], -9.25, AMBER, z=0.51)
    tag(plate, (0.82, 0.43), "PIVOT", size=0.36)
    return plate


def apertures(s: dict[str, int]) -> Plate:
    plate = Plate("Aperture centers and common aperture gauge", 24, 16)
    tag(plate, (0, 7.05), "CIRCULAR APERTURES", size=0.53)
    x0, y0, p = -1.3, -3.05, 0.39
    x_axis = Axis("x", "x", x0 - 16 * p, y0 - 0.58, p, 38)
    y_axis = Axis("y", "y", y0, x0 - 8.1, p, 18)
    x_axis.draw(plate, z=0.45)
    y_axis.draw(plate, z=0.45)
    plate.strip((x0 - 16 * p, y0), (x0 + 22 * p, y0), IRON, width=0.06, z=0.25)
    plate.strip((x0, y0 - 0.5), (x0, y0 + 18 * p), IRON, width=0.06, z=0.25)
    for i in range(-16, 0):
        plate.strip(
            (x0 + i * p, y0 - 0.86), (x0 + i * p, y0 - 0.58), BLACK, width=0.033, z=0.34
        )
    plate.disk((x0, y0), 0.24, BRASS, z=0.43)
    tag(plate, (x0, y0 - 1.37), "PIVOT ZERO", size=0.31)
    for j, a in enumerate("ABCD"):
        x, y = s[a + "x"] - 16, s[a + "y"]
        q = (x0 + x * p, y0 + y * p)
        plate.disk(q, s["radius"] * p, IRON, z=0.26)
        plate.disk(q, s["radius"] * p - 0.11, COLORS[j], z=0.32)
        plate.stud(a, q, AMBER, z=0.49)
        x_axis.read(plate, a + "x", x + 16, q[1], AMBER, marker=a)
        y_axis.read(plate, a + "y", y, q[0], AMBER, marker=a)
        tag(plate, (q[0] + 0.67, q[1] + 0.59), a, size=0.53, z=0.47)
    rad = Axis("radius", "x", -8.57, -5.08, 0.74, 6)
    rad.draw(plate, z=0.41)
    rad.read(plate, "radius", s["radius"], -4.57, AMBER, z=0.47)
    tag(plate, (-6.48, -5.92), "COMMON RADIUS", size=0.30)
    return plate


def guide(s: dict[str, int]) -> Plate:
    plate = Plate("Installed quarter-turn slotted drive", 17, 12)
    tag(plate, (0, 5.05), "KEYED QUARTER GUIDE", size=0.54)
    x, y = -1.74, 0.31
    plate.disk((x, y), 3.51, IRON, z=0.23)
    plate.disk((x, y), 0.28, BRASS, z=0.39)
    sign = -1 if s["cw"] else 1

    def point(i: int) -> tuple[float, float]:
        ang = sign * i * pi / 24
        return x + 2.96 * cos(ang), y + 2.96 * sin(ang)

    for i in range(12):
        plate.strip(point(i), point(i + 1), CREAM, width=0.23, z=0.36)
    arrow(plate, point(6), point(8), TEAL, width=0.15, z=0.43)
    for n, label, c in ((0, "START", AMBER), (12, "STOP", RED)):
        q = point(n)
        plate.disk(q, 0.25, c, z=0.49)
        tag(plate, (q[0] + 0.45, q[1]), label, size=0.32)
    rail(
        plate,
        "cw",
        -4.07,
        (("cw", s["cw"], TEAL),),
        label="",
        start=-2.42,
        pitch=2.6,
        count=2,
    )
    tag(plate, (-2.42, -4.84), "LEFT", size=0.3)
    tag(plate, (0.18, -4.84), "RIGHT", size=0.3)
    return plate


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(
        FIELDS,
        worlds,
        lambda v: [
            cover(worlds[v]),
            apertures(worlds[v]),
            guide(worlds[v]),
            offcut(
                "Parked square cover lid with incompatible locating shoulders",
                "shaft",
                color=TEAL,
            ),
        ],
        answer,
    )

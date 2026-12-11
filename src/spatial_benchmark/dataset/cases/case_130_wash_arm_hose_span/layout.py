"""Known working sweep, keyed fixed hookups, and a laid-out hose."""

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
    TEAL,
    WOOD,
    offcut,
    tag,
)

CASE_ID = "wash_arm_hose_span"
TITLE = "Wash-arm hose span"
QUERY = CASE_ID
QUESTION = (
    "Swing the wash arm between its stops. At which lettered hookups does the hose "
    "stay slack throughout? Compare its usable length with the direct span between "
    "the two ends. Select all that apply. One or more may be correct."
)
OPTIONS = {a: f"Hookup {a}" for a in "ABCD"}
FIELDS = ("radius", "length", *(a + k for a in "ABCD" for k in "xy"))
BASE = dict(zip(FIELDS, (12, 28, 3, 8, 5, 3, 27, 8, 15, 1), strict=True))
TWIN = BASE | {"length": 30}
CONTROLS = {
    "long_hose": (TWIN, "AC"),
    "swap_left_and_right": (BASE | {"Ax": 27, "Cx": 3}, "A"),
}


def answer(state: dict[str, int]) -> str:
    result = ""
    reach = state["radius"]
    length = state["length"]
    for a in "ABCD":
        x, y = state[a + "x"] - 15, state[a + "y"] - 20
        if x <= 0 and y <= 0:
            slack = reach < length and x * x + y * y < (length - reach) ** 2
        else:
            slack = (
                max((reach - x) ** 2 + y * y, x * x + (reach - y) ** 2)
                < length * length
            )
        if slack:
            result += a
    return result


def swivel(state: dict[str, int]) -> Plate:
    plate = Plate("Installed wash arm and two quarter turn stops", 18, 12)
    tag(plate, (0, 5.1), "WORKING WASH ARM", size=0.62)
    plate.rect((0.04, 0.07), (14.80, 8.25), WOOD, depth=0.29, z=0.20)
    x0, y0 = -4.03, -2.50
    pitch = 0.505
    x1 = x0 + pitch * state["radius"]
    y1 = y0 + pitch * state["radius"]
    plate.strip((x0, y0), (x0, y1), CREAM, width=0.10, z=0.46)
    plate.strip((x0, y0), (x1, y0), AMBER, width=0.33, z=0.46)
    for rail_offset in (-0.29, 0.29):
        sweep = pitch * state["radius"] + rail_offset
        samples = [
            (x0 + sweep * cos(i * pi / 48), y0 + sweep * sin(i * pi / 48))
            for i in range(25)
        ]
        for start, finish in zip(samples, samples[1:], strict=False):
            plate.strip(start, finish, IRON, width=0.11, z=0.42)

    for point in ((x0, y1), (x1, y0)):
        plate.rect(point, (0.49, 0.49), IRON, depth=0.26, z=0.47)
    for x, y, c in ((x0, y0, TEAL), (x0, y1, AMBER), (x1, y0, AMBER)):
        plate.disk((x, y), 0.25, c, z=0.69)
    plate.rect((x0 - 0.34, y0 - 0.33), (0.32, 0.17), TEAL, depth=0.15, z=0.66)
    tag(plate, (x0, y1 + 0.51), "N STOP", size=0.36, z=0.63)
    tag(plate, (x1 + 1.03, y0 - 0.02), "E STOP", size=0.36, z=0.63)
    tag(plate, (x0 - 0.35, y0 - 0.65), "PIVOT", size=0.34, z=0.62)
    ax = Axis("reach", "x", x0, y0 + 0.72, pitch, 15)
    ax.draw(plate, z=0.47)
    ax.read(plate, "radius", state["radius"], y0, AMBER, z=0.76)
    tag(plate, (x0 + 2.7, y0 + 1.55), "WORKING LENGTH", size=0.31, z=0.62)
    return plate


def hookups(state: dict[str, int]) -> Plate:
    plate = Plate("Four hookup positions in the pivot frame", 19, 15)
    tag(plate, (0.0, 6.5), "HOOKUP BOARD / SAME WORKING PLANE", size=0.49)
    x0, y0 = 0.0, 3.55
    pitch = 0.394
    plate.rect((0, -0.15), (16.4, 11.72), ALLOY, depth=0.26, z=0.20)
    ax = Axis("along", "x", x0 - 15 * pitch, y0 + 0.33, pitch, 30)
    ay = Axis("across", "y", y0 - 20 * pitch, x0 + 0.69, pitch, 25)
    ax.draw(plate, z=0.48)
    ay.draw(plate, z=0.48)
    plate.strip((x0 - 6.45, y0), (x0 + 7.04, y0), CREAM, width=0.058, z=0.46)
    plate.strip((x0, y0 - 7.96), (x0, y0 + 1.97), CREAM, width=0.058, z=0.46)
    plate.disk((x0, y0), 0.28, TEAL, z=0.65)
    plate.rect((x0 - 0.34, y0 - 0.33), (0.32, 0.17), TEAL, depth=0.15, z=0.66)
    for k in range(-19, 16):
        if k <= 0:
            plate.strip(
                (x0 - 0.15, y0 + k * pitch),
                (x0 + 0.15, y0 + k * pitch),
                BLACK,
                width=0.026,
                z=0.53,
            )
        if k >= -15:
            plate.strip(
                (x0 + k * pitch, y0 - 0.14),
                (x0 + k * pitch, y0 + 0.11),
                BLACK,
                width=0.026,
                z=0.53,
            )
    tag(plate, (x0 - 0.93, y0 + 0.72), "PIVOT", size=0.35, z=0.59)
    tag(plate, (x0 + 6.68, y0 + 0.68), "E", size=0.38, z=0.60)
    tag(plate, (x0 + 0.68, y0 + 1.6), "N", size=0.38, z=0.60)
    for i, a in enumerate("ABCD"):
        x, y = state[a + "x"] - 15, state[a + "y"] - 20
        px, py = x0 + pitch * x, y0 + pitch * y
        plate.disk((px, py), 0.37, BRASS, z=0.57)
        plate.disk((px, py), 0.25, BLACK, z=0.60)
        plate.stud(a, (px, py), COLORS[i], radius=0.115, z=0.68)
        ax.read(plate, a + "x", x + 15, py, COLORS[i], marker=a)
        ay.read(plate, a + "y", y + 20, px, COLORS[i], marker=a)
        tag(plate, (px + 0.43, py + 0.32), a, size=0.48, z=0.71)
    return plate


def hose(state: dict[str, int]) -> Plate:
    plate = Plate("Matching usable hose laid between end couplers", 18, 9)
    tag(plate, (0.02, 3.3), "LAID-OUT WORKING HOSE", size=0.54)
    plate.rect((0, 0.10), (15.0, 5.2), WOOD, depth=0.28, z=0.20)
    axis = Axis("laid_hose", "x", -6.45, -0.71, 0.421, 32)
    axis.draw(plate, z=0.46)
    a = axis.point(0, 0.20)
    b = axis.point(state["length"], 0.20)
    plate.strip(a, b, TEAL, width=0.20, z=0.48)
    plate.rect(a, (0.32, 0.54), TEAL, depth=0.20, z=0.52)
    plate.rect((a[0] - 0.25, a[1] - 0.23), (0.27, 0.16), TEAL, depth=0.20, z=0.53)
    plate.rect(b, (0.28, 0.50), BRASS, depth=0.25, z=0.53)
    axis.read(plate, "length", state["length"], b[1], AMBER, z=0.70)
    tag(plate, (a[0] + 0.75, 1.00), "NOTCHED COUPLER", size=0.31, z=0.62)
    tag(plate, (b[0] - 0.30, 1.04), "HOSE END", size=0.32, z=0.62)
    return plate


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(
        FIELDS,
        worlds,
        lambda name: [
            swivel(worlds[name]),
            hookups(worlds[name]),
            hose(worlds[name]),
            offcut("Spare hose with round connector", "patch_cord", color=TEAL),
        ],
        answer,
    )

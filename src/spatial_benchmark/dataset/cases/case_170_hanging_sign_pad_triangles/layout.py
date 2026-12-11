"""The weight projection of a sign on four different support triangles."""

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

CASE_ID = "hanging_sign_pad_triangles"
TITLE = "Hanging Sign Pad Triangles"
DISPLAY = "CBAD"
A = ((0, -3), (8, -3), (4, -7))
B = ((-3, 2), (3, 2), (0, -3))
C = ((4, -7), (12, -7), (8, -12))
D = ((0, -10), (7, -10), (7, -2))
BASE = dict(p1x=0, p1y=0, w1x=2, w1y=2, p2x=0, p2y=8, w2x=2, w2y=6, turn=10) | {
    f"{c}{i}{axis}": v
    for c, triangle in zip("abcd", (A, B, C, D), strict=True)
    for i, xy in enumerate(triangle)
    for axis, v in zip("xy", xy, strict=True)
}
TWIN = BASE | {"w2y": 8}
CONTROLS = {"alternate_mass": (TWIN, "A")}


def center(s: dict[str, int]) -> tuple[F, F]:
    m1, m2 = [F(s[f"w{i}y"] - s[f"p{i}y"], s[f"w{i}x"] - s[f"p{i}x"]) for i in (1, 2)]
    b1, b2 = [s[f"p{i}y"] - m * s[f"p{i}x"] for i, m in ((1, m1), (2, m2))]
    u = (b2 - b1) / (m1 - m2)
    return u, m1 * u + b1


def triangle(s: dict[str, int], key: str) -> tuple[tuple[int, int], ...]:
    return tuple((s[f"{key}{i}x"], s[f"{key}{i}y"]) for i in range(3))


def answer(s: dict[str, int]) -> str:
    u, v = center(s)
    direction = 1 if s["turn"] > 0 else -1
    x, y = direction * v, -direction * u
    out = []
    for c, display in zip("abcd", DISPLAY, strict=True):
        t = triangle(s, c)
        signs = []
        for i, (ax, ay) in enumerate(t):
            bx, by = t[(i + 1) % 3]
            signs.append((bx - ax) * (y - ay) - (by - ay) * (x - ax))
        if all(v > 0 for v in signs) or all(v < 0 for v in signs):
            out.append(display)
    return "".join(sorted(out))


def plumb(s: dict[str, int], i: int) -> Plate:
    p = OpticalSurvey(
        f"SIGN / FREE HANG {i}", (-15, 15, -15, 15), theme="clay" if i == 1 else "linen"
    )
    p.rect((0, 0), (27, 27), STEEL, height=0.32)
    p.rect((0, 0), (26.3, 26.3), WOOD, height=0.21, foot=0.45)
    for px, py in ((-11, 10), (11, 10), (11, -10), (-11, -10)):
        p.plate.disk(p.xy(px, py), 0.13, BRASS, z=0.70)
    for shift in (-0.98, 0.98):
        p.rect((-9 + shift, 10), (1.48, 1.15), RUST, height=0.19, foot=0.51)
    px, py = s[f"p{i}x"], s[f"p{i}y"]
    wx, wy = s[f"w{i}x"], s[f"w{i}y"]
    p.segment((px, py), (wx, wy), IVORY, width=0.105, height=0.84)
    p.plate.disk(p.xy(wx, wy), 0.18, RUST, z=0.92)
    p.witness(
        f"p{i}", (px, py), x=f"p{i}x", y=f"p{i}y", color=BRASS, label="Pivot", z=1.18
    )
    p.witness(
        f"w{i}", (wx, wy), x=f"w{i}x", y=f"w{i}y", color=IVORY, label="Plumb", z=1.18
    )
    return p.plate


def mount(s: dict[str, int]) -> Plate:
    p = OpticalSurvey(
        "FACE-UP TROLLEY / KEYED SIGN RECESS", (-15, 15, -15, 15), theme="slate"
    )
    p.rect((0, 0), (28.2, 28.2), STEEL, height=0.25)
    p.rect((0, 0), (26.3, 26.3), WOOD, height=0.17, foot=0.51)
    pos = s["turn"]
    direction = 1 if pos > 0 else -1
    for shift in (-0.98, 0.98):
        p.rect((pos, direction * 9 + shift), (1.15, 1.48), RUST, height=0.23, foot=0.58)
    p.witness("turn", (pos, direction * 9), x="turn", color=IVORY, z=1.18)
    for x, y in ((-10, -11), (10, -11), (10, 11), (-10, 11)):
        p.plate.disk(p.xy(x, y), 0.13, BRASS, z=0.78)
    p.text((pos - 2.7 * direction, direction * 9), "Corner key", size=0.26, z=1.06)
    p.text((0, -13.47), "Trolley longitudinal rail", size=0.27, z=1.06)
    return p.plate


def pads(s: dict[str, int]) -> Plate:
    p = OpticalSurvey(
        "LEVEL TROLLEY / SUPPORT SOCKETS", (-5, 14, -14, 5), theme="linen"
    )
    p.rect((4.5, -4.5), (18.15, 18.15), STEEL, height=0.20)
    colors = ((152, 160, 118), (188, 113, 93), (72, 130, 155), (211, 176, 90))
    for c, display, color in zip("abcd", DISPLAY, colors, strict=True):
        t = triangle(s, c)
        for i, (x, y) in enumerate(t):
            p.plate.disk(p.xy(x, y), 0.18, color, z=0.47)
            p.witness(
                f"{c}{i}", (x, y), x=f"{c}{i}x", y=f"{c}{i}y", color=IVORY, z=1.18
            )
            offset = (0.32, 0.42)
            if (x, y) == (0, -3) and c == "b":
                offset = (-0.50, -0.52)
            if (x, y) == (4, -7) and c == "c":
                offset = (-0.53, -0.40)
            p.text(
                (x + offset[0] / p.scale, y + offset[1] / p.scale),
                display,
                size=0.27,
                z=1.06,
            )
    return p.plate


def plates(s: dict[str, int]) -> list[Plate]:
    return [
        plumb(s, 1),
        plumb(s, 2),
        mount(s),
        pads(s),
        spare_plate("PACKING FRAME", "Foam transport spacers", fixture="tray"),
    ]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(tuple(BASE), worlds, lambda v: plates(worlds[v]), answer)

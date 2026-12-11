"""The same tread extends through separately observed paths and open thresholds."""

from math import pi

from spatial_benchmark.dataset.authoring.service_scene import (
    BASE,
    PALETTE,
    TIMBER,
    Space,
    make_layout,
    paint,
    point,
)
from spatial_benchmark.dataset.authoring.spec import Record

FIELDS = ("sole", *(f"{a}{k}" for a in "ABCD" for k in ("sole", "face", "open")))
BASE_WORLD = dict(zip(FIELDS, (1, 0, 1, 1, 1, 1, 1, 1, 0, 1, 1, 1, 0), strict=True))
TWIN_WORLD = {**BASE_WORLD, "Cface": 1}
CONTROLS = {
    "reversed_c_trail": (TWIN_WORLD, "BC"),
    "different_sole": ({**BASE_WORLD, "sole": 0}, "A"),
    "open_far_door": ({**BASE_WORLD, "Dopen": 1}, "BD"),
}


def answer(w: dict[str, int]) -> str:
    return "".join(
        a
        for a in "ABCD"
        if w[f"{a}sole"] == w["sole"] and w[f"{a}face"] and w[f"{a}open"]
    )


def print_mark(
    s: Space, x: float, y: float, sole: int, face: int, tag: str | None = None
) -> None:
    direction = 1 if face else -1
    mud = (70, 84, 65)
    s.box((x, y - 0.10, 0.042), (0.22, 0.18, 0.035), mud, "Heel print")
    s.box(
        (x + direction * 0.26, y - 0.10, 0.043),
        (0.23, 0.32, 0.04),
        mud,
        "Rounded toe print",
    )
    s.cylinder(
        (x + direction * 0.353, y - 0.10, 0.040), 0.157, 0.04, mud, "Rounded outsole"
    )
    for j in (-1, 0, 1):
        s.box(
            (x + direction * 0.19, y - 0.1 + j * 0.097, 0.066),
            (0.07, 0.055, 0.012),
            PALETTE[6],
            "Tread gap",
        )
    s.box(
        (x + direction * 0.28, y + 0.01, 0.065),
        (0.082, 0.07, 0.014),
        PALETTE[6 if sole else 5],
        "Interrupted outer tread",
    )
    if tag:
        s.mark(f"{tag}heel", (x, y - 0.10, 0.072), PALETTE[5], 0.076)
        s.mark(f"{tag}toe", (x + direction * 0.35, y - 0.10, 0.073), PALETTE[5], 0.092)
        s.mark(
            f"{tag}key",
            (x + direction * 0.28, y + 0.01, 0.084),
            PALETTE[6 if sole else 5],
            0.068,
        )


def draw(w: dict[str, int]) -> Space:
    s = Space()
    s.floor((-0.0, 0.0), (22.0, 17.0), -0.22, (157, 145, 120))
    s.floor((-7.3, 0.0), (3.81, 12.1), 0.0, (152, 164, 138))
    for i in range(6):
        s.box(
            (-7.25 + 0.24 * (i - 2.5), 0.0, 0.021),
            (0.14, 1.14, 0.041),
            PALETTE[6],
            "Striped mat",
        )
    print_mark(s, -6.02, 0.0, w["sole"], 1, "start")
    for i, a in enumerate("ABCD"):
        y = -4.8 + 3.2 * i
        s.floor((-1.0, y), (8.9, 1.58), 0.005, (164, 159, 130))
        s.floor((5.8, y), (4.95, 1.43), 0.006, (176, 174, 151))
        s.box((-0.35, y, 0.029), (0.84, 1.51, 0.054), BASE, "Wash zone")
        for x in (-0.61, -0.37, -0.13):
            s.box((x, y, 0.06), (0.041, 1.46, 0.025), PALETTE[7], "Wash grate rib")
        for x in (-4.4, -3.45, -2.5, -1.52, 1.21, 2.19):
            print_mark(
                s,
                x,
                y + (0.21 if round(x * 4) % 2 else -0.19),
                w[f"{a}sole"],
                w[f"{a}face"],
                a if x == 2.19 else None,
            )
        for j, x in enumerate((3.28, 4.10, 5.62, 6.63)):
            lateral = -0.18 if j % 2 else 0.17
            s.cylinder(
                (x, y + lateral, 0.019),
                0.106,
                0.014,
                (120, 123, 103),
                "Worn press marks beyond the wash",
            )
        s.box(
            (3.17, y + 0.535, 0.030),
            (0.32, 0.19, 0.022),
            PALETTE[i],
            "Split survey key across both photos",
        )
        s.box(
            (3.16, y - 0.535, 0.030),
            (0.32, 0.19, 0.022),
            PALETTE[i],
            "Matching key on opposite sill edge",
        )
        for q in (-1, 1):
            s.box((4.74, y + 0.74 * q, 0.45), (0.29, 0.18, 0.90), TIMBER, "Door frame")
        if not w[f"{a}open"]:
            s.box((4.74, y, 0.44), (0.16, 1.25, 0.88), BASE, "Closed door leaf")
        s.mark(
            f"{a}gate",
            (4.50, y + 0.62, 0.14),
            PALETTE[2 if w[f"{a}open"] else 5],
            0.118,
        )
        s.box((7.60, y, 0.045), (0.62, 0.83, 0.08), PALETTE[i], "Exit letter plate")
        s.label(a, (7.61, y, 0.091), 0.55, color=PALETTE[6])
        s.clutter((7.62, y + 0.58, 0.30), size=(0.56, 0.29, 0.59))
        s.clutter((-4.60, y + 0.63, 0.23), color=BASE, size=(0.61, 0.29, 0.48))
    s.floor((-6.33, 6.48), (3.52, 2.23), 0.011, TIMBER)
    for x in (-7.45, -6.50, -5.5):
        print_mark(s, x, 6.60, 0, 1)
    s.shot(
        (-7.0, -1.3, 12.0), (-7.0, -0.3, 0.0), 6.0, "startheel", "starttoe", "startkey"
    )
    s.shot(
        (0.03, 0.0, 25.0),
        (0.03, 0.0, 0.0),
        13.8,
        *(f"{a}{k}" for a in "ABCD" for k in ("heel", "toe", "key")),
        yaw=pi / 2,
        height_pixels=535,
    )
    s.shot(
        (5.86, 0.0, 23.0),
        (5.86, 0.0, 0.0),
        14.2,
        *(f"{a}gate" for a in "ABCD"),
        height_pixels=450,
        yaw=pi / 2,
    )
    s.shot((-6.34, 5.50, 7.5), (-6.34, 6.6, 0.0), 4.85)
    return s


def decode(e: Record) -> dict[str, int]:
    result = {"sole": int(paint(e["1"], "startkey") == 6)}
    for a in "ABCD":
        result[f"{a}sole"] = int(paint(e["2"], f"{a}key") == 6)
        result[f"{a}face"] = int(
            point(e["2"], f"{a}toe")[1] > point(e["2"], f"{a}heel")[1]
        )
        result[f"{a}open"] = int(paint(e["3"], f"{a}gate") == 2)
    return result


def geometry() -> Record:
    return make_layout(FIELDS, {"base": BASE_WORLD, "twin": TWIN_WORLD}, draw, answer)

"""Two ideal cord spans and finite machined stud heads in a registered atrium."""

from math import sqrt

from spatial_benchmark.dataset.authoring.service_scene import (
    BASE,
    INK,
    PALETTE,
    STONE,
    TIMBER,
    Space,
    make_layout,
    point,
)
from spatial_benchmark.dataset.authoring.spec import Record

BRASS = (216, 169, 54)
STEEL = (155, 173, 177)
UPPER = (0, -200, 300)
LOWER = (0, 200, 100)
STUDS = {
    "A": (200, -100, 250),
    "B": (300, 50, 175),
    "C": (600, 100, 250),
    "D": (200, -100, 120),
}
G = (400, 0, 200)
H = (800, 200, 300)
NAMES = ("guide", "hook", *STUDS)
FIELDS = ("fit", *(name + axis for name in NAMES for axis in "xyz"))
BASE_WORLD = {"fit": 1} | {
    name + axis: v
    for name, p in zip(NAMES, (G, H, *STUDS.values()), strict=True)
    for axis, v in zip("xyz", p, strict=True)
}
TWIN_WORLD = BASE_WORLD | {"fit": 0}
CONTROLS = {
    "other_socket": (TWIN_WORLD, "BC"),
    "copy_height_of_A_to_D": (BASE_WORLD | {"Dz": 250}, "ACD"),
}


def distance_sq(
    p: tuple[int, ...], a: tuple[int, ...], b: tuple[int, ...]
) -> tuple[int, int]:
    direction = tuple(y - x for x, y in zip(a, b, strict=True))
    relative = tuple(y - x for x, y in zip(a, p, strict=True))
    dot = sum(d * r for d, r in zip(direction, relative, strict=True))
    length = sum(d * d for d in direction)
    square = sum(r * r for r in relative)
    if dot <= 0:
        return square, 1
    if dot >= length:
        return sum((x - y) ** 2 for x, y in zip(b, p, strict=True)), 1
    return square * length - dot * dot, length


def measurements(w: dict[str, int], key: str) -> tuple[int, ...]:
    return tuple(w[key + axis] for axis in "xyz")


def distances(w: dict[str, int], letter: str) -> list[tuple[int, int]]:
    start = UPPER if w["fit"] else LOWER
    p, g, h = (measurements(w, key) for key in (letter, "guide", "hook"))
    return [distance_sq(p, start, g), distance_sq(p, g, h)]


def answer(w: dict[str, int]) -> str:
    return "".join(
        letter
        for letter in STUDS
        if any(n < 27**2 * d for n, d in distances(w, letter))
    )


def draw(w: dict[str, int]) -> Space:
    s = Space()
    s.floor((3.82, 0), (12, 7.4), z=0, color=STONE)
    for y in (-3, -2, -1, 0, 1, 2, 3):
        s.beam(
            (-0.95, y, 0.013),
            (8.91, y, 0.013),
            0.029,
            BRASS,
            "Atrium longitudinal datum strip",
        )
    for x in range(9):
        s.beam((x, -3.3, 0.014), (x, 3.3, 0.014), 0.031, STEEL, "Atrium cross strip")
    s.box((-0.26, 0, 1.87), (0.26, 5.6, 3.74), STONE, "Anchor equipment wall")
    s.box(
        (-0.06, 0, 3.80),
        (1.18, 5.25, 0.19),
        BASE,
        "Upper protective hood over both sockets",
    )
    for y in (-2.0, 2.0):
        s.box(
            (0.65, y, 0.025),
            (0.29, 0.32, 0.048),
            STEEL,
            "Matching floor alignment tab at the socket axis",
        )
    for key, anchor, active in (
        ("high", UPPER, w["fit"]),
        ("low", LOWER, 1 - w["fit"]),
    ):
        x, y, z = (p / 100 for p in anchor)
        s.box((x - 0.06, y, z), (0.24, 0.48, 0.47), BASE, "Anchor socket housing")
        s.box(
            (x + 0.14, y, z),
            (0.10, 0.34, 0.33),
            BRASS if active else INK,
            "Fitted locking collar" if active else "Empty socket",
        )
        s.mark(
            key,
            (x + 0.17, y - 0.211, z),
            PALETTE[1 if key == "high" else 0],
            0.105,
            face="front",
        )
        if active:
            s.mark(
                "fit", (x + 0.17, y - 0.21, z + 0.177), PALETTE[6], 0.118, face="front"
            )
    for name, color in (("guide", STEEL), ("hook", BRASS)):
        x, y, z = (v / 100 for v in measurements(w, name))
        s.beam(
            (x, y + 0.34, z),
            (x, y + 1.05, z),
            0.12,
            BASE,
            "Fitting independent support arm",
        )
        s.beam((x, y + 1.04, 0.02), (x, y + 1.04, z), 0.12, BASE, "Fitting stand")
        s.box(
            (x, y, z),
            (0.23, 0.37, 0.31),
            color,
            "Silver eyelet body" if name == "guide" else "Hook clamp",
        )
        s.mark(name + "top", (x, y, z + 0.17), color, 0.10)
        s.mark(name + "side", (x, y - 0.197, z), color, 0.10, face="front")
    for i, letter in enumerate(STUDS):
        x, y, z = (v / 100 for v in measurements(w, letter))
        color = PALETTE[i]
        s.beam(
            (x, y - 0.52, 0.03),
            (x, y - 0.52, z),
            0.076,
            BASE,
            "Offset stud support upright",
        )
        s.beam((x, y - 0.52, z), (x, y - 0.24, z), 0.082, BASE, "Stud support arm")
        s.cylinder((x, y, z), 0.27, 0.54, color, "Finite machined stud head")
        s.mark(letter + "top", (x, y, z + 0.282), color, 0.10)
        s.mark(letter + "side", (x, y - 0.282, z), color, 0.10, face="front")
        s.label(letter, (x + 0.35, y - 0.24, z + 0.082), 0.26, face="front", color=INK)
        floor_offset = -0.44 if letter == "D" else 0.41
        s.label(letter, (x - 0.28, y + floor_offset, 0.026), 0.32, color=INK)
    s.floor((2.3, 5.2), (4.2, 2.5), z=0.0)
    s.box(
        (2.3, 5.2, 0.35), (2.75, 1.33, 0.65), TIMBER, "Shelf for detached unused hook"
    )
    for r in (0.26, 0.35, 0.44):
        s.cylinder((1.69, 5.09, 0.738 + r * 0.04), r, 0.024, BASE, "Wound loose cord")
    s.box((3.05, 5.16, 0.80), (0.26, 0.42, 0.13), BRASS, "Unfitted spare hook")
    for x, y in ((1.5, -2.89), (6.4, 3.04), (7.7, -2.46)):
        s.clutter((x, y, 0.31), size=(0.65, 0.54, 0.60))
    s.shot((2.85, -2.82, 2.21), (-0.14, -0.16, 2.21), 6.4, "fit", "high", "low")
    plan = tuple(name + "top" for name in NAMES if name != "D")
    side = tuple(name + "side" for name in NAMES)
    s.shot((4.0, 0, 23), (4.0, 0, 0), 11.2, *plan)
    s.shot((5.0, -19, 2.10), (5.0, 0, 2.10), 8.8, *side)
    s.shot((5.32, 7.00, 4.63), (2.30, 5.2, 0.61), 4.65)
    return s


def decode(e: Record) -> dict[str, int]:
    photo, plan, side = (e[str(i)] for i in range(1, 4))
    fit, high, low = (point(photo, name)[1] for name in ("fit", "high", "low"))
    if abs(high - low) < 28 or abs(abs(fit - high) - abs(fit - low)) < 12:
        raise ValueError("The active collar must remain bound to one anchor.")
    values = {"fit": int(abs(fit - high) < abs(fit - low))}
    # Orthographic views have the same physically numbered one-metre paving bays.
    for key in NAMES:
        pkey = "A" if key == "D" else key
        px, py = point(plan, pkey + "top")
        _, pz = point(side, key + "side")
        x = 4 + (px - 560) * 11.2 / 1120
        y = (380 - py) * 11.2 / 1120
        z = 2.10 + (380 - pz) * 8.8 / 1120
        values[key + "x"] = round(x * 4) * 25
        values[key + "y"] = round(y * 4) * 25
        values[key + "z"] = round(z * 20) * 5
    return values


def audit(e: Record) -> Record:
    w = decode(e)
    margins = {}
    for letter in STUDS:
        nominal = min(sqrt(n / d) / 100 for n, d in distances(w, letter))
        bounds = [max(0, nominal - 0.14), nominal + 0.14]
        if bounds[1] >= 0.27 and bounds[0] <= 0.39:
            raise ValueError(
                f"Finite stud {letter} is unresolved under the native error envelope."
            )
        margins[letter] = bounds
    return {"center_to_span_enclosure_m": margins}


def geometry() -> Record:
    return make_layout(FIELDS, {"base": BASE_WORLD, "twin": TWIN_WORLD}, draw, answer)

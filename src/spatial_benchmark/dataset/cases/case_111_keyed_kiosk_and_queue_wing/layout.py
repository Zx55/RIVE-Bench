"""Photograph independent keyed components below a fixed exhibition canopy."""

from math import cos, radians, sin

from spatial_benchmark.dataset.authoring.service_scene import Color, Space, make_layout
from spatial_benchmark.dataset.authoring.spec import Record

from .plan import (
    ARC,
    BOUNDS_X,
    BOUNDS_Y,
    EYE_HEIGHT,
    EYES,
    OPTIONS,
    OTHER_Y,
    RADIUS,
    SLEEVE_CENTER,
    WING_BASE,
    WING_CAP,
    WING_FRAME,
    WING_X,
    fields,
    verdict,
)
from .plan import CASE_ID, QUERY, QUESTION, RELEASE, SOURCE, TITLE

__all__ = [
    "CASE_ID",
    "OPTIONS",
    "QUERY",
    "QUESTION",
    "RELEASE",
    "SOURCE",
    "TITLE",
    "layout",
]
TEAL: Color = (66, 100, 98)
STONE: Color = (163, 156, 138)
PALE: Color = (199, 186, 155)
BRASS: Color = (238, 165, 53)
AQUA: Color = (59, 193, 214)
RUST: Color = (204, 89, 57)
WHITE: Color = (245, 241, 213)
EYE_COLORS: tuple[Color, ...] = (
    (227, 138, 54),
    (45, 144, 198),
    (72, 174, 95),
    (180, 103, 164),
)
STEEL: Color = (89, 107, 110)
WOOD: Color = (137, 111, 81)


def radial(
    center: tuple[float, float], angle: int, radius: float, z: float
) -> tuple[float, float, float]:
    return (
        center[0] + radius * cos(radians(angle)),
        center[1] + radius * sin(radians(angle)),
        z,
    )


def stripe(
    room: Space, center: tuple[float, float], heading: int, z: float, name: str
) -> None:
    points = [
        radial(center, heading + degree, RADIUS + 0.018, z)
        for degree in range(ARC[0], ARC[1] + 1, 2)
    ]
    for a, b in zip(points[:-1], points[1:], strict=True):
        room.beam(a, b, 0.082, WHITE, name)


def axis(
    room: Space,
    prefix: str,
    frame: tuple[tuple[float, float], tuple[float, float]],
    height: float,
    size: float,
) -> tuple[str, str, str]:
    (x0, x1), (y0, y1) = frame
    names = (prefix + "O", prefix + "X", prefix + "Y")
    points = ((x0, y0), (x1, y0), (x0, y1))
    texts = (f"X {x0:g}  Y {y0:g}", f"X {x1:g}", f"Y {y1:g}")
    for i, (name, text, (x, y)) in enumerate(zip(names, texts, points, strict=True)):
        room.mark(name, (x, y, height), AQUA if i else RUST, size * 0.5)
        dx = 0.28 if i != 1 else -0.28
        dy = 0.25 if i != 2 else -0.25
        room.label(text, (x + dx, y + dy, height + 0.003), size)
    return names


def gallery(room: Space) -> None:
    room.floor((4.0, 2.0), (39.0, 25.5), color=STONE)
    room.box((2.7, -8.75, 1.85), (31.5, 0.18, 3.7), PALE, "Gallery rear partition")
    room.box((-10.70, 3.0, 1.85), (0.18, 23.0, 3.7), PALE, "Gallery left partition")
    room.box((4.25, 10.48, 1.85), (29.8, 0.18, 3.7), PALE, "Gallery right partition")
    room.box((11.5, 2.26, 2.0), (0.20, 9.80, 4.0), PALE, "Far gallery wall")
    for y in range(-8, 11, 2):
        room.box((2.7, float(y), 0.003), (31.3, 0.012, 0.006), WOOD, "Floor seam")
    for x in range(-10, 22, 2):
        room.box((float(x), 0.70, 0.003), (0.012, 19.3, 0.006), WOOD, "Floor seam")
    for x, y in ((-6.95, 7.43), (7.85, 7.7), (-6.3, -4.8), (13.2, 6.9), (19.9, 5.6)):
        room.clutter((x, y, 0.28), WOOD, (0.67, 0.47, 0.54))
    for x in (11.8, 14.4, 16.85):
        room.box((x, -5.7, 0.47), (1.76, 0.70, 0.95), STEEL, "Side display cabinet")
        room.box((x, -5.7, 0.99), (1.92, 0.77, 0.10), WOOD, "Spare-cabinet worktop")
        room.clutter((x, -5.61, 1.22), WOOD, (0.46, 0.31, 0.35))


def inspection_sleeve(room: Space) -> None:
    x, y = SLEEVE_CENTER
    room.box((x, y, 0.39), (5.78, 5.37, 0.80), WOOD, "Service cradle")
    room.cylinder((x, y, 1.00), RADIUS, 0.40, TEAL, "Detached curved sleeve")
    room.cylinder((x, y, 1.205), 1.88, 0.033, STEEL, "Protected inner sleeve")
    stripe(room, SLEEVE_CENTER, 0, 1.228, "Uninstalled actual white stripe")
    room.box(
        (x + 2.13, y, 1.19), (0.28, 0.26, 0.12), STEEL, "Asymmetric keyed sleeve notch"
    )
    room.label("LOCAL SLEEVE KEY", (x + 2.35, y - 0.38, 0.817), 0.148)
    room.label("DETACHED SLEEVE", (x - 0.13, y + 0.25, 1.23), 0.29)
    room.label("INSTALLED STRIPE DATUM Z 1.55 m", (x - 0.11, y - 0.47, 1.23), 0.152)
    for k, p, size, paint in (
        ("localCenter", (x, y, 1.26), 0.071, AQUA),
        ("localKey", (x + 2.19, y, 1.269), 0.060, RUST),
        ("localRim", (x - RADIUS, y, 1.24), 0.075, BRASS),
        ("arcLower", radial(SLEEVE_CENTER, ARC[0], RADIUS, 1.289), 0.060, BRASS),
        ("arcUpper", radial(SLEEVE_CENTER, ARC[1], RADIUS, 1.289), 0.060, BRASS),
        ("localSize0", (x - 2.5, y - 2.29, 0.823), 0.064, AQUA),
        ("localSize1", (x + 2.5, y - 2.29, 0.823), 0.064, AQUA),
    ):
        room.mark(k, p, paint, size)
    room.label("0", (x - 2.5, y - 2.47, 0.815), 0.14)
    room.label("5 m", (x + 2.5, y - 2.47, 0.815), 0.14)
    room.shot(
        (x, y, 16),
        (x, y, 0),
        6.26,
        "localCenter",
        "localKey",
        "localRim",
        "arcLower",
        "arcUpper",
        "localSize0",
        "localSize1",
        height_pixels=1370,
    )


def installed_sleeve(room: Space, turned: bool) -> None:
    room.cylinder((0, 0, 1.13), RADIUS, 2.26, TEAL, "Curved opaque kiosk body")
    room.cylinder((0, 0, 2.37), 2.93, 0.17, STEEL, "Fixed bullnose canopy")
    room.cylinder((0, 0, 0.21), 2.05, 0.40, STEEL, "Recessed structural collar")
    stripe(
        room, (0, 0), 90 if turned else 0, EYE_HEIGHT, "Installed actual white stripe"
    )
    for key, (x, y), paint in (
        ("xSeat", (2.60, 0.0), BRASS),
        ("ySeat", (0.0, 2.60), AQUA),
    ):
        room.box(
            (x, y, 0.115), (0.49, 0.42, 0.23), STEEL, "Compatible collar-index seat"
        )
        room.box((x, y, 0.246), (0.29, 0.22, 0.041), TEAL, "Seat hollow rim")
        room.mark(key, (x + 0.16, y + 0.16, 0.242), paint, 0.044)
    key_x, key_y = (0.0, 2.60) if turned else (2.60, 0.0)
    room.box(
        (key_x, key_y, 0.49), (0.28, 0.31, 0.33), STEEL, "Engaged black collar lug"
    )
    room.mark("activeKey", (key_x, key_y, 0.68), RUST, 0.099)
    for label, x, y in (("+X", 2.60, 0.0), ("+Y", 0.0, 2.60)):
        room.label(
            label, (x + 0.245, y + 0.213, 0.126), 0.136, face="front", color=WHITE
        )
    room.mark("surveyCenter", (0, 0, 2.472), BRASS, 0.12)
    room.label("SLEEVE AXIS", (0.05, -0.38, 2.464), 0.23)
    room.shot(
        (3.00, 3.00, 0.97),
        (1.44, 1.44, 0.405),
        5.00,
        "xSeat",
        "ySeat",
        "activeKey",
        height_pixels=350,
    )


def wing_and_survey(room: Space) -> None:
    room.box(
        (4.0, 1.55, 2.47), (1.36, 4.82, 0.17), STEEL, "Fixed overhead queue awning"
    )
    for y in (-1.12, 3.96):
        room.beam((3.35, y, 2.52), (4.75, y, 2.52), 0.082, BRASS, "Overhead hanger")
    for i, y in enumerate((0.0, OTHER_Y)):
        room.box(
            (4.0, y, 0.11),
            (0.31, 0.87, 0.22),
            TEAL,
            "Fixed interchangeable wing socket",
        )
        extent = (0.23, 0.082, 0.066)
        for end in (-1, 1):
            room.box(
                (4.0, y + end * 0.372, 0.224), extent, STEEL, "Wing socket bracket"
            )
        room.label("MOUNT " + str(i + 1), (3.83, y, 0.018), 0.18)
    room.box(
        (4.0, 0.0, (WING_CAP + 0.185) / 2),
        (WING_X[1] - WING_X[0], WING_BASE[1] - WING_BASE[0], WING_CAP - 0.185),
        TEAL,
        "Fitted opaque queue wing",
    )
    height = WING_CAP + 0.065
    wing_axes = axis(room, "wing", WING_FRAME, height, 0.134)
    for x, y in ((3.25, -0.71), (4.75, -0.71), (3.25, 3.72)):
        room.box(
            (x, y, height - 0.071),
            (0.12, 0.25, 0.12),
            WOOD,
            "Hanging matched wing datum",
        )
        room.beam(
            (x, y, height - 0.02), (x, y, 2.42), 0.041, STEEL, "Overhead datum mount"
        )
    room.mark("wingLower", (WING_X[0], WING_BASE[0], height), BRASS, 0.062)
    room.mark("wingUpper", (WING_X[1], WING_BASE[1], height), BRASS, 0.062)
    for x, y in ((WING_X[0], WING_BASE[0]), (WING_X[1], WING_BASE[1])):
        room.beam(
            (x, y, WING_CAP - 0.021),
            (x, y, height - 0.008),
            0.037,
            STEEL,
            "Wing extent bracket",
        )
    for name, z, paint in (
        ("wingBaseBand", 0.31, BRASS),
        ("wingSightLevel", EYE_HEIGHT, AQUA),
        ("wingTopBand", 1.91, BRASS),
    ):
        room.mark(name, (WING_X[0] - 0.012, 0.0, z), paint, 0.051, face="front")
    room.label(
        "Z 1.55 m",
        (WING_X[0] - 0.026, -0.042, EYE_HEIGHT - 0.139),
        0.101,
        face="front",
        color=WHITE,
    )
    for k, (x, y), color in zip(OPTIONS, EYES.values(), EYE_COLORS, strict=True):
        room.cylinder((x, y, 0.025), 0.23, 0.05, STEEL, "Floor observer stud")
        room.mark(k, (x, y, 0.054), color, 0.121)
        room.label(k, (x + 0.31, y + 0.29, 0.028), 0.34)
    survey_axes = axis(room, "survey", (BOUNDS_X, BOUNDS_Y), 0.026, 0.25)
    room.shot((11.0, -8.3, 2.99), (14.5, -5.6, 1.04), 5.22, height_pixels=970)
    room.shot(
        (0.0, 3.70, 19.0),
        (0.0, 3.70, 0),
        20.2,
        *survey_axes,
        "surveyCenter",
        *OPTIONS,
        height_pixels=1100,
    )
    room.shot(
        (3.17, 1.5, 1.14),
        (4.35, 1.5, 1.58),
        5.13,
        *wing_axes,
        "wingLower",
        "wingUpper",
        "wingBaseBand",
        "wingSightLevel",
        "wingTopBand",
        height_pixels=870,
    )


def draw(state: dict[str, int]) -> Space:
    room = Space(lighting=(0.72, 414))
    gallery(room)
    inspection_sleeve(room)
    installed_sleeve(room, state == fields(True))
    wing_and_survey(room)
    return room


def layout() -> Record:
    from .plan import FIELDS

    return make_layout(
        FIELDS, {"base": fields(False), "twin": fields(True)}, draw, verdict
    )

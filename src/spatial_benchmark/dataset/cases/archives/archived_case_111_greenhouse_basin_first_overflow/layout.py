"""Greenhouse bench basin with four independently routed non-siphoning lips."""

from spatial_benchmark.dataset.authoring.service_scene import (
    PALETTE,
    Space,
    make_layout,
)
from spatial_benchmark.dataset.authoring.spec import Record

CASE_ID = "greenhouse_basin_first_overflow"
TITLE = "Greenhouse overflow trays"
QUERY = "first_open_lip_tray"
QUESTION = (
    "The basin starts dry and the water rises slowly. The fitted round plug seals "
    "its outlet. Which tray receives water first? Choose one."
)
OPTIONS = {k: f"Tray {k}" for k in "ABCD"}
FIELDS = tuple([f"lip{k}" for k in OPTIONS] + [f"open{k}" for k in OPTIONS])
LIPS = (210, 530, 370, 690)
FLOOR = 0.557
VESSEL_Y = 0.30
CLOSED = (247, 110, 63)
MINT = (71, 218, 164)
SKIRT = (109, 139, 118)
WALL = (151, 165, 139)
TRAY = (148, 123, 90)
COORD = (-1.2, -0.4, 0.4, 1.2)
SOURCE = (1, 3)
RELEASE = (1, 2, 3)


def record(cap: str) -> dict[str, int]:
    return dict(zip(FIELDS, (*LIPS, *(int(k != cap) for k in OPTIONS)), strict=True))


WORLDS = {"base": record("A"), "twin": record("C")}


def verdict(w: dict[str, int]) -> str:
    return min((k for k in OPTIONS if w[f"open{k}"]), key=lambda k: w[f"lip{k}"])


def greenhouse(w: dict[str, int]) -> Space:
    s = Space(lighting=(0.55, 440))
    s.floor((0.3, 0.2), (7.0, 6.8), color=(183, 182, 155))
    s.box((0, 2.7, 1.15), (5.95, 0.22, 2.25), (145, 160, 134), "Greenhouse framing")
    for x in (-2.23, -0.73, 0.77, 2.27):
        s.box((x, 2.54, 1.37), (1.40, 0.075, 1.51), (147, 181, 154), "Glazing panels")
    for x in (-2.97, -1.47, 0.02, 1.52, 3.0):
        s.box((x, 2.49, 1.36), (0.074, 0.13, 1.65), SKIRT, "Greenhouse ribs")
    for y in (-1.35, 1.16):
        for x in (-1.55, 1.55):
            s.box((x, y, 0.22), (0.105, 0.114, 0.44), SKIRT, "Basin stand")
    s.box(
        (0, 0.66, FLOOR - 0.049),
        (3.20, 1.95, 0.10),
        WALL,
        "Shallow planter basin floor",
    )
    for x in (-1.62, 1.62):
        s.box((x, 0.66, 1.025), (0.11, 1.95, 1.0), WALL, "Basin side")
    # Hollow square openings through a fixed wall; the lowest z is the lip.
    for k, x, h, color in zip(OPTIONS, COORD, LIPS, PALETTE[:4], strict=True):
        z = FLOOR + h / 1000
        half = 0.087
        for c in (-0.242, 0.242):
            s.box((x + c, VESSEL_Y, 1.036), (0.312, 0.12, 0.96), WALL, "Basin wall")
        s.box(
            (x, VESSEL_Y, (FLOOR + z) / 2),
            (0.174, 0.12, z - FLOOR),
            WALL,
            "Fixed lip below inlet",
        )
        above = z + 0.146
        top = 1.516
        s.box(
            (x, VESSEL_Y, (above + top) / 2),
            (0.174, 0.12, top - above),
            WALL,
            "Fixed lintel over inlet",
        )
        for dx in (-half, half):
            s.box(
                (x + dx, 0.22, z + 0.07), (0.018, 0.10, 0.159), color, "Nozzle rim side"
            )
        for dz in (0, 0.146):
            s.box((x, 0.22, z + dz), (0.181, 0.10, 0.017), color, "Nozzle rim edge")
        s.mark("lip" + k, (x, 0.365, z), color, 0.036, face="back")
        s.mark("tray" + k, (x, -0.94, 0.194), color, 0.055)
        s.label(k, (x, -1.36, 0.034), 0.140)
        if not w["open" + k]:
            s.box(
                (x, 0.160, z + 0.073),
                (0.175, 0.065, 0.151),
                (77, 88, 69),
                "Seated rubber stopper",
            )
            s.mark("blind", (x, 0.14, z + 0.156), CLOSED, 0.066)
        for dx in (-0.065, 0.065):
            s.beam(
                (x + dx, 0.165, z + 0.07),
                (x + dx, -0.11, z + 0.044),
                0.025,
                color,
                "Sloped nozzle side",
            )
        s.beam(
            (x, 0.165, z - 0.008),
            (x, -0.11, z - 0.038),
            0.018,
            color,
            "Lowest inlet flow line",
        )
        for i in range(-4, 5):
            u = x + i * 0.014
            s.beam(
                (u, -0.105, z - 0.038),
                (u, -0.806, 0.247),
                0.018,
                color,
                "Continuous downhill chute floor",
            )
        for dx in (-0.054, 0.054):
            s.beam(
                (x + dx, -0.10, z + 0.046),
                (x + dx, -0.77, 0.28),
                0.032,
                color,
                "Continuous chute side",
            )
        s.box((x, -0.92, 0.15), (0.53, 0.57, 0.11), TRAY, "Receiving tray base")
        for dx in (-0.265, 0.265):
            s.box((x + dx, -0.92, 0.18), (0.035, 0.57, 0.16), TRAY, "Tray side")
        s.box((x, -0.647, 0.18), (0.54, 0.035, 0.16), TRAY, "Tray back")
    x = -1.89
    s.box((x, 0.39, 1.06), (0.095, 0.10, 1.10), SKIRT, "Vertical calibration bar")
    for name, z in (("zero", 0.557), ("metric", 1.557)):
        s.mark(name, (x, 0.449, z), MINT, 0.044, face="back")
    s.box((2.15, 2.06, 0.46), (1.4, 0.77, 0.10), TRAY, "Potting bench")
    for x in (1.25, 1.79, 2.69):
        s.clutter((x, 2.14, 0.71), (149, 119, 94), (0.40, 0.46, 0.40))
        s.clutter((x, 1.18, 0.23), SKIRT, (0.65, 0.48, 0.44))
    for x, y in [(-2.49, 0.32), (-2.76, 0.76), (2.72, -1.1), (2.48, -0.72)]:
        s.cylinder((x, y, 0.30), 0.165, 0.47, (134, 107, 82), "Plant container")
        s.beam((x, y, 0.48), (x + 0.07, y, 0.90), 0.034, (95, 127, 69), "Plant stem")
    s.shot(
        (0.11, 2.34, 1.12),
        (0.11, 0, 1.12),
        4.35,
        *(f"lip{k}" for k in OPTIONS),
        "zero",
        "metric",
    )
    s.shot((3.80, 3.10, 1.72), (2.49, 2.1, 0.55), 2.95)
    s.shot(
        (0, -0.53, 10),
        (0, -0.53, 0),
        4.08,
        *(f"tray{k}" for k in OPTIONS),
        "blind",
        height_pixels=860,
    )
    return s


def layout() -> Record:
    return make_layout(FIELDS, WORLDS, greenhouse, verdict)

"""Two signed orthogonal views of an actual joined tube and its calibrated jig."""

from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderRequest,
)
from spatial_benchmark.dataset.authoring.survey_chart import Chart, chart_session
from spatial_benchmark.dataset.case import RenderPreset

from .layout import GRID_MM, PIPE_HALF, guide_points, role_for

TILE = (185, 175, 150)
TIMBER = (173, 133, 98)
TEAL = (53, 112, 116)
GOLD = (218, 151, 56)
STEEL = (147, 164, 169)
IRON = (66, 79, 85)
BLUE = (43, 149, 201)
VIOLET = (147, 89, 193)
MINT = (40, 155, 114)
RED = (177, 68, 58)
CREAM = (240, 220, 158)
ORANGE = (217, 102, 38)
LOCKS = (GOLD, RED, STEEL, BLUE, GOLD, RED)
CHECKS = ((177, 70, 60), (198, 141, 54), (65, 115, 172), (53, 151, 112))


def backdrop(c: Chart) -> None:
    c.box("Survey inspection plate", (0, 0), (11, 8, 0.18), -0.24, TILE)
    for i in range(-5, 6):
        c.rod("Straight survey scale", (i, -4), (i, 4), 0.018, -0.137, STEEL)
        c.rod("Transverse survey scale", (-5, i), (5, i), 0.018, -0.137, STEEL)
    for key, p, color in (
        ("origin", (-4.58, -2.9), CREAM),
        ("east", (-2.58, -2.9), ORANGE),
        ("north", (-4.58, -0.9), BLUE),
    ):
        c.disc("Fixed rectangular station datum", p, 0.15, 0.08, 0.35, IRON)
        c.witness(key, p, color, 0.42, 0.087)


def cross_section(c: Chart, world: Record, role: int, spare: bool = False) -> None:
    axis, depth_axis = (0, 1) if role == 1 else (1, 0)
    tube = world["pipe"]
    half = PIPE_HALF / GRID_MM
    origin_shift = 2.9 if role == 1 else 1.15
    for i, (first, second) in enumerate(zip(tube, tube[1:], strict=False)):
        a, b = ([v / GRID_MM for v in p] for p in (first, second))
        center = tuple((x + y) / 2 for x, y in zip(a, b, strict=True))
        ext = [abs(x - y) + 2 * half for x, y in zip(a, b, strict=True)]
        c.box(
            f"Welded member {i}",
            (center[axis] - origin_shift, center[2] - 2.3),
            (ext[axis], ext[2], ext[depth_axis]),
            3 - center[depth_axis],
            TEAL,
            0.009,
        )
    projected = {}
    for i, world_point in enumerate(tube):
        x, z = (
            world_point[axis] / GRID_MM - origin_shift,
            world_point[2] / GRID_MM - 2.3,
        )
        thickness = 3 - world_point[depth_axis] / GRID_MM
        color = LOCKS[i]
        c.disc("Visible engraved metal collar", (x, z), 0.21, 0.38, thickness, IRON)
        projected.setdefault((x, z), (thickness, i, color))
        if thickness > projected[(x, z)][0]:
            projected[(x, z)] = (thickness, i, color)
    c.rod(
        "Common workpiece elevation datum",
        (-3.72, -2.3),
        (3.65, -2.3),
        0.066,
        0.86,
        STEEL,
    )
    c.witness("z_origin", (-3.53, -2.3), GOLD, 1.06, 0.089)
    aliases = {}
    for p, (depth, i, rgb) in projected.items():
        c.witness(f"p{i}", p, rgb, depth + 0.27, 0.087)
        aliases[p] = f"p{i}"
    for j, p in enumerate(tube):
        coord = p[axis] / GRID_MM - origin_shift, p[2] / GRID_MM - 2.3
        c.markers[f"p{j}"] = c.markers[aliases[coord]]
    c.box(
        "Square brass flange" if not spare else "Small incompatible round seat",
        (tube[0][axis] / GRID_MM - origin_shift, 1.31),
        (0.56, 0.82, 0.27),
        3.1,
        GOLD if not spare else IRON,
    )
    u = tube[0][axis] / GRID_MM - origin_shift
    rgb = VIOLET if role == 1 else MINT
    if not spare:
        c.rod("Rigid axis stem from flange", (u, 1.45), (u, 2.59), 0.093, 4.1, rgb)
        c.rod(
            "Clear upper survey direction", (u, 2.59), (u + 1.13, 2.59), 0.112, 4.1, rgb
        )
        c.box(
            "Matching colored surveying tip",
            (u + 1.13, 2.59),
            (0.18, 0.31, 0.22),
            4.14,
            rgb,
        )
        c.text(
            "Survey arm stamping",
            "X+" if role == 1 else "Y+",
            (u + 0.78, 2.97),
            0.23,
            0.27,
            rgb,
        )
    for index, p in enumerate(((-3.1, -2.54), (1.8, -2.54))):
        c.box(f"Braced fixture stand {index}", p, (1.02, 0.34, 0.37), 0.04, STEEL)


def probe_plan(c: Chart, world: Record) -> None:
    c.box("Keyed checking bay", (0, 0), (9.3, 5.7, 0.19), 0.014, STEEL)
    c.box("Brass square mounting flange", (-2.9, -1.15), (0.49, 0.46, 0.29), 0.24, GOLD)
    c.witness("flange", (-2.9, -1.15), GOLD, 0.49, 0.091)
    c.rod(
        "Crosswise reference standoff",
        (-2.90, -1.15),
        (-2.90, -1.71),
        0.112,
        0.188,
        VIOLET,
    )
    for start, end, rgb, label, tag in (
        ((-2.90, -1.71), (-1.86, -1.71), VIOLET, "X+", (-2.15, -2.02)),
        ((-2.90, -1.15), (-2.90, 0.48), MINT, "Y+", (-3.32, -0.05)),
    ):
        c.rod("Keyed fixed coordinate arm", start, end, 0.112, 0.188, rgb)
        c.disc("Rigid coordinate arm tip", end, 0.107, 0.2, 0.202, rgb)
        c.text("Matching arm stamping", label, tag, 0.08, 0.24, rgb)
    for letter, (x, y, _), rgb in zip("ABCD", world["probes"], CHECKS, strict=True):
        p = x / GRID_MM - 2.9, y / GRID_MM - 1.15
        c.box(
            f"Four identical check-frame footprints {letter}",
            p,
            (0.46, 0.46, 0.2),
            0.28,
            rgb,
            0.01,
        )
        c.witness(letter, p, rgb, 0.42, 0.088)
        c.text(
            "Stamped check-frame tag", letter, (p[0] + 0.40, p[1] + 0.19), 0.135, 0.23
        )


def elevation(c: Chart, world: Record) -> None:
    c.box("Vertical locating guide", (-3.64, 0.7), (0.45, 4.3, 0.27), 0.29, IRON)
    # The upper mark stays fixed. Its spacing from the lower stop is the full travel.
    c.witness("stop_upper", (-3.62, 1.7), GOLD, 0.51, 0.094)
    c.witness("stop_lower", (-3.62, 1.7 - world["drop"] / GRID_MM), RED, 0.51, 0.08)
    c.witness("baseline", (-2.83, -2.3), GOLD, 0.43, 0.090)
    c.box(
        "Reference floor mounting surface", (0, -2.47), (8.52, 0.32, 0.33), 0.25, STEEL
    )
    for index, (letter, (_, _, z), rgb) in enumerate(
        zip("ABCD", world["probes"], CHECKS, strict=True)
    ):
        x = -1.77 + index * 1.65
        y = z / GRID_MM - 2.3
        c.box(
            "Adjustable support for checking block",
            (x, (y - 2.3) / 2),
            (0.19, y + 2.3, 0.24),
            0.31,
            STEEL,
        )
        c.box(
            f"Fixed elevation check head {letter}",
            (x, y),
            (0.46, 0.46, 0.29),
            0.36,
            rgb,
            0.002,
        )
        c.witness(letter, (x, y), rgb, 0.55, 0.085)
        c.text(
            f"Engraved height tag {letter}", letter, (x + 0.39, y + 0.12), 0.10, 0.23
        )


def guide(c: Chart, world: Record) -> None:
    """Show the fitted groove of the keyed carriage without any checking head."""
    c.box("Fitted dogleg guide block", (0, 0.25), (6.7, 4.3, 0.34), 0.18, STEEL)
    for tick in range(-3, 4):
        c.rod(
            "Guide section height datum",
            (tick, -1.89),
            (tick, 2.39),
            0.021,
            0.36,
            STEEL,
        )
    for tick in range(-1, 3):
        c.rod(
            "Guide section lateral datum",
            (-3.29, tick),
            (3.29, tick),
            0.021,
            0.36,
            STEEL,
        )
    c.box("Brass square keyed carriage", (0, 1), (0.43, 0.43, 0.18), 0.53, GOLD)
    points = [
        (x / GRID_MM, 1 + z / GRID_MM)
        for x, _, z in guide_points(world["drop"], world["knee"], world["slide"])
    ]
    # Layer a narrow dark running surface inside the entrance/exit groove.
    for first, second in zip(points[:-1], points[1:], strict=True):
        c.rod("Outer guide groove", first, second, 0.39, 0.38, IRON)
        c.rod("Inner slot floor", first, second, 0.16, 0.51, TEAL)
    for key, at, rgb in zip(
        ("upper", "before_transfer", "after_transfer", "lower"),
        points,
        (GOLD, CREAM, BLUE, RED),
        strict=True,
    ):
        c.disc("Guide registration rivet", at, 0.15, 0.09, 0.63, IRON)
        c.witness(key, at, rgb, 0.71, 0.091)
    c.text("Fitted guide plate title", "KEYED GUIDE / X-Z VIEW", (0, 3.06), 0.21, 0.40)
    c.text("Start engraving", "UPPER STOP", (0, 1.59), 0.43, 0.23)
    end = world["slide"] / GRID_MM
    c.text("End engraving", "LOWER STOP", (end, -1.46), 0.44, 0.23)
    c.text("No rotation label", "CARRIAGE STAYS KEYED", (0, -1.68), 0.43, 0.24)
    c.rod("Fixed X registration arm", (-0.72, 2.39), (0.77, 2.39), 0.105, 0.43, VIOLET)
    c.rod("X arm arrow lower", (0.77, 2.39), (0.53, 2.23), 0.078, 0.43, VIOLET)
    c.rod("X arm arrow upper", (0.77, 2.39), (0.53, 2.55), 0.078, 0.43, VIOLET)
    c.text("Signed jig reference", "X+", (1.16, 2.39), 0.44, 0.24, VIOLET)
    c.text("Scale caption", "GRID 100 mm", (0.75, -2.75), 0.15, 0.20)


def session(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    def make(capture: Capture, dressed: bool) -> Chart:
        role, name = role_for(capture.variant, capture.view.id)
        c = Chart((0, 0), 10.7, upright=role in (1, 2, 4, 5, 6))
        backdrop(c)
        world = layout["states"][name]
        if role in (1, 2, 5):
            cross_section(c, world, 1 if role == 5 else role, spare=role == 5)
        elif role == 3:
            probe_plan(c, world)
        elif role == 4:
            elevation(c, world)
        else:
            guide(c, world)
        if dressed:
            c.box(
                "Storage tray set outside the inspection bay",
                (3.87, -2.8),
                (0.83, 0.60, 0.17),
                0.21,
                TIMBER,
            )
            c.disc("Loose workshop collar", (-3.97, 2.52), 0.19, 0.17, 0.23, STEEL)
            c.rod("Hung inactive wrench", (1.5, 2.95), (2.68, 3.27), 0.11, 0.19, IRON)
        return c

    return chart_session(layout, request, preset, make)

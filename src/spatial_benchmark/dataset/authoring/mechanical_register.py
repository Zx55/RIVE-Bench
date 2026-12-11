"""Orthographic mechanical observations with fitted parts and calibrated datums."""

from collections.abc import Callable
from dataclasses import dataclass, replace
from math import cos, pi, sin
from typing import TYPE_CHECKING, Literal

from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    CaseDefinition,
    Record,
    RenderRequest,
)
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    CREAM,
    INK,
    ORIGIN,
    UNIT,
    Color,
    Plate,
    Point2,
)
from spatial_benchmark.dataset.authoring.workshop_fixture.marking import arrow
from spatial_benchmark.dataset.case import RenderPreset

if TYPE_CHECKING:
    from bpy.types import Object, Scene

METAL: Color = (97, 120, 126)
BRONZE: Color = (133, 109, 83)
WOOD: Color = (139, 107, 80)
DARK: Color = (51, 69, 72)
STUD: Color = (240, 213, 154)
FLOORS: tuple[Color, ...] = ((172, 167, 144), (161, 155, 142), (163, 161, 148))
ROLE_DEFAULT = "rail"
KEY_SHAPES = ("square", "circle", "slot", "fork", "diamond", "triple")
Role = Literal["rail", "gear", "stop", "wall", "sled", "jaw", "collar"]
Illustration = Callable[[Plate, dict[str, int], Point2], None]


@dataclass(frozen=True)
class RegisterReading:
    key: str
    caption: str
    role: Role = ROLE_DEFAULT


def gear_face(plate: Plate, center: Point2, radius: float, teeth: int) -> None:
    """Cut discrete teeth and use a square mounting key on the active face."""
    cx, cy = center
    plate.disk(center, radius * 0.83, METAL, z=0.59)
    for i in range(teeth):
        theta = i * 2 * pi / teeth
        p = cx + radius * 0.87 * cos(theta), cy + radius * 0.87 * sin(theta)
        plate.disk(p, 0.13 * radius, METAL, z=0.63)
    plate.rect(center, (radius * 0.45, radius * 0.45), DARK, depth=0.1, z=0.68)


def key(plate: Plate, center: Point2, shape: str, scale: float = 1) -> None:
    """Draw an identifying fitting with no option-dependent color."""
    x, y = center
    if shape == "circle":
        plate.disk(center, 0.30 * scale, METAL, z=0.67)
        plate.disk(center, 0.13 * scale, DARK, z=0.71)
    elif shape == "diamond":
        plate.strip(
            (x - 0.34 * scale, y), (x, y + 0.34 * scale), METAL, width=0.18, z=0.68
        )
        plate.strip(
            (x, y + 0.34 * scale), (x + 0.34 * scale, y), METAL, width=0.18, z=0.68
        )
        plate.strip(
            (x + 0.34 * scale, y), (x, y - 0.34 * scale), METAL, width=0.18, z=0.68
        )
        plate.strip(
            (x, y - 0.34 * scale), (x - 0.34 * scale, y), METAL, width=0.18, z=0.68
        )
    elif shape == "slot":
        plate.rect(center, (0.73 * scale, 0.38 * scale), METAL, depth=0.12, z=0.61)
        plate.rect(center, (0.53 * scale, 0.14 * scale), DARK, depth=0.11, z=0.69)
    elif shape == "fork":
        plate.rect(
            (x, y - 0.14 * scale),
            (0.67 * scale, 0.19 * scale),
            METAL,
            depth=0.12,
            z=0.61,
        )
        for dx in (-0.25, 0.25):
            plate.rect(
                (x + dx * scale, y + 0.06 * scale),
                (0.18 * scale, 0.57 * scale),
                METAL,
                depth=0.12,
                z=0.64,
            )
    elif shape == "triple":
        for dx in (-0.24, 0, 0.24):
            plate.disk((x + dx * scale, y), 0.08 * scale, DARK, z=0.68)
    else:
        plate.rect(center, (0.56 * scale, 0.56 * scale), METAL, depth=0.11, z=0.61)
        plate.rect(center, (0.27 * scale, 0.27 * scale), DARK, depth=0.10, z=0.68)


def slider(plate: Plate, center: Point2, role: str, scale: float) -> None:
    x, y = center
    if role == "gear":
        gear_face(plate, center, 0.23 * scale, 8)
    elif role == "wall":
        plate.rect(center, (0.29 * scale, 0.66 * scale), METAL, depth=0.32, z=0.42)
    elif role == "collar":
        plate.disk(center, 0.19 * scale, METAL, z=0.60)
        plate.disk(center, 0.08 * scale, DARK, z=0.63)
    elif role == "jaw":
        plate.rect(
            (x, y - 0.03 * scale),
            (0.22 * scale, 0.46 * scale),
            BRONZE,
            depth=0.31,
            z=0.48,
        )
    else:
        width = 0.40 if role == "sled" else 0.21
        plate.rect(center, (width * scale, 0.38 * scale), METAL, depth=0.21, z=0.44)


def row(
    plate: Plate,
    item: RegisterReading,
    value: int,
    origin: Point2,
    width: float,
    low: int,
    high: int,
    scale: float,
) -> None:
    x, y = origin

    def point(tick: int) -> Point2:
        return x + width * (tick - low) / (high - low), y

    plate.rect(
        (x + width / 2, y), (width + 0.45, 0.38 * scale), METAL, depth=0.10, z=0.33
    )
    plate.rect(
        (x + width / 2, y), (width + 0.22, 0.13 * scale), DARK, depth=0.10, z=0.39
    )
    for i in range(low, high + 1):
        xx, yy = point(i)
        plate.rect(
            (xx, yy - 0.23 * scale),
            (0.022, 0.19 * scale if i % 5 == 0 else 0.11 * scale),
            CREAM,
            depth=0.035,
            z=0.42,
        )
        plate.shapes[-1]["batched_tick"] = True
    left, right = item.key + "_a", item.key + "_b"
    plate.stud(left, point(low), ORIGIN, radius=0.083, z=0.76)
    plate.stud(right, point(high), UNIT, radius=0.083, z=0.76)
    slider(plate, point(value), item.role, scale)
    plate.stud(item.key, point(value), STUD, radius=0.084, z=0.91)
    plate.measuring(
        item.key, item.key, left, right, axis="x", units=high - low, value=value - low
    )
    plate.measurements[item.key]["start"] = low
    plate.label((x, y - 0.37 * scale), f"{low}", size=0.21 * scale)
    plate.label((x + width, y - 0.37 * scale), f"{high}", size=0.21 * scale)
    plate.label((x + width / 2, y + 0.43 * scale), item.caption, size=0.255 * scale)


def register(
    title: str,
    readings: tuple[RegisterReading, ...],
    state: dict[str, int],
    limits: dict[str, tuple[int, int]],
    *,
    note: str = "",
    theme: int = 0,
    fitting: str = "square",
    illustration: Illustration | None = None,
) -> Plate:
    """Build a photographed mechanical exposure and its readout frame."""
    cols = 2 if len(readings) > 8 else 1
    n_rows = (len(readings) + cols - 1) // cols
    scale = 0.89 if n_rows > 6 else 1.0
    inset = 3.2 if illustration else 0.0
    width = 22 if cols == 2 else 17
    height = max(8, 3.1 + inset + 1.30 * scale * n_rows)
    plate = Plate(title, width, height)
    plate.rect(
        (0, 0),
        (width - 0.3, height - 0.32),
        FLOORS[theme % len(FLOORS)],
        depth=0.18,
        z=0.16,
    )
    y_header = height / 2 - 0.72
    plate.label((0.4, y_header), title.upper(), size=0.49)
    key(plate, (-width / 2 + 0.84, y_header), fitting)
    if illustration:
        illustration(plate, state, (0.0, y_header - 1.83))
    block = (width - 1.8) / cols
    low = min(limits[reading.key][0] for reading in readings)
    high = max(limits[reading.key][1] for reading in readings)
    for i, reading in enumerate(readings):
        col, dy = divmod(i, n_rows)
        x = -width / 2 + 1.38 + col * block
        y = height / 2 - 1.77 - inset - dy * 1.30 * scale
        row(plate, reading, state[reading.key], (x, y), block - 1.18, low, high, scale)
    if note:
        plate.label((0.0, -height / 2 + 0.48), note, size=0.28)
    for i, x in enumerate((-width / 2 + 0.36, width / 2 - 0.36)):
        y = -height / 2 + 0.72 + i * 0.27
        plate.rect((x, y), (0.33, 0.87), WOOD, depth=0.34, z=0.39)
        plate.disk((x, y + 0.23), 0.082, BRONZE, z=0.61)
    return plate


def foil(
    title: str,
    *,
    identity: str,
    shape: str,
    span: float,
    offsets: tuple[float, ...],
    theme: int = 0,
) -> Plate:
    """Photograph a disconnected, incompatible near-neighbor fixture."""
    plate = Plate(title, 15, 9)
    plate.rect((0, 0), (14.5, 8.6), FLOORS[theme % len(FLOORS)], depth=0.18, z=0.16)
    plate.label((0, 3.58), title.upper(), size=0.50)
    center = -0.62, 0.8
    plate.rect(center, (span, 1.42), METAL, depth=0.53, z=0.56)
    key(plate, (center[0] - span / 2 + 0.45, center[1]), shape, scale=0.89)
    for j, delta in enumerate(offsets):
        size = 0.23 + 0.04 * j
        plate.rect(
            (center[0] + delta, center[1] + 0.78),
            (size, 1.16),
            BRONZE,
            depth=0.43,
            z=0.70,
        )
        plate.disk((center[0] + delta, center[1] + 1.09), 0.12, DARK, z=0.93)
    plate.label((0.38, -0.60), identity, size=0.32)
    plate.strip((-4.12, -2.11), (3.65, -2.11), DARK, width=0.067, z=0.37)
    for j in range(11):
        x = -4.12 + 0.75 * j
        plate.rect((x, -2.11), (0.028, 0.22), CREAM, depth=0.036, z=0.41)
    plate.rect((4.75, -2.67), (1.56, 0.76), WOOD, depth=0.47, z=0.44)
    for x in (4.25, 4.62, 4.96):
        plate.disk((x, -2.67), 0.12, BRONZE, z=0.72)
    return plate


def direction(plate: Plate, start: Point2, end: Point2) -> None:
    arrow(plate, start, end, INK, width=0.062, z=0.68)


def drive_sample(
    plate: Plate,
    state: dict[str, int],
    anchor: Point2,
    readings: tuple[tuple[str, str], ...],
    *,
    teeth: int = 12,
    reverse: tuple[str, ...] = (),
) -> None:
    """Show the loaded gears and sample direction in a shared index datum."""
    x, y = anchor
    for j, (name, caption) in enumerate(readings):
        offset = (j - (len(readings) - 1) / 2) * 5.6
        center = x + offset - 1.35, y
        gear_face(plate, center, 0.67, teeth)
        plate.label((x + offset + 0.53, y + 0.55), caption, size=0.23)
        slot = state[name]
        steps = max(4, slot + 1)
        rail = min(0.44, 3 / steps)
        left = x + offset - 0.40
        plate.rect(
            (left + rail * steps / 2, y - 0.25),
            (rail * steps + 0.1, 0.28),
            METAL,
            depth=0.15,
            z=0.40,
        )
        for tick in range(steps + 1):
            u = left + rail * tick
            plate.rect((u, y - 0.20), (0.028, 0.22), CREAM, depth=0.035, z=0.53)
        plate.disk((left, y - 0.25), 0.095, DARK, z=0.59)
        plate.disk((left + rail * slot, y - 0.25), 0.11, STUD, z=0.65)
        before, after = (left, y + 0.40), (left + rail * slot, y + 0.40)
        if name in reverse:
            before, after = after, before
        direction(plate, before, after)


def track_section(
    plate: Plate,
    anchor: Point2,
    points: tuple[Point2, ...],
    *,
    label: str,
) -> None:
    """Show the observed piecewise straight track itself above a fixed baseline."""
    x, y = anchor
    x_max = max(p[0] for p in points)
    z_max = max(p[1] for p in points)

    def xy(p: Point2) -> Point2:
        return x - 3.8 + p[0] * 7.6 / x_max, y - 0.85 + p[1] * 1.50 / z_max

    plate.rect((x, y - 0.91), (8.2, 0.15), DARK, depth=0.19, z=0.41)
    for a, b in zip(points[:-1], points[1:], strict=True):
        pa, pb = xy(a), xy(b)
        plate.strip(pa, pb, METAL, width=0.16, z=0.51)
        plate.disk(pa, 0.10, STUD, z=0.62)
    plate.disk(xy(points[-1]), 0.10, STUD, z=0.62)
    plate.label((x, y + 0.99), label, size=0.25)


def bay_pair(
    plate: Plate,
    anchor: Point2,
    coordinates: tuple[int, int],
    *,
    label: str,
    direction_label: str,
    window: bool,
) -> None:
    """Show two marks on the same measurable mechanical rail."""
    x, y = anchor
    a, b = coordinates
    span = max(a, b) + 3

    def point(tick: int) -> Point2:
        return x - 4.05 + tick * 8.10 / span, y

    plate.rect((x, y), (8.45, 0.49), DARK, depth=0.14, z=0.43)
    for tick in range(span + 1):
        xx, yy = point(tick)
        plate.rect(
            (xx, yy - 0.36),
            (0.025, 0.095 if tick % 5 else 0.19),
            CREAM,
            depth=0.035,
            z=0.49,
        )
    for part in (a, b):
        px, py = point(part)
        plate.rect(
            (px, py), (0.35, 0.63), BRONZE if window else METAL, depth=0.20, z=0.55
        )
        plate.disk((px, py), 0.071, STUD, z=0.70)
    if not window:
        if a < b:
            xa, _ = point(a)
            xb, _ = point(b)
            direction(plate, (xa, y + 0.44), (xa + min(0.64, (xb - xa) / 3), y + 0.44))
            direction(plate, (xb, y + 0.44), (xb - min(0.64, (xb - xa) / 3), y + 0.44))
    plate.label((x, y + 0.94), label, size=0.27)
    plate.label((x, y - 0.73), direction_label, size=0.24)


def add_calibration_mesh(ticks: list[Record]) -> None:
    """Lay out all rectangular tick inlays with one mesh per material."""
    import bpy

    from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit_render import (
        appearance,
    )

    groups: dict[Color, list[Record]] = {}
    for shape in ticks:
        groups.setdefault(tuple(shape["color"]), []).append(shape)
    materials = {}
    corners = (
        (-1, -1, -1),
        (1, -1, -1),
        (1, 1, -1),
        (-1, 1, -1),
        (-1, -1, 1),
        (1, -1, 1),
        (1, 1, 1),
        (-1, 1, 1),
    )
    faces = (
        (0, 3, 2, 1),
        (4, 5, 6, 7),
        (0, 1, 5, 4),
        (1, 2, 6, 5),
        (2, 3, 7, 6),
        (3, 0, 4, 7),
    )
    for color, group in groups.items():
        vertices = []
        surfaces = []
        for i, tick in enumerate(group):
            x, y = tick["xy"]
            w, h = tick["size"]
            z, depth = tick["z"], tick["depth"]
            vertices.extend(
                (24 + x + w * dx / 2, y + h * dy / 2, z + depth * dz / 2)
                for dx, dy, dz in corners
            )
            surfaces.extend(tuple(i * 8 + k for k in side) for side in faces)
        data = bpy.data.meshes.new("Calibration inlays")
        data.from_pydata(vertices, [], surfaces)
        data.update()
        marks = bpy.data.objects.new("Mechanical register tick inlays", data)
        marks.data.materials.append(appearance(materials, color))
        bpy.context.collection.objects.link(marks)


def isolated_session(
    config: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from spatial_benchmark.dataset.authoring.survey_exhibit import exhibit_render

    full = exhibit_render.session(config, request, preset)

    def selected(capture: Capture) -> tuple[CaptureSession, Capture, list[Record]]:
        world = config["worlds"][capture.variant]
        plate = world["plates"][capture.view.id - 1]
        ticks = [part for part in plate["shapes"] if part.get("batched_tick", False)]
        scene_plate = plate | {
            "shapes": [
                part for part in plate["shapes"] if not part.get("batched_tick", False)
            ]
        }
        scope = {"worlds": {capture.variant: {"plates": [scene_plate]}}}
        shot = replace(capture, view=replace(capture.view, id=1))
        return exhibit_render.session(scope, request, preset), shot, ticks

    def prepare(capture: Capture) -> "Scene":
        local, shot, ticks = selected(capture)
        scene = local.prepare_capture(shot)
        scene.objects["Survey plate 1"].name = capture.view.name
        add_calibration_mesh(ticks)
        return scene

    def inspect(scene: "Scene", camera: "Object", capture: Capture) -> Record:
        local, shot, _ = selected(capture)
        assert local.inspect_capture is not None
        return local.inspect_capture(scene, camera, shot)

    return CaptureSession(prepare, inspect, finish_pool=full.finish_pool)


def register_renderer(case: CaseDefinition) -> CaseDefinition:
    """Isolate the working observation and consolidate identical ruler inlays."""
    return replace(case, hooks=replace(case.hooks, build_scene=isolated_session))

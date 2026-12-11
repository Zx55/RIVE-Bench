"""Developed lift and collar guides around a common indexed spindle."""

from fractions import Fraction
from math import asin, atan2, cos, hypot, sin, tau

from spatial_benchmark.dataset.authoring.mechanical_register import key
from spatial_benchmark.dataset.authoring.room_survey import (
    BRASS,
    IVORY,
    RUST,
    STEEL,
    TEAL,
)
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    Plate,
    Point2,
    RADIUS_PX,
    layout,
)
from spatial_benchmark.dataset.authoring.workshop_fixture.marking import (
    BLACK,
    arrow,
    grid,
    mark,
    offcut,
)

CASE_ID = "keyed_lift_collars"
TITLE = "Indexed lift through four split collars"
QUESTION = (
    "In which mounts does the key pass through the collar as the shaft rises "
    "without touching either edge? Test each mount separately. Select all that apply."
)
OPTIONS = {c: f"Mount {c}" for c in "ABCD"}
QUERY = "indexed_lift_collar_clearance"
TRACKS = ("round", "fork")
NAMES = (
    "active",
    "key_low",
    "key_high",
    *(f"{track}_{i}_{axis}" for track in TRACKS for i in range(5) for axis in "xy"),
    *(f"{c}_{f}" for c in "ABCD" for f in ("enter", "exit", "left", "right")),
)
BASE = dict(
    zip(
        NAMES,
        (
            0,
            -1,
            1,
            0,
            0,
            -4,
            2,
            -9,
            4,
            -4,
            6,
            0,
            8,
            4,
            0,
            7,
            2,
            0,
            4,
            0,
            6,
            4,
            8,
            2,
            6,
            1,
            12,
            2,
            6,
            -6,
            7,
            1,
            2,
            -1,
            8,
            4,
            8,
            3,
            12,
        ),
        strict=True,
    )
)
TWIN = BASE | {"active": 4}
CONTROLS = {
    "omit_dual_groove_survey": (BASE | {"round_2_x": -5}, "ABC"),
    "omit_whole_key": (BASE | {"key_high": 4}, ""),
    "omit_mounts_ab": (BASE | {"B_right": 12}, "ABC"),
    "omit_mounts_cd": (BASE | {"C_left": 2}, "A"),
    "omit_fitted_follower": (TWIN, "B"),
}
PITCH = tau / 16
ERROR = 2 * (2**0.5) * RADIUS_PX


def groove_points(state: dict[str, int], track: str) -> list[tuple[int, int]]:
    return [(state[f"{track}_{i}_x"], state[f"{track}_{i}_y"]) for i in range(5)]


def selected_groove(state: dict[str, int]) -> list[tuple[int, int]]:
    return groove_points(state, "round" if state["active"] == 0 else "fork")


def blocks(state: dict[str, int], letter: str) -> tuple[int, int, int, int]:
    enter, exit, low, high = (
        state[f"{letter}_{k}"] for k in ("enter", "exit", "left", "right")
    )
    return enter, exit, low, high


def at_height(x0: int, h0: int, x1: int, h1: int, height: int, pin: int) -> Fraction:
    fraction = Fraction(height - h0, h1 - h0)
    return pin - x0 - fraction * (x1 - x0)


def answer(state: dict[str, int]) -> str:
    knots = selected_groove(state)
    result = ""
    for c in "ABCD":
        entry, exit, left, right = blocks(state, c)
        clear = knots[0][1] <= entry < exit <= knots[-1][1]
        for (x0, h0), (x1, h1) in zip(knots[:-1], knots[1:], strict=True):
            a, b = max(entry, h0), min(exit, h1)
            if a <= b:
                for z in (a, b):
                    angle = at_height(x0, h0, x1, h1, z, state["active"])
                    clear &= (
                        left < angle + state["key_low"]
                        and angle + state["key_high"] < right
                    )
        if clear:
            result += c
    return result


def guide(state: dict[str, int]) -> Plate:
    plate = Plate("Two spindle grooves on the same signed developed scale", 21, 12)
    ox, oy, pitch = -8.93, -3.78, 0.70
    axes = grid(plate, "guide", (ox, oy), 18, 8, pitch, back=(151, 160, 156))

    def world(x: int, y: int) -> Point2:
        return ox + (x + 10) * pitch, oy + y * pitch

    for track, paint, fitting in (("round", BRASS, "circle"), ("fork", STEEL, "fork")):
        points = groove_points(state, track)
        for (x0, y0), (x1, y1) in zip(points[:-1], points[1:], strict=True):
            a, b = world(x0, y0), world(x1, y1)
            plate.strip(a, b, BLACK, width=0.27, z=0.35)
            plate.strip(a, b, paint, width=0.082, z=0.373)
        for j, (x, y) in enumerate(points):
            stem = f"{track}_{j}"
            mark(
                plate,
                stem,
                axes,
                (x + 10, y),
                TEAL,
                keys=(stem + "_x", stem + "_y"),
                radius=0.117,
            )
            plate.measurements[stem + "_x"]["start"] = -10
        init_x = points[0][0]
        key(plate, (world(init_x, 0)[0], oy - 1.30), fitting, scale=0.9)
    plate.strip(world(0, 0), world(0, 8), IVORY, width=0.035, z=0.351)
    for x in range(-10, 9, 2):
        plate.label((world(x, 0)[0], oy - 0.80), str(x), size=0.25)
    plate.label((-2.98, 4.54), "BOTH SPINDLE GROOVES / SAME SHAFT", size=0.48)
    plate.label((-2.98, -5.40), "CLOCKWISE INDEX ON SHAFT / HEIGHT UP", size=0.30)
    plate.label((7.23, 2.48), "ROUND TRACK", size=0.36)
    key(plate, (5.38, 2.48), "circle")
    plate.label((7.23, 0.98), "FORK TRACK", size=0.36)
    key(plate, (5.38, 0.98), "fork")
    plate.label((6.80, -0.95), "SAME BRASS ZERO", size=0.27)
    plate.label((6.80, -1.48), "MATCH FITTED FOLLOWER", size=0.25)
    return plate


def point(center: Point2, index: float, r: float) -> Point2:
    # Clockwise as seen from the marked upper end of the installed shaft.
    return center[0] + r * cos(index * PITCH), center[1] - r * sin(index * PITCH)


def key_section(state: dict[str, int]) -> Plate:
    plate = Plate("Mounted key and common brass zero from the upper end", 16, 10)
    center = (-2.32, 0.04)
    plate.disk(center, 3.68, (74, 101, 110), z=0.236)
    plate.disk(center, 1.56, (167, 172, 169), z=0.312)
    plate.stud("center", center, BLACK, radius=0.117, z=0.435)
    for i in range(16):
        plate.strip(
            point(center, i, 3.23), point(center, i, 3.43), IVORY, width=0.056, z=0.304
        )
        if i in (0, 4, 8, 12):
            plate.label(point(center, i, 3.59), str(i), size=0.28, color=IVORY, z=0.389)
    plate.stud("zero", point(center, 0, 3.17), BRASS, radius=0.10, z=0.41)
    low, high = state["key_low"], state["key_high"]
    for tick in range(low * 16, high * 16 + 1):
        a = tick / 16
        plate.strip(
            point(center, a, 1.4),
            point(center, a, 2.74),
            TEAL,
            width=0.12,
            z=0.388 + 0.001 * (tick - low * 16),
        )
    for name, index in (("key_low", low), ("key_high", high)):
        plate.stud(name, point(center, index, 2.66), IVORY, radius=0.112, z=0.458)
    arrow(plate, point(center, 0.5, 3.07), point(center, 1.8, 3.07), BRASS, z=0.427)
    plate.label((4.54, 2.68), "KEY TAB / VIEW FROM UPPER END", size=0.29)
    plate.label((4.54, 1.81), "SAME BRASS ZERO", size=0.29)
    plate.label((4.49, 0.94), "CLOCKWISE POSITIVE", size=0.28)
    plate.rect((4.57, -1.08), (3.49, 1.32), (152, 154, 130), depth=0.19, z=0.23)
    plate.rect((4.42, -1.08), (1.65, 0.075), TEAL, depth=0.16, z=0.42)
    plate.strip((5.69, -1.32), (5.69, -0.84), BLACK, width=0.034, z=0.45)
    for y in (-1.32, -0.84):
        plate.strip((5.58, y), (5.80, y), BLACK, width=0.034, z=0.45)
    plate.label((6.03, -1.08), "1", size=0.22, z=0.46)
    plate.label((4.57, -2.14), "KEY AXIAL EDGE / HEIGHT SCALE", size=0.22)
    return plate


def collars(state: dict[str, int], letters: str) -> Plate:
    plate = Plate(f"Installed collar opening and axial band for {letters}", 20, 8.5)
    pitch = 0.39
    for i, c in enumerate(letters):
        ox, oy = -9.39 + i * 9.96, -1.94
        axes = grid(plate, c, (ox, oy), 21, 8, pitch, back=(154, 151, 137))
        entry, exit, lo, hi = blocks(state, c)
        x0, x1 = ox + (lo + 8) * pitch, ox + (hi + 8) * pitch
        y0, y1 = oy + entry * pitch, oy + exit * pitch
        for a, b in ((ox, x0), (x1, ox + 21 * pitch)):
            plate.rect(
                ((a + b) / 2, (y0 + y1) / 2),
                (b - a, y1 - y0),
                STEEL,
                depth=0.23,
                z=0.39,
            )
        for name, (x, y), color in zip(
            ("left", "right"), ((lo, entry), (hi, exit)), (TEAL, TEAL), strict=True
        ):
            marker = f"{c}_{name}_edge"
            h = "enter" if name == "left" else "exit"
            mark(
                plate, marker, axes, (x + 8, y), color, keys=(f"{c}_{name}", f"{c}_{h}")
            )
            plate.measurements[f"{c}_{name}"]["start"] = -8
        plate.strip(
            (ox + 8 * pitch, y0), (ox + 8 * pitch, y1), BRASS, width=0.039, z=0.553
        )
        plate.label((ox + 3.5, 2.43), f"MOUNT {c} / DEVELOPED COLLAR", size=0.34)
        plate.label(
            (ox + 3.5, 1.95), "OPEN BAND BETWEEN THE TWO TEAL EDGE MARKS", size=0.22
        )
        for tick in (-8, -4, 0, 4, 8, 12):
            plate.label((ox + (tick + 8) * pitch, oy - 0.84), str(tick), size=0.23)
        plate.label((ox + 3.5, -3.37), "UPPER-END ANGLE, CLOCKWISE POSITIVE", size=0.24)
        plate.label((ox - 0.24, oy + 8 * pitch + 0.13), "8", size=0.22)
        plate.label((ox - 0.25, oy + 0.10), "0", size=0.22)
    return plate


def follower(state: dict[str, int]) -> Plate:
    """Show the single engaged pin in the stationary collar's two shaped seats."""
    plate = Plate("Stationary bracket with one fitted follower pin", 17, 10)
    center = (-2.15, 0.05)
    plate.disk(center, 3.43, (77, 110, 116), z=0.24)
    plate.disk(center, 2.66, (162, 173, 168), z=0.33)
    plate.disk(center, 1.30, (52, 70, 72), z=0.38)
    plate.stud("center", center, BLACK, radius=0.15, z=0.48)
    plate.stud("zero", point(center, 0, 3.12), BRASS, radius=0.13, z=0.45)
    for i in range(16):
        plate.strip(
            point(center, i, 2.89), point(center, i, 3.06), IVORY, width=0.048, z=0.39
        )
    for index, shape in ((0, "circle"), (4, "fork")):
        at = point(center, index, 2.27)
        key(plate, at, shape, scale=1.3)
        plate.label(point(center, index, 3.68), str(index), size=0.30)
        if index == state["active"]:
            plate.strip(
                point(center, index, 1.18),
                point(center, index, 2.27),
                TEAL,
                width=0.38,
                z=0.74,
            )
            plate.stud("active", at, IVORY, radius=0.122, z=0.83)
    plate.label((4.35, 2.70), "FIXED FOLLOWER BRACKET", size=0.41)
    plate.label((4.35, 1.72), "ONE PIN FITTED", size=0.34)
    plate.label((4.35, 0.60), "PIN CARRIES THE SHAFT GROOVE", size=0.24)
    plate.label((4.35, 0.07), "ON THE ENTRY SEAT'S TRACK", size=0.25)
    plate.label((4.35, -1.40), "BRASS ZERO / VIEW FROM TOP", size=0.26)
    return plate


def read_angles(shots: Record, names: tuple[str, ...]) -> dict[str, int]:
    marks = shots["markers"]
    xc, yc = marks["center"][0]
    zx, zy = marks["zero"][0]
    seen = {}
    for name in names:
        px, py = marks[name][0]
        angle = atan2(py - yc, px - xc) - atan2(zy - yc, zx - xc)
        index = round(angle / PITCH)
        allowance = asin(ERROR / hypot(px - xc, py - yc)) + asin(
            ERROR / hypot(zx - xc, zy - yc)
        )
        if abs(angle - index * PITCH) + allowance >= PITCH / 2:
            raise ValueError(f"Index {name} overlaps adjacent angle bins.")
        seen[name] = index
    return seen


def read_key(_plates: list[Record], shots: Record) -> dict[str, int]:
    return read_angles(shots["2"], ("key_low", "key_high")) | read_angles(
        shots["5"], ("active",)
    )


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(
        NAMES,
        worlds,
        lambda v: [
            guide(worlds[v]),
            key_section(worlds[v]),
            collars(worlds[v], "AB"),
            collars(worlds[v], "CD"),
            follower(worlds[v]),
            offcut("Spare straight-rise drive spline", "rack", color=RUST),
        ],
        answer,
    )

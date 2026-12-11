"""Spring reed cassettes and continuously swept peg geometry."""

from math import asin, atan2, cos, hypot, sin, tau

from spatial_benchmark.dataset.authoring.room_survey import (
    BRASS,
    IVORY,
    RUST,
    STEEL,
    TEAL,
    WOOD,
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
    offcut,
)

CASE_ID = "reed_swing_order"
TITLE = "Contact order of a swing-arm striker"
QUESTION = (
    "Swing the arm to its stop in the direction shown. In which fixtures does "
    "the brass peg first touch a red reed before it first touches a blue reed, "
    "with both contacts before the stop? The reeds flex without stopping the arm. "
    "Choose all that apply."
)
OPTIONS = {c: f"Fixture {c}" for c in "ABCD"}
QUERY = "swing_reed_contact_order"
REEDS = ("red1", "red2", "blue")
NAMES = (
    "start",
    "stop",
    "direction",
    "radius",
    *(f"{c}_{r}_{f}" for c in "ABCD" for r in REEDS for f in ("angle", "near", "far")),
)
BASE = dict(
    zip(
        NAMES,
        (
            10,
            6,
            1,
            5,
            11,
            4,
            6,
            4,
            1,
            6,
            2,
            1,
            6,
            11,
            1,
            3,
            4,
            1,
            6,
            2,
            1,
            6,
            1,
            1,
            6,
            7,
            1,
            6,
            3,
            1,
            6,
            2,
            1,
            6,
            0,
            1,
            3,
            5,
            1,
            6,
        ),
        strict=True,
    )
)
TWIN = BASE | {"radius": 2}
CONTROLS = {
    "shorter_peg_mount": (TWIN, "BCD"),
    "shorter_swing": (BASE | {"stop": 5}, "AC"),
    "B_long_red_reed": (BASE | {"B_red1_far": 6}, "ABCD"),
}
STEP = tau / 12
POINT_ERROR = 2 * (2**0.5) * RADIUS_PX


def answer(state: dict[str, int]) -> str:
    start, stop, direction, radius = (
        state[k] for k in ("start", "stop", "direction", "radius")
    )

    def advance(angle: int) -> int:
        return (direction * (angle - start)) % 12

    def touch(stem: str) -> int:
        if state[stem + "near"] < radius < state[stem + "far"]:
            return advance(state[stem + "angle"])
        return 12

    result = ""
    for c in "ABCD":
        red = min(touch(f"{c}_red1_"), touch(f"{c}_red2_"))
        blue = touch(f"{c}_blue_")
        if 0 < red < blue < advance(stop):
            result += c
    return result


def radial(center: Point2, pitch: float, sector: float, r: float) -> Point2:
    return (
        center[0] + pitch * r * cos(sector * STEP),
        center[1] + pitch * r * sin(sector * STEP),
    )


def dial(plate: Plate, stem: str, center: Point2, pitch: float) -> None:
    plate.disk(center, 7.2 * pitch, (125, 144, 148), z=0.217)
    for pos in range(12):
        p = radial(center, pitch, pos, 6.48)
        q = radial(center, pitch, pos, 6.78)
        plate.strip(p, q, IVORY, width=0.038, z=0.297)
        if pos in (0, 3, 6, 9):
            plate.label(radial(center, pitch, pos, 7.04), str(pos), size=0.24, z=0.327)
        for radius in range(1, 7):
            plate.disk(radial(center, pitch, pos, radius), 0.028, BLACK, z=0.265)
    plate.stud(stem + "_pivot", center, BLACK, radius=0.12, z=0.428)
    datum = radial(center, pitch, 0, 6)
    plate.stud(stem + "_zero6", datum, (57, 194, 163), radius=0.105, z=0.434)
    plate.label(radial(center, pitch, -0.33, 5.9), "6", size=0.24, z=0.48)


def swing(state: dict[str, int]) -> Plate:
    plate = Plate("Installed striker, starting mark and physical hard stop", 16, 11)
    center, pitch = (-2.4, 0.10), 0.65
    dial(plate, "drive", center, pitch)
    start, stop, direction = (state[k] for k in ("start", "stop", "direction"))
    peg = radial(center, pitch, start, state["radius"])
    plate.strip(center, radial(center, pitch, start, 6.3), WOOD, width=0.30, z=0.342)
    plate.disk(peg, 0.235, BRASS, z=0.423)
    plate.stud("peg", peg, BRASS, radius=0.115, z=0.490)
    plate.stud("start", radial(center, pitch, start, 6.72), STEEL, radius=0.13, z=0.468)
    at_stop = radial(center, pitch, stop, 6.60)
    plate.rect(at_stop, (0.38, 0.34), RUST, depth=0.25, z=0.374)
    plate.stud("stop", at_stop, RUST, radius=0.13, z=0.526)
    next_mark = radial(center, pitch, start + direction, 5.55)
    plate.stud("sense", next_mark, IVORY, radius=0.105, z=0.438)
    arrow(
        plate,
        radial(center, pitch, start + direction * 0.4, 5.55),
        next_mark,
        IVORY,
        z=0.429,
    )
    plate.label((4.8, 3.6), "INSTALLED STRIKER", size=0.39)
    plate.label((4.55, 2.47), "BRASS PEG / BLUE START / RED STOP", size=0.22)
    plate.label((4.57, 1.73), "WHITE ARROW MARKS SWING SENSE", size=0.22)
    plate.rect((4.4, -0.65), (5.38, 1.53), STEEL, depth=0.23, z=0.260)
    plate.strip((2.42, -0.64), (6.32, -0.64), IVORY, width=0.065, z=0.431)
    for x, color in ((2.94, BRASS), (4.42, RUST), (5.89, STEEL)):
        plate.rect((x, -0.89), (0.55, 0.48), color, depth=0.18, z=0.445)
        plate.disk((x, -0.64), 0.12, color, z=0.582)
    plate.label((4.44, -1.81), "REED TIPS AND PEG SHARE THE CONTACT PLANE", size=0.22)
    return plate


def trigger_bank(state: dict[str, int], letters: str) -> Plate:
    plate = Plate(f"Mounted spring reed cassettes {letters}", 19, 10)
    for c, center in zip(letters, ((-4.72, 0.28), (4.72, 0.28)), strict=True):
        pitch = 0.58
        dial(plate, c, center, pitch)
        for name, color in zip(REEDS, (RUST, RUST, STEEL), strict=True):
            stem = f"{c}_{name}_"
            heading, inner, outer = (state[stem + f] for f in ("angle", "near", "far"))
            low = radial(center, pitch, heading, inner)
            high = radial(center, pitch, heading, outer)
            plate.strip(low, high, color, width=0.181, z=0.348)
            for label, xy in (("near", low), ("far", high)):
                plate.stud(stem + label, xy, color, radius=0.116, z=0.485)
        plate.label((center[0], -4.56), f"FIXTURE {c}", size=0.40)
    return plate


def offset(shot: Record, stem: str, key: str) -> tuple[Point2, Point2]:
    marks = shot["markers"]
    x, yp = marks[stem + "_pivot"][0]
    zx, zy = marks[stem + "_zero6"][0]
    px, py = marks[key][0]
    return (px - x, yp - py), (zx - x, yp - zy)


def distance_bounds(vector: Point2) -> tuple[float, float]:
    dx, dy = map(abs, vector)
    component_error = 2 * RADIUS_PX
    return (
        hypot(max(0, dx - component_error), max(0, dy - component_error)),
        hypot(dx + component_error, dy + component_error),
    )


def indexed(shot: Record, stem: str, key: str, *, read_angle: bool) -> int:
    ray, zero = offset(shot, stem, key)
    if read_angle:
        angle = atan2(ray[1], ray[0]) - atan2(zero[1], zero[0])
        index = round(angle / STEP)
        margin = asin(POINT_ERROR / hypot(*ray)) + asin(POINT_ERROR / hypot(*zero))
        if abs(angle - index * STEP) + margin >= STEP / 2:
            raise ValueError(f"Ambiguous angular reed index for {key}.")
        return index % 12

    a, b = distance_bounds(ray)
    lo, hi = distance_bounds(zero)
    near, far = 6 * a / hi, 6 * b / lo
    index = round((near + far) / 2)
    if not index - 0.5 < near <= far < index + 0.5:
        raise ValueError(f"Ambiguous radial reed mark for {key}: {(near, far)}.")
    return index


def read_indices(_plates: list[Record], shots: Record) -> dict[str, int]:
    drive = shots["1"]
    start = indexed(drive, "drive", "start", read_angle=True)
    sense = (indexed(drive, "drive", "sense", read_angle=True) - start) % 12
    if sense not in (1, 11):
        raise ValueError("The direction mark must be one spoke from the start.")
    reads = {
        "start": start,
        "stop": indexed(drive, "drive", "stop", read_angle=True),
        "direction": 1 if sense == 1 else -1,
        "radius": indexed(drive, "drive", "peg", read_angle=False),
    }
    for view, letters in (("2", "AB"), ("3", "CD")):
        for c in letters:
            for r in REEDS:
                stem = f"{c}_{r}_"
                reads[stem + "angle"] = indexed(
                    shots[view], c, stem + "far", read_angle=True
                )
                for span in ("near", "far"):
                    reads[stem + span] = indexed(
                        shots[view], c, stem + span, read_angle=False
                    )
    return reads


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(
        NAMES,
        worlds,
        lambda v: [
            swing(worlds[v]),
            trigger_bank(worlds[v], "AB"),
            trigger_bank(worlds[v], "CD"),
            offcut("Spare disconnected striker", "hinge", color=TEAL),
        ],
        answer,
    )

"""A finite strike schedule driven by two separately indexed lockout wheels."""

from math import cos, pi, sin

from spatial_benchmark.dataset.authoring.service_scene import Space, make_layout
from spatial_benchmark.dataset.authoring.spec import Record

CASE_ID = "dual_phase_lockout"
TITLE = "Dual-phase lockout"
QUERY = "finite_strike_schedule_with_two_registered_phase_windows"
QUESTION = (
    "Which drums give exactly two usable strikes before the drive stops? "
    "Each striker starts at blue home and fires each time it reaches its brass mark. "
    "Count a strike only in its tray's collection window, including both ends, "
    "and when both lockout wheels are more than one marked pitch from their own indices. "
    "Select all that apply."
)
OPTIONS = {key: f"Drum {key}" for key in "ABCD"}
SOURCE = (1, 2, 4, 5)
RELEASE = (1, 2, 3, 4, 5)
PERIOD = 16
STRIKER_RATE = 2
LOCK_RATE = 3
STOP = 30
EVENTS = 6
SCALE = 1000
STATE_FIELDS = ("stop", "rearFit") + tuple(
    letter + field
    for letter in OPTIONS
    for field in ("strike", "open", "close", "front", "rear")
)
FIELDS = tuple(f"g{letter}{event}" for letter in OPTIONS for event in range(EVENTS))
SCHEDULE = {
    "A": (2, 0, 27, 3, 15),
    "B": (4, 0, 28, 10, 10),
    "C": (6, 0, 22, 9, 5),
    "D": (8, 2, 46, 8, 12),
}
INK = (33, 49, 51)
BOARD = (145, 160, 156)
STONE = (151, 152, 136)
SCRATCH = (104, 109, 99)
STEEL = (160, 177, 178)
FACE = (82, 106, 109)
GOLD = (245, 185, 58)
RED = (243, 96, 73)
BLUE = (62, 195, 220)
PART = (106, 121, 111)
BODY = (175, 163, 139)
PX_SCALE = 0.195


def fields(state: dict[str, int]) -> dict[str, int]:
    """Finite guarded events, using a signed clearance scale of 1000 per unit."""
    limit, fit = state["stop"], state["rearFit"]
    values = {}
    for letter in OPTIONS:
        strike, start, end, front, rear = (
            state[letter + key] for key in ("strike", "open", "close", "front", "rear")
        )
        for k in range(EVENTS):
            t = strike // STRIKER_RATE + k * PERIOD * SCALE // STRIKER_RATE
            front_distance = phase_gap(LOCK_RATE * t - front)
            rear_distance = phase_gap(LOCK_RATE * t - rear - fit)
            values[f"g{letter}{k}"] = min(
                t - start + 1,
                end - t + 1,
                limit - t,
                front_distance - SCALE,
                rear_distance - SCALE,
            )
    return values


def phase_gap(pitch: int) -> int:
    wrapped = pitch % (PERIOD * SCALE)
    return min(wrapped, PERIOD * SCALE - wrapped)


def trial_state(reversed_fit: bool) -> dict[str, int]:
    numbers = [STOP, -4 if reversed_fit else 0]
    numbers.extend(value for row in SCHEDULE.values() for value in row)
    return dict(zip(STATE_FIELDS, (n * SCALE for n in numbers), strict=True))


def verdict(state: dict[str, int]) -> str:
    return "".join(
        k for k in OPTIONS if sum(state[f"g{k}{i}"] > 0 for i in range(EVENTS)) == 2
    )


def polar(
    center: tuple[float, float], radius: float, t: int, z: float
) -> tuple[float, float, float]:
    theta = 2 * pi * t / PERIOD
    return center[0] + radius * cos(theta), center[1] + radius * sin(theta), z


def positive(s: Space, center: tuple[float, float], radius: float, z: float) -> None:
    points = [polar(center, radius, j, z) for j in range(1, 7)]
    for first, last in zip(points[:-1], points[1:], strict=True):
        s.beam(first, last, 0.032, INK, "Directional casting arrow")
    tip = points[-1]
    for angle in (0.18, 1.39):
        edge = (tip[0] + 0.16 * cos(angle), tip[1] + 0.16 * sin(angle), tip[2])
        s.beam(tip, edge, 0.035, INK, "Arrow tip")


def wheel(
    s: Space,
    name: str,
    center: tuple[float, float],
    radius: float,
    index: int,
    z: float,
    color: tuple[int, int, int] = GOLD,
) -> tuple[str, ...]:
    """One rigid toothed wheel with separate fixed zero and moving index tags."""
    x, y = center
    s.cylinder((x, y, z), radius, 0.152, FACE, "Recessed lockout disk")
    s.cylinder((x, y, z + 0.10), radius * 0.20, 0.08, STEEL, "Axle cap")
    for j in range(PERIOD):
        p = polar(center, radius * 0.81, j, z + 0.08)
        q = polar(center, radius * 1.047, j, z + 0.08)
        s.beam(p, q, 0.045, STEEL, "Physical detent")
    keys = (name + "Center", name + "Zero", name + "Index")
    s.mark(keys[0], (x, y, z + 0.153), BLUE, 0.043)
    s.mark(keys[1], polar(center, radius * 1.11, 0, z + 0.112), BLUE, 0.046)
    b = polar(center, radius * 0.855, index, z + 0.117)
    tip = polar(center, radius * 0.95, index, z + 0.117)
    s.beam(b, tip, 0.037, color, "Fitted index pawl")
    s.mark(keys[2], b, color, 0.044)
    return keys


def bench(s: Space, xy: tuple[float, float], width: float, depth: float) -> None:
    x, y = xy
    s.box((x, y, 0.83), (width, depth, 0.13), BODY, "Mechanical service bench")
    for i in (-1, 1):
        for j in (-1, 1):
            s.box(
                (x + i * width * 0.41, y + j * depth * 0.36, 0.395),
                (0.17, 0.17, 0.79),
                FACE,
                "Bench foot",
            )


def rail(
    s: Space,
    x0: float,
    y: float,
    tick_a: int,
    tick_b: int,
    letter: str,
) -> tuple[str, str]:
    last = 48
    length = last * PX_SCALE
    s.box((x0 + length / 2, y, 0.96), (length + 0.16, 0.19, 0.12), FACE, "Tick rail")
    for t in range(last + 1):
        x = x0 + t * PX_SCALE
        major = t % 4 == 0
        s.box(
            (x, y, 1.033), (0.019, 0.20 if major else 0.12, 0.025), STEEL, "Clock notch"
        )
        if major:
            s.label(str(t), (x, y - 0.195, 1.031), 0.095)
    xa, xb = (x0 + t * PX_SCALE for t in (tick_a, tick_b))
    opening = f"open{letter}"
    closing = f"close{letter}"
    if tick_b > tick_a:
        s.box(
            ((xa + xb) / 2, y + 0.11, 1.063),
            (xb - xa, 0.092, 0.065),
            PART,
            "Open tray track",
        )
        s.mark(opening, (xa, y, 1.092), BLUE, 0.054)
    s.mark(closing, (xb, y, 1.092), RED, 0.054)
    return opening, closing


def room(state: dict[str, int]) -> Space:
    twin = state == fields(trial_state(True))
    s = Space(lighting=(0.63, 396))
    s.floor((4.8, 7.2), (26.3, 22.0), color=STONE)
    for x in range(-7, 18, 2):
        s.box((float(x), 7.2, 0.005), (0.009, 21.6, 0.008), SCRATCH, "Concrete recess")
    for y in range(-3, 19, 2):
        s.box((4.8, float(y), 0.005), (26, 0.009, 0.008), SCRATCH, "Concrete recess")
    s.box((4.8, 17.9, 1.69), (26.15, 0.18, 3.35), BOARD, "Service room boundary")
    bench(s, (4.72, 14.0), 10.78, 4.77)
    bench(s, (4.72, 6.93), 10.78, 4.46)
    bench(s, (4.72, 0.98), 10.78, 4.45)
    bench(s, (-5.0, 8.25), 3.90, 3.26)
    bench(s, (13.4, 10.7), 3.48, 2.50)
    for x, y in ((-3.8, 5.0), (12.9, 7.4), (12.8, 15.1), (14.8, 4.8)):
        s.clutter((x, y, 0.27), BODY, (0.75, 0.56, 0.54))

    s.label("DRIVE TRAIN / ONE TICK", (4.72, 2.97, 0.906), 0.248)
    drive = []
    for name, x, p, lab in (
        ("SRate", 2.32, STRIKER_RATE, "STRIKER"),
        ("FRate", 4.72, LOCK_RATE, "FRONT LOCKOUT"),
        ("RRate", 7.12, LOCK_RATE, "REAR LOCKOUT"),
    ):
        drive.extend(wheel(s, name, (x, 1.73), 0.75, p, 1.04))
        positive(s, (x, 1.73), 0.91, 0.919)
        s.label(lab, (x, 0.70, 0.914), 0.132)
    _, catch = rail(s, 0.05, -0.43, STOP, STOP, "Stop")
    catch_x = 0.05 + STOP * PX_SCALE
    s.box(
        (catch_x, -0.315, 1.086), (0.142, 0.19, 0.104), STEEL, "Bolt-on terminal catch"
    )
    s.mark("stopZero", (0.05, -0.43, 1.093), GOLD, 0.047)
    s.mark("stop48", (0.05 + 48 * PX_SCALE, -0.43, 1.093), GOLD, 0.047)
    s.label("TERMINAL CATCH", (0.94, -0.065, 0.919), 0.149)
    s.label("ONE MARKED NOTCH PER DRIVE TICK", (7.45, -0.075, 0.919), 0.135)
    s.shot(
        (4.72, 1.02, 18),
        (4.72, 1.02, 0),
        10.95,
        *drive,
        catch,
        "stopZero",
        "stop48",
        height_pixels=720,
    )

    index_keys = []
    for letter, (x, y) in zip(
        OPTIONS,
        ((2.33, 14.91), (7.13, 14.91), (2.33, 12.63), (7.13, 12.63)),
        strict=True,
    ):
        strike, _, _, front, rear = SCHEDULE[letter]
        s.label(letter, (x - 2.24, y, 0.923), 0.246)
        for suffix, dx, k, text in (
            ("Strike", -1.42, strike, "STRIKER"),
            ("Front", 0, front, "FRONT"),
            ("Rear", 1.42, rear, "LOOSE REAR"),
        ):
            center = (x + dx, y)
            index_keys.extend(wheel(s, letter + suffix, center, 0.61, k, 1.035))
            positive(s, center, 0.69, 0.928)
            s.label(text, (center[0], y - 0.81, 0.918), 0.101)
    s.label(
        "TRIAL INDEXES    /    BLUE: HOME    /    BRASS: INDEX",
        (4.72, 16.13, 0.919),
        0.20,
    )
    s.shot((4.72, 14.04, 18), (4.72, 14.04, 0), 11.16, *index_keys, height_pixels=880)

    s.cylinder((13.22, 10.44, 1.23), 0.27, 0.55, FACE, "Unmounted collection pot")
    s.cylinder((13.22, 10.44, 1.53), 0.28, 0.058, STEEL, "Unused lid")
    s.box((13.92, 10.83, 1.07), (0.58, 0.37, 0.31), PART, "Disconnected spare tray")
    s.label("SPARES", (13.3, 9.82, 0.916), 0.14)
    s.shot((14.76, 8.28, 3.12), (13.40, 10.57, 1.16), 2.92, height_pixels=690)

    tray_keys = []
    for letter, y in zip(OPTIONS, (8.20, 7.48, 6.76, 6.04), strict=True):
        _, first, last, _, _ = SCHEDULE[letter]
        tray_keys.extend(rail(s, 0.05, y, first, last, letter))
        s.label(letter, (-0.38, y, 0.924), 0.206)
    s.mark("trayZero", (0.05, 5.60, 0.934), GOLD, 0.046)
    s.mark("tray48", (0.05 + 48 * PX_SCALE, 5.60, 0.934), GOLD, 0.046)
    s.label("COLLECTION CONTACTS   /   SHARED DRIVE SCALE", (4.72, 8.77, 0.920), 0.19)
    s.shot(
        (4.72, 7.10, 18),
        (4.72, 7.10, 0),
        10.82,
        *tray_keys,
        "trayZero",
        "tray48",
        height_pixels=570,
    )

    s.box((-5.0, 8.25, 0.981), (3.05, 2.55, 0.157), BOARD, "Spline alignment plate")
    fit_keys = wheel(s, "Fit", (-5.0, 8.25), 0.82, -4 if twin else 0, 1.13, RED)
    positive(s, (-5.0, 8.25), 0.98, 1.073)
    s.box((-5.88, 8.25, 1.191), (0.647, 0.159, 0.131), STEEL, "Rear shaft flange")
    s.label("FITTED REAR SPLINE", (-5.0, 9.40, 1.069), 0.178)
    s.label("BLUE: DRIVE HOME", (-5.65, 7.04, 1.068), 0.113)
    s.label("RED: FITTED KEY", (-4.38, 7.04, 1.068), 0.113)
    s.shot((-5.0, 8.25, 12), (-5.0, 8.25, 0), 3.55, *fit_keys, height_pixels=1325)
    return s


def layout() -> Record:
    worlds = {k: fields(trial_state(k == "twin")) for k in ("base", "twin")}
    return make_layout(FIELDS, worlds, room, verdict)

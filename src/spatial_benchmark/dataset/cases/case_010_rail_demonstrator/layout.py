"""Capture roles and frozen geometry for the rail museum exhibit."""

from dataclasses import asdict, dataclass

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View
from spatial_benchmark.dataset.cases.case_010_rail_demonstrator.motion import (
    CARRIER_RADIUS,
    CLOCK_SECONDS,
    HOOD,
    LOCATORS,
    MAX_SPEED_MM_S,
    POST,
    STALK,
    STOPS,
    TURN_RADIUS_MM,
    WAND_GRID_PITCH,
    WORLDS,
    routes,
    validate,
)

SOURCE = tuple(range(1, 8))
PRIVATE = (8, 16, 24, 32, 40, 48, 56)
QUERY = "indexed_rail_identity_and_arm_reach"
DECK_Z = 1110
FLOOR_Z = 800
ARM_Z = 1070
DECK_PITCH = 200
SCALE_TICK = (212, 79, 151)
ARM_LOCATORS = ((-200, -300), (800, -300), (800, 300), (-200, 300))
FILM_SIZE = (1450, 1050)
ARM_SIZE = (1180, 800)
ANCHOR_PAINTS = ((240, 154, 45), (149, 53, 75), (33, 133, 133), (111, 77, 158))
PAD_PAINTS = ((100, 71, 183), (12, 123, 75), (171, 100, 31), (38, 100, 173))
CROWN = (38, 52, 60)
TARGET = (235, 85, 49)
DETENT = (147, 98, 43)
TRACK_CENTER = (68, 58, 60)
ARM_PIVOT = (50, 67, 94)
ARM_TIP = (213, 66, 52)
ARM_ELBOW = (67, 167, 93)
DRIVE_STOP = (191, 112, 171)
POST_MARK = (70, 172, 176)
SUPPORT_CENTERS = (
    (-620, -1120),
    (-620, 1120),
    (3670, -1120),
    (3670, 1120),
    (1500, 1000),
)
SUPPORT_HALF_WIDTH = 67

XYZ = tuple[float, float, float]


@dataclass(frozen=True)
class Film:
    description: str
    eye: XYZ
    aim: XYZ
    width: float
    sign: int = 1
    roll: float = 0.0


FILMS = {
    1: Film(
        "Initial carrier identification", (1.54, -1.45, 8.4), (1.54, 0, 1.20), 4.86
    ),
    2: Film("Cover-off rail survey", (1.55, -0.18, 8.4), (1.55, 0, 1.19), 4.86),
    3: Film(
        "Carrier positions after the first pulse",
        (2.52, -1.26, 8.4),
        (1.54, 0, 1.20),
        4.89,
        roll=0.12,
    ),
    4: Film(
        "Carrier positions after the second pulse",
        (1.60, 1.41, 8.4),
        (1.54, 0, 1.20),
        4.86,
        roll=-0.08,
    ),
    5: Film(
        "Carrier positions after the final pulse",
        (1.54, 0, 8.4),
        (1.54, 0, 1.20),
        4.86,
    ),
    6: Film(
        "Keyed arm gauge and fitted one-way bracket",
        (0.27, -0.80, 5.55),
        (0.29, 0, 1.05),
        1.46,
    ),
    7: Film(
        "Under-deck receiver survey",
        (1.54, 0.37, 8.4),
        (1.54, 0, 0.80),
        4.86,
    ),
}


def scale_endpoints(role: int) -> tuple[XYZ, XYZ]:
    """Positions of the two inked tick centers on the local metric ruler."""
    if role == 6:
        return (0, -220, ARM_Z + 6), (WAND_GRID_PITCH, -220, ARM_Z + 6)
    z = (FLOOR_Z if role == 7 else DECK_Z) + 6
    return (-400, -774, z), (-400 + DECK_PITCH, -774, z)


def decode(view: int, variant: str) -> tuple[int, str]:
    if view in SOURCE:
        return view, variant
    return (view - 8) % 7 + 1, f"omit-{(view - 8) // 7 + 1}"


def view(identifier: int) -> View:
    role, state = decode(identifier, "base")
    film = FILMS[role]
    name = film.description if state == "base" else f"{state} | {film.description}"
    return View(identifier, name, film.eye, film.aim, 50.0)


def geometry() -> Record:
    return {
        "track_stops_mm": STOPS,
        "frame_locators_mm": LOCATORS,
        "grid_pitch_mm": DECK_PITCH,
        "arm_grid_pitch_mm": WAND_GRID_PITCH,
        "hood_mm": HOOD,
        "curvature_radius_mm": TURN_RADIUS_MM,
        "carrier_radius_mm": CARRIER_RADIUS,
        "pulse_seconds": CLOCK_SECONDS,
        "max_speed_mm_s": MAX_SPEED_MM_S,
        "support_footprint_mm": [SUPPORT_CENTERS, SUPPORT_HALF_WIDTH],
        "sweep_obstruction_mm": {
            "post": POST,
            "stalk": STALK,
            "post_top_above_pad": 92,
            "arm_center_above_pad": 35,
        },
        "stage_elevations_mm": [DECK_Z, FLOOR_Z, ARM_Z],
        "rail_models_mm": {
            mode: {f"{a}-{b}": p for (a, b), p in routes(mode).items()}
            for mode in ("through", "returns")
        },
        "camera_roles": {str(role): asdict(film) for role, film in FILMS.items()},
        "source_views": SOURCE,
        "private_views": PRIVATE,
        "worlds": {name: asdict(world) for name, world in WORLDS.items()},
        "motion_and_reach": validate(),
    }

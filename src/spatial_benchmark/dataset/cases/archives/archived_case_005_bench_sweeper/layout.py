"""One workbench, two carriage stops, and three covered scraper installations."""

from dataclasses import asdict, dataclass

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

QUERY = "bench_sweeper"
QUESTION = (
    "Image 1 shows a spring-return sweeper locked at its working position on a workshop "
    "parts bench. Image 2 shows the same bench with its removable cover and bins lifted "
    "out and the sweeper held at its service stop. The bronze shoe and scraper are "
    "rigidly connected and only slide along the guide. The two photographs look straight "
    "down. The straight-sided catch bins in Image 1 run under the cover between their "
    "two exposed ends.\n\nIn the working position in Image 1, which bin is directly "
    "below the entire brown scraping edge? Choose one."
)
OPTIONS = {key: f"Bin {key}" for key in "ABCD"}
BINS = {"A": (175, 300), "B": (320, 448), "C": (465, 590), "D": (610, 735)}
BIN_DEPTH = (207, 515)
RAIL_ENDS = (105, 805)
RAIL_Y = 126
SPRING_FIXED = 139
SPRING_TURNS = 13
WIRE_RADIUS = 0.002
SPRING_WIRE_LENGTH = 1.06
ARM_BEND_Y = 260
ARM_WIDTH = 17
BLADE_Y = 284
BLADE_DEPTH = 16
COVER_X = (142, 752)
COVER_Y = (239, 364)
COVER_UNDERSIDE = 0.941
BIN_RIM_Z = 0.864
BLADE_BOTTOM = 0.883
ARM_Z = 0.913
RAIL_Z = ARM_Z
CAMERA_WIDTH_M = 1.13
SOURCES = (1, 2)
PRIVATE = (21, 22)


@dataclass(frozen=True)
class Installation:
    working: int
    service: int
    offsets: tuple[int, int]
    answer: str


WORLDS = {
    "base": Installation(390, 265, (108, 162), "C"),
    "twin": Installation(538, 265, (108, 162), "D"),
    "head": Installation(390, 265, (-27, 27), "B"),
}


def at_height(x: float, y: float, z: float) -> tuple[float, float, float]:
    return (x - 445) / 1000, (300 - y) / 1000, z


def view(number: int) -> View:
    title = {1: "Covered working stop", 2: "Uncovered service stop"}[number % 10]
    if number in PRIVATE:
        title += " · centered blade completion"
    return View(number, title, (0, 0, 3.3), (0, 0, 0.82), 60)


def role_world(variant: str, number: int) -> tuple[int, str]:
    return number % 10, "head" if number in PRIVATE else variant


def blade(installation: Installation, role: int) -> tuple[int, int]:
    shoe = installation.working if role == 1 else installation.service
    low, high = installation.offsets
    return shoe + low, shoe + high


def exact(installation: Installation) -> Record:
    left, right = blade(installation, 1)
    exact_options = {
        key: low < left < right < high for key, (low, high) in BINS.items()
    }
    if [key for key, fits in exact_options.items() if fits] != [installation.answer]:
        raise ValueError("The exact blade does not belong to one bin.")

    if not COVER_Y[0] < ARM_BEND_Y - ARM_WIDTH / 2 < BLADE_Y < COVER_Y[1]:
        raise ValueError("The offset-bearing bend must be hidden by the roof.")
    if not COVER_X[0] < left - 3 < right + 3 < COVER_X[1]:
        raise ValueError("The blade must fit entirely under the roof.")
    if not BIN_DEPTH[0] < BLADE_Y - BLADE_DEPTH <= BLADE_Y < BIN_DEPTH[1]:
        raise ValueError("The blade must be over the open depth of the bins.")
    spring_pitch = []
    for shoe in (installation.working, installation.service):
        span = (shoe - 19 - SPRING_FIXED) / 1000
        pitch = span / SPRING_TURNS
        if not RAIL_ENDS[0] < shoe < RAIL_ENDS[1] or pitch <= 2 * WIRE_RADIUS:
            raise ValueError("The shoe is off the guide or the coils overlap.")
        spring_pitch.append(round(pitch * 1000, 6))

    return {
        "blade_endpoints_mm": [[left, BLADE_Y], [right, BLADE_Y]],
        "bin_option_truth": exact_options,
        "blade_to_bin_rim_clearance_mm": round((BLADE_BOTTOM - BIN_RIM_Z) * 1000, 3),
        "arm_to_roof_clearance_mm": round((COVER_UNDERSIDE - ARM_Z - 0.006) * 1000, 3),
        "spring_pitch_mm": spring_pitch,
    }


def geometry() -> Record:
    return {
        "rail_ends_mm": list(RAIL_ENDS),
        "rail_ordinate_mm": RAIL_Y,
        "bin_mouths_mm": {key: [*x, *BIN_DEPTH] for key, x in BINS.items()},
        "cover_x_mm": list(COVER_X),
        "cover_y_mm": list(COVER_Y),
        "spring_wire_diameter_mm": 2 * WIRE_RADIUS * 1000,
        "spring_turns": SPRING_TURNS,
        "blade_edge_ordinate_mm": BLADE_Y,
        "arm_bend_ordinate_mm": ARM_BEND_Y,
        "worlds": {
            name: asdict(state)
            | {"offsets": list(state.offsets), "geometry": exact(state)}
            for name, state in WORLDS.items()
        },
    }

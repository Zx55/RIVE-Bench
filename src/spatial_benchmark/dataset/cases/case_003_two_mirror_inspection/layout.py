"""Exact plan geometry for a two-mirror optical inspection suite."""

from dataclasses import asdict, dataclass, replace
from fractions import Fraction as F
from itertools import product
from typing import Any
from typing import Self


Point = tuple[int, int]
Interval = tuple[int, int]
Gaps = tuple[Interval, Interval]

CAMERA = (1000, 0, 1800)
AIM_TIP = (4500, 840)
TRACK = (3250, 4350)
FRAME_A_Y = (F(157, 1000), F(326, 1000))
OPEN_A_Y = (F(166, 1000), F(317, 1000))
FRAME_B_Y = (F(175, 1000), F(312, 1000))
OPEN_B_Y = (F(184, 1000), F(305, 1000))
FRAME_A_Z = F(57, 1000)
OPEN_A_Z = F(51, 1000)
FRAME_B_Z = F(43, 1000)
OPEN_B_Z = F(36, 1000)
DISK_ANGLE_RADIUS = F(9, 1000)
MAX_FIELD_SLOPE = F(331, 1000)
HOOD_SLOPE_LIMIT = F(322, 1000)
BACK_BLADE_X = 180
BACK_BLADE_ROW = (2945, 4600)
BACK_BLADE_Z = (1470, 2120)
LOW_EYE_Z = 450
SCREEN_Z = 700
SHOE_A_SPARE = (5000, 6500)
SHOE_B_SPARE = (-2600, -1000)
TWIN = "omit-5"
SCREEN_DEPTH = 70
SCREEN_X = (1200, 5350)
SOUTH = 2800
NORTH = 4650
STATIONS: dict[str, Point] = {
    "A": (1800, 1600),
    "B": (4450, 1600),
    "C": (1900, 5900),
    "D": (4800, 5900),
}


@dataclass(frozen=True)
class World:
    first_x: int = 5000
    second_x: int = -1000
    rail_x: int = 3000
    slope: F = F(6, 25)
    south_gaps: Gaps = ((2440, 2820), (3648, 3910))
    north_gaps: Gaps = ((2290, 2580), (3365, 3640))

    def first_distance(self: Self) -> int:
        return self.first_x - CAMERA[0]

    def second_distance(self: Self) -> int:
        return self.first_distance() + self.first_x - self.second_x

    def target_distance(self: Self) -> int:
        return self.second_distance() + self.rail_x - self.second_x

    def target(self: Self) -> tuple[int, F]:
        return self.rail_x, self.target_distance() * self.slope

    def optical_points(self: Self) -> tuple[tuple[int, F], ...]:
        return (
            (CAMERA[0], F(CAMERA[1])),
            (self.first_x, self.first_distance() * self.slope),
            (self.second_x, self.second_distance() * self.slope),
            self.target(),
        )

    def disk_radius(self: Self) -> F:
        return self.target_distance() * DISK_ANGLE_RADIUS


BASE = World()
WORLDS = {
    "base": BASE,
    "omit-1": replace(BASE, slope=F(291, 1000)),
    "omit-2": replace(BASE, first_x=6500),
    "omit-3": replace(BASE, second_x=-2600),
    "omit-4": replace(BASE, rail_x=4600),
    "omit-5": replace(BASE, south_gaps=((2090, 2380), (3230, 3645))),
    "omit-6": replace(BASE, north_gaps=((2060, 2280), (3770, 4050))),
}


def screen(world: World, station: str) -> tuple[int, Gaps]:
    if station in "AB":
        return SOUTH, world.south_gaps
    return NORTH, world.north_gaps


def section_x(eye: Point, target: tuple[int, F], at_y: F) -> F:
    x0, y0 = eye
    x1, y1 = target
    return x0 + (x1 - x0) * (at_y - y0) / (y1 - y0)


def screen_span(world: World, station: str) -> tuple[F, F]:
    y, _ = screen(world, station)
    return tuple(
        sorted(
            section_x(STATIONS[station], world.target(), F(2 * y + edge, 2))
            for edge in (-SCREEN_DEPTH, SCREEN_DEPTH)
        )
    )


def verdict(world: World, station: str) -> bool:
    _, gaps = screen(world, station)
    left, right = screen_span(world, station)
    if not SCREEN_X[0] < left <= right < SCREEN_X[1]:
        raise ValueError("The sightline leaves the modeled screen span.")
    return any(a < left and right < b for a, b in gaps)


def answer(world: World) -> str:
    return "".join(letter for letter in STATIONS if verdict(world, letter))


def signed_margin(world: World, station: str) -> F:
    """Pairwise aperture clearance is positive and guaranteed miss is negative."""

    _, gaps = screen(world, station)
    left, right = screen_span(world, station)
    if verdict(world, station):
        return max(min(left - a, b - right) for a, b in gaps)
    return -min(max(F(0), a - right, left - b) for a, b in gaps)


def check_optics(world: World) -> dict[str, object]:
    """Prove ordering, finite angular apertures and competing-path rejection."""

    cx, cy, cz = CAMERA
    m1, m2, tx = world.first_x, world.second_x, world.rail_x
    if not m2 < cx < tx < m1:
        raise ValueError("The fixed hood can hit Brass before Blue only.")
    if not TRACK[0] <= world.target()[1] <= TRACK[1]:
        raise ValueError("The disk center has left the suspended track.")

    # Unfold each incoming leg in front-to-back travel order.
    body_floor = TRACK[0] - world.disk_radius() - cy
    direct_slope_min = body_floor / (tx - cx)
    first_only_slope_min = body_floor / (2 * m1 - tx - cx)
    if direct_slope_min <= HOOD_SLOPE_LIMIT or first_only_slope_min <= OPEN_A_Y[1]:
        raise ValueError("A short path to the supported disk reaches the hood field.")

    # A real panel behind the target intercepts even single-reflection rays
    # imagined with a wider hood. The valid final leg approaches from its west.
    single_run = 2 * m1 - tx - cx
    cut_ratio = F(single_run - BACK_BLADE_X, single_run)
    single_min = (TRACK[0] - world.disk_radius()) * cut_ratio
    single_max = (TRACK[1] + world.disk_radius()) * cut_ratio
    arm_first_return = (2 * m1 - cx - tx - BACK_BLADE_X) * min(
        HOOD_SLOPE_LIMIT, OPEN_A_Y[1]
    )
    back_coverage = min(
        single_min - BACK_BLADE_ROW[0],
        BACK_BLADE_ROW[1] - single_max,
        cz - world.disk_radius() * cut_ratio - BACK_BLADE_Z[0],
        BACK_BLADE_Z[1] - cz - world.disk_radius() * cut_ratio,
    )
    if back_coverage <= 0 or arm_first_return >= BACK_BLADE_ROW[0]:
        raise ValueError("The physical blade must intercept the short route alone.")

    for aperture in (OPEN_A_Y, OPEN_B_Y):
        if not aperture[0] < world.slope - DISK_ANGLE_RADIUS:
            raise ValueError("The lower disk edge is clipped by a mirror.")
        if not world.slope + DISK_ANGLE_RADIUS < aperture[1]:
            raise ValueError("The upper disk edge is clipped by a mirror.")
    if not DISK_ANGLE_RADIUS < min(OPEN_A_Z, OPEN_B_Z):
        raise ValueError("The disk is clipped in height.")

    # A potential third Brass reach comes after both stops. Its nearest possible
    # row on this hood is beyond Brass's own one-pass reflective strip.
    third_distance = world.second_distance() + m1 - m2
    third_bottom = third_distance * OPEN_B_Y[0]
    brass_top = world.first_distance() * FRAME_A_Y[1]
    if third_bottom <= brass_top:
        raise ValueError("The returned ray can hit Brass a second time.")

    # Even the low edge of the full nested opening clears the low partitions.
    low_optical_height = cz - OPEN_B_Z * (world.target_distance() + 2200)
    if low_optical_height <= 700:
        raise ValueError("The low sightline screen could affect the optical view.")

    return {
        "center_path_mm": [[x, str(y)] for x, y in world.optical_points()],
        "first_front_normal": -1,
        "second_front_normal": 1,
        "direct_min_slope": float(direct_slope_min),
        "brass_only_min_slope": float(first_only_slope_min),
        "hood_max_slope": float(MAX_FIELD_SLOPE),
        "hood_blade_max_slope": float(HOOD_SLOPE_LIMIT),
        "brass_face_max_slope": float(OPEN_A_Y[1]),
        "short_return_blade_margin_mm": float(back_coverage),
        "first_return_pass_margin_mm": float(BACK_BLADE_ROW[0] - arm_first_return),
        "blue_first_is_behind_hood": True,
        "third_brass_minimum_row_mm": float(third_bottom),
        "maximum_brass_frame_row_mm": float(brass_top),
        "nested_disk_min_mm_height": float(low_optical_height),
        "disk_radius_mm": float(world.disk_radius()),
    }


def interval_crossings(
    x_eye: Interval,
    y_eye: Interval,
    x_target: Interval,
    y_target: Interval,
    y_screen: Interval,
) -> tuple[F, F]:
    samples = [
        section_x((xe, ye), (xt, F(yt)), F(ys))
        for xe, ye, xt, yt, ys in product(x_eye, y_eye, x_target, y_target, y_screen)
    ]
    return min(samples), max(samples)


@dataclass(frozen=True)
class Chart:
    size: tuple[int, int]
    center: Point
    pixels_per_mm: float
    roll: float
    height_mm: int


OPTICAL_SIZE = (1100, 740)
OPTICAL_LENS = 36.0 / 0.166
CHARTS = {
    2: Chart((1520, 565), (3550, 385), 0.195, -4, 1080),
    3: Chart((1370, 530), (-1060, 2280), 0.302, 3, 1080),
    4: Chart((1370, 500), (3650, 3755), 0.340, 3, 4800),
    5: Chart((1340, 550), (3310, 2210), 0.286, -2, 1050),
    6: Chart((1340, 560), (3310, 5400), 0.278, 2, 1050),
}
ORIGINALS = tuple(range(1, 7))
OMISSION_START = 7
COVER_BRASS, COVER_BLUE = 43, 44
ROLES = (
    "Hood",
    "Brass plane",
    "Blue plane",
    "Suspension track",
    "South mounts",
    "North mounts",
)


def decode(view: int, variant: str) -> tuple[int, str, str | None]:
    if view in ORIGINALS:
        return view, TWIN if variant == "twin" else "base", None
    if view in (COVER_BRASS, COVER_BLUE):
        return 1, "base", "Brass" if view == COVER_BRASS else "Blue"
    control, role = divmod(view - OMISSION_START, len(ORIGINALS))
    if not 0 <= control < 6:
        raise ValueError(f"Unknown inspection camera ID {view}.")
    return role + 1, f"omit-{control + 1}", None


def layout() -> dict[str, Any]:
    worlds = {
        key: {**asdict(w), "slope": str(w.slope), "answer": answer(w)}
        for key, w in WORLDS.items()
    }
    return {
        "units": "millimeters",
        "hood_optical_origin": CAMERA,
        "hood_guide_endpoint_xy": AIM_TIP,
        "hood_lens_mm": OPTICAL_LENS,
        "hood_stop_max_slope": str(HOOD_SLOPE_LIMIT),
        "suspended_track_rows": TRACK,
        "short_path_blade": {
            "behind_track_mm": BACK_BLADE_X,
            "rows_mm": BACK_BLADE_ROW,
            "height_mm": BACK_BLADE_Z,
        },
        "south_screen_center": SOUTH,
        "north_screen_center": NORTH,
        "screen_depth": SCREEN_DEPTH,
        "screen_x": SCREEN_X,
        "screen_z": SCREEN_Z,
        "low_eye_z": LOW_EYE_Z,
        "floor_stations": STATIONS,
        "charts": {str(key): asdict(val) for key, val in CHARTS.items()},
        "worlds": worlds,
    }

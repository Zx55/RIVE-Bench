"""Locations and projected spot intervals for a single-aperture park booth."""

from dataclasses import dataclass
from fractions import Fraction
from typing import Literal

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

Mode = Literal["primary", "other-hole", "shifted-amber", "target-relocated"]
XY = tuple[float, float]
Vec3 = tuple[float, float, float]
Color = tuple[int, int, int]
SCREEN_DEPTH_MM = 2400
LAMP_Z = 1.80
BAND_MM = (-270, 880)
SPOT_RADIUS_MM = 40
PALETTE = ((53, 144, 146), (197, 112, 82), (87, 115, 184), (165, 99, 153))
AMBER = (239, 154, 43)
RAIL_X = (-2.10, 2.10)


@dataclass(frozen=True)
class Lamp:
    letter: str
    x: int
    depth: int
    color: Color


AMBER_MAIN = Lamp("test", -1200, 6000, AMBER)
AMBER_SHIFT = Lamp("test", 710, 6400, AMBER)
AMBER_CART = Lamp("spare", 460, 4930, AMBER)
TARGETS = (
    Lamp("A", -2160, 6000, PALETTE[0]),
    Lamp("B", 1500, 5000, PALETTE[1]),
    Lamp("C", -280, 8000, PALETTE[2]),
    Lamp("D", 1505, 7800, PALETTE[3]),
)
HOLES = {
    "primary": 400,
    "other-hole": -350,
    "shifted-amber": 950,
    "target-relocated": 400,
}


def amber(mode: Mode) -> Lamp:
    return AMBER_SHIFT if mode == "shifted-amber" else AMBER_MAIN


def targets(mode: Mode) -> tuple[Lamp, ...]:
    if mode == "target-relocated":
        return TARGETS[:-1] + (Lamp("D", 3100, 7800, PALETTE[3]),)
    return TARGETS


def projected(opening: int, lamp: Lamp) -> Fraction:
    return Fraction(
        (lamp.depth + SCREEN_DEPTH_MM) * opening - SCREEN_DEPTH_MM * lamp.x, lamp.depth
    )


def fit(spot: Fraction) -> bool:
    return BAND_MM[0] < spot - SPOT_RADIUS_MM and spot + SPOT_RADIUS_MM < BAND_MM[1]


def answer(mode: Mode) -> str:
    return "".join(
        lamp.letter for lamp in targets(mode) if fit(projected(HOLES[mode], lamp))
    )


CASE_ID = "park_camera_obscura"
TITLE = "The park camera obscura"
QUERY = "pinhole_projected_band"
QUESTION = (
    "The fixed amber lamp made the spot on the booth's screen through its only open pinhole. "
    "The screen is 2.4 m behind the front wall. All fixed lamp centers are at pinhole height, "
    "and the square paving grid is 1 m. The fixed lamps' emitting disks are within 10% of the amber disk's diameter. "
    "If you switch on each other lamp by itself, "
    "which spots would fall completely between the two green strips? "
    "Select all that apply. One or more may be correct."
)
OPTIONS = {
    "A": "The turquoise lamp",
    "B": "The terracotta lamp",
    "C": "The blue lamp",
    "D": "The violet lamp",
}
CORE = (1, 2, 3)
RELEASE = (1, 4, 2, 3)
STATES: dict[str, Mode] = {"base": "primary", "twin": "target-relocated"}
PRIVATE: dict[int, tuple[int, Mode]] = {
    **{10 + role: (role, "other-hole") for role in (1, 2, 3, 4)},
    **{20 + role: (role, "shifted-amber") for role in (1, 2, 3, 4)},
}
APERTURE_RADIUS_MM = 8
LAMP_RADIUS_MM = 45
AMBER_SPOT_RADIUS_MM = Fraction(146, 5)


def role_for(variant: str, identifier: int) -> tuple[int, Mode]:
    if identifier in PRIVATE:
        return PRIVATE[identifier]
    return identifier, STATES[variant]


def camera_setup(role: int) -> tuple[Vec3, Vec3, float, int, int]:
    return {
        1: ((0, -5.93, 1.60), (0, -2.4, 1.61), 52.5, 1440, 1050),
        2: ((0, 3.12, 3.32), (0, 3.12, 0), 7.56, 1200, 1360),
        3: ((0, 4.8, 16), (0, 4.8, 0), 11.6, 1450, 1110),
        4: ((-1.10, 4.70, 1.22), (0.46, 4.68, 1.02), 80, 940, 1520),
    }[role]


def view(identifier: int) -> View:
    role, _ = role_for("base", identifier)
    eye, aim, _, _, _ = camera_setup(role)
    return View(identifier, f"Obscura {identifier:02d}", eye, aim, 36)


def lamp_row(lamp: Lamp) -> Record:
    return {"x_mm": lamp.x, "depth_mm": lamp.depth}


def calibration_source_radius(depth: int) -> Fraction:
    ratio = Fraction(SCREEN_DEPTH_MM, depth)
    return (AMBER_SPOT_RADIUS_MM - (1 + ratio) * APERTURE_RADIUS_MM) / ratio


def geometry_row(mode: Mode) -> Record:
    calibration = amber(mode)
    project = projected(HOLES[mode], calibration)
    if project.denominator != 1:
        raise ValueError("The calibrated projective hit has a fractional millimeter.")
    radius = calibration_source_radius(calibration.depth)
    return {
        "amber": lamp_row(calibration),
        "calibrated_emitter_radius_mm": [radius.numerator, radius.denominator],
        "aperture_mm": HOLES[mode],
        "spot_mm": int(project),
        "lamps": {lamp.letter: lamp_row(lamp) for lamp in targets(mode)},
        "answer": answer(mode),
    }


def geometry() -> Record:
    return {
        "states": {key: geometry_row(value) for key, value in STATES.items()},
        "controls": {
            mode: geometry_row(mode) for mode in ("other-hole", "shifted-amber")
        },
        "radius_mm": {
            "aperture": APERTURE_RADIUS_MM,
            "lamp": LAMP_RADIUS_MM,
            "released_envelope": SPOT_RADIUS_MM,
        },
        "screen_depth_mm": SCREEN_DEPTH_MM,
        "band_mm": list(BAND_MM),
        "common_height_mm": round(1000 * LAMP_Z),
        "rail_span_mm": 4200,
    }

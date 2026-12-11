"""Real and reflected heights in the bicycle court."""

from dataclasses import dataclass
from fractions import Fraction
from typing import Literal

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

State = Literal["primary", "near-post", "low-tip", "blue-sign-up"]
Color = tuple[int, int, int]
Vec3 = tuple[float, float, float]
MIRROR_CAMERA: Vec3 = (0, -6.4, 1.40)
MIRROR_APERTURE = (-1.95, 1.95, 1.62, 3.58)
DATUM = (
    (3.53, (108, 132, 92)),
    (4.05, (184, 153, 81)),
    (4.65, (211, 190, 145)),
    (5.05, (83, 132, 154)),
)
NEAR_POST: Vec3 = (-1.12, -2.0, 0)
FAR_POST: Vec3 = (1.42, -5.0, 0)


@dataclass(frozen=True)
class Sign:
    letter: str
    x: float
    bottom: float
    pavement: float
    color: Color


SIGNS = (
    Sign("C", 5.45, 3.46, 0.06, (48, 117, 80)),
    Sign("B", 7.55, 4.16, 0.90, (208, 169, 57)),
    Sign("A", 9.65, 4.45, 1.50, (52, 99, 158)),
    Sign("D", 11.75, 5.25, 0.50, (181, 91, 51)),
)


def post(state: State) -> Vec3:
    return NEAR_POST if state == "near-post" else FAR_POST


def tip(state: State) -> Vec3:
    return (0, post(state)[1], 3.92 if state in ("near-post", "low-tip") else 4.82)


def signs(state: State) -> tuple[Sign, ...]:
    if state == "blue-sign-up":
        blue = SIGNS[2]
        lifted = Sign(blue.letter, blue.x, 4.95, blue.pavement, blue.color)
        return SIGNS[:2] + (lifted,) + SIGNS[3:]
    return SIGNS


def answer(state: State) -> str:
    top = tip(state)[2]
    choices = [place for place in signs(state) if place.bottom < top]
    return max(choices, key=lambda sign: sign.bottom).letter


def slope(state: State) -> Fraction:
    _, y, z = tip(state)
    return (Fraction(str(z)) - Fraction("1.40")) / (Fraction("6.4") - Fraction(str(y)))


CASE_ID = "bicycle_court_pennant"
TITLE = "Pennant and shop signs at a bicycle court"
QUERY = "reflected_pennant_sign_order"
QUESTION = (
    "Matching painted bands are at the same height. The red pennant's thin tether "
    "runs down its supporting post. Which shop sign has the highest lower edge "
    "that is still below the pennant's pointed tip? Choose one."
)
OPTIONS = {
    "A": "The blue sign",
    "B": "The yellow sign",
    "C": "The green sign",
    "D": "The orange sign",
}
CORE = (1, 2, 3)
RELEASE = (1, 2, 4, 3)
STATES: dict[str, State] = {"base": "primary", "twin": "near-post"}
PRIVATE: dict[int, tuple[int, State]] = {
    12: (2, "low-tip"),
    13: (3, "low-tip"),
    14: (4, "low-tip"),
    31: (1, "blue-sign-up"),
    32: (2, "blue-sign-up"),
    34: (4, "blue-sign-up"),
}


def role_for(variant: str, identifier: int) -> tuple[int, State]:
    if identifier in PRIVATE:
        return PRIVATE[identifier]
    return identifier, STATES[variant]


def camera_setup(role: int) -> tuple[Vec3, Vec3, float, int, int]:
    return {
        1: (MIRROR_CAMERA, (0, 0, 2.98), 31, 1120, 860),
        2: ((-6.2, -3.54, 0.85), (0, -3.48, 0.87), 33, 1150, 900),
        3: ((8.6, -26, 3.00), (8.6, 0, 3.00), 6.0, 1350, 840),
        4: ((-4.53, -2.63, 1.32), (-4.15, -1.43, 0.67), 45, 1050, 890),
    }[role]


def camera_view(identifier: int) -> View:
    role, _ = role_for("base", identifier)
    eye, look, _, _, _ = camera_setup(role)
    return View(identifier, f"Bicycle court {identifier:02d}", eye, look, 35)


def mm(value: float) -> int:
    return round(value * 1000)


def state_record(state: State) -> Record:
    return {
        "pole": "near" if post(state) == NEAR_POST else "far",
        "depth_mm": mm(abs(tip(state)[1])),
        "tip_mm": mm(tip(state)[2]),
        "sign_bottoms_mm": {s.letter: mm(s.bottom) for s in signs(state)},
        "support_bases_mm": {s.letter: mm(s.pavement) for s in signs(state)},
        "answer": answer(state),
    }


def geometry() -> Record:
    return {
        "camera": list(map(mm, MIRROR_CAMERA)),
        "glazing": list(map(mm, MIRROR_APERTURE)),
        "bands": [mm(height) for height, _ in DATUM],
        "states": {variant: state_record(state) for variant, state in STATES.items()},
        "controls": {
            state: state_record(state) for state in ("low-tip", "blue-sign-up")
        },
    }

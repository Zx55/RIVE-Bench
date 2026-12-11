"""The hidden shoe, keyed pin and four final seating poses."""

from dataclasses import dataclass
from typing import Literal

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

State = Literal["primary", "opposite-shoe", "turned-cradle", "changed-sockets"]
Color = tuple[int, int, int]
Vec2 = tuple[float, float]
Pad = tuple[float, float, float, float]
SHOE: Pad = (0.15, 0.95, -0.22, 0.34)
PIN: Vec2 = (0.73, 0.56)
PIN_RADIUS = 0.034
SOCKET_RADIUS = 0.10
CRADLE_Y = -6.40


@dataclass(frozen=True)
class Bay:
    letter: str
    center: Vec2
    pad: Pad
    socket: Vec2
    color: Color


BAYS = (
    Bay("A", (-4.2, 2.12), (0.33, 0.79, -0.35, 0.45), (0.73, 0.56), (57, 118, 77)),
    Bay("B", (-1.4, 2.12), (0.04, 1.08, -0.35, 0.45), (0.73, 0.56), (57, 99, 148)),
    Bay("C", (1.4, 2.12), (0.04, 1.08, -0.35, 0.45), (0.31, 0.56), (194, 139, 63)),
    Bay("D", (4.2, 2.12), (-1.08, -0.04, -0.45, 0.35), (-0.73, -0.56), (132, 90, 133)),
)


def opposite_pad(pad: Pad) -> Pad:
    left, right, low, high = pad
    return -right, -left, -high, -low


def shoe(state: State) -> tuple[Pad, Vec2]:
    if state in ("opposite-shoe", "turned-cradle"):
        return opposite_pad(SHOE), (-PIN[0], -PIN[1])
    return SHOE, PIN


def bays(state: State) -> tuple[Bay, ...]:
    if state != "changed-sockets":
        return BAYS
    first, second, third, last = BAYS
    return (
        first,
        Bay(second.letter, second.center, second.pad, third.socket, second.color),
        Bay(third.letter, third.center, third.pad, second.socket, third.color),
        last,
    )


def mm(metres: float) -> int:
    return round(1000 * metres)


def answer(state: State) -> str:
    contacts, key = shoe(state)
    x0, x1, y0, y1 = map(mm, contacts)
    pin_x, pin_y = map(mm, key)
    choices = []
    for dock in bays(state):
        left, right, front, back = map(mm, dock.pad)
        sx, sy = map(mm, dock.socket)
        delta_squared = (pin_x - sx) ** 2 + (pin_y - sy) ** 2
        fits_rest = left <= x0 <= x1 <= right and front <= y0 <= y1 <= back
        if fits_rest and delta_squared <= mm(SOCKET_RADIUS - PIN_RADIUS) ** 2:
            choices.append(dock.letter)
    return "".join(choices)


Vec3 = tuple[float, float, float]
CHASSIS = ((-1.20, -0.82), (1.20, -0.82), (1.20, 0.50), (0.88, 0.82), (-1.20, 0.82))
CURBS = ((-2.75, -2.28), (2.75, -2.28))
CRADLE_HALF_X_MM = 1200
CURB_SPAN_MM = 5500
SHOE_BOTTOM_MM = -221
PIN_TIP_MM = -289
PIN_ARM_BOTTOM_MM = -189
REST_TOP_MM = 261
SOCKET_MOUTH_MM = 247
SOCKET_FLOOR_MM = 96
CASE_ID = "yard_cradle"
TITLE = "Docking a maintenance cradle"
QUERY = "registered_cradle_dock_fit"
QUESTION = (
    "Set the cradle onto a bay in its lowered orientation, with its center over the bay's cross. "
    "The sockets have enough depth and rim clearance wherever the pin fits inside the opening. "
    "Which bay lets the whole underside shoe sit inside the raised rest's edges while its pin "
    "fits into the round socket? Choose one."
)
OPTIONS = {
    "A": "The green bay",
    "B": "The blue bay",
    "C": "The ochre bay",
    "D": "The violet bay",
}
CORE = (1, 2, 3)
RELEASE = (1, 2, 4, 3)
STATES: dict[str, State] = {"base": "primary", "twin": "changed-sockets"}
PRIVATE: dict[int, tuple[int, State]] = {
    11: (1, "opposite-shoe"),
    12: (2, "opposite-shoe"),
    13: (3, "opposite-shoe"),
    14: (4, "opposite-shoe"),
    21: (1, "turned-cradle"),
    22: (2, "turned-cradle"),
    23: (3, "turned-cradle"),
    24: (4, "turned-cradle"),
}


def role_for(variant: str, identifier: int) -> tuple[int, State]:
    if identifier in PRIVATE:
        return PRIVATE[identifier]
    return identifier, STATES[variant]


def camera_setup(role: int) -> tuple[Vec3, Vec3, float, int, int]:
    return {
        1: ((-0.54, -3.40, 1.78), (0, -6.38, 1.12), 43, 1350, 1010),
        2: ((0, -4.62, 9), (0, -4.62, 0), 5.66, 1370, 1015),
        3: ((0, 0.46, 11), (0, 0.46, 0), 7.65, 1440, 925),
        4: ((-5.18, 1.11, 1.70), (-4.24, 2.19, 0.13), 40, 1340, 1010),
    }[role]


def view(identifier: int) -> View:
    role, _ = role_for("base", identifier)
    eye, aim, _, _, _ = camera_setup(role)
    return View(identifier, f"Service cradle {identifier:02d}", eye, aim, 36)


def geometry_row(state: State) -> Record:
    tipped_rect, tipped_pin = shoe(
        "opposite-shoe" if state == "opposite-shoe" else "primary"
    )
    final_rect, final_pin = shoe(state)
    return {
        "tipped_rect_mm": list(map(mm, tipped_rect)),
        "tipped_pin_mm": list(map(mm, tipped_pin)),
        "yaw_half_turn": state == "turned-cradle",
        "final_rect_mm": list(map(mm, final_rect)),
        "final_pin_mm": list(map(mm, final_pin)),
        "bays": [
            {
                "option": bay.letter,
                "pad_mm": list(map(mm, bay.pad)),
                "socket_mm": list(map(mm, bay.socket)),
            }
            for bay in bays(state)
        ],
        "answer": answer(state),
    }


def geometry() -> Record:
    return {
        "states": {name: geometry_row(mode) for name, mode in STATES.items()},
        "controls": {
            mode: geometry_row(mode) for mode in ("opposite-shoe", "turned-cradle")
        },
        "scales_mm": {"chassis_width": 2 * CRADLE_HALF_X_MM, "curb_span": CURB_SPAN_MM},
        "stacks_mm": {
            "shoe_bottom": SHOE_BOTTOM_MM,
            "pin_tip": PIN_TIP_MM,
            "arm_bottom": PIN_ARM_BOTTOM_MM,
            "rest_top": REST_TOP_MM,
            "socket_mouth": SOCKET_MOUTH_MM,
            "socket_floor": SOCKET_FLOOR_MM,
            "socket_radius": mm(SOCKET_RADIUS),
            "pin_radius": mm(PIN_RADIUS),
        },
    }

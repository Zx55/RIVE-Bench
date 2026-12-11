"""One shared hoop layout and the exact five photographed roles."""

from fractions import Fraction

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

from .geometry import alternative, read

CONFIG = read()
CASE_ID = "hoop_display"
QUERY = "perpendicular_convex_hoop_interlacement"
TITLE = CONFIG["title"]
QUESTION = CONFIG["question"]
OPTIONS = CONFIG["options"]
CORE = (1, 2, 3, 4)
RELEASE = (1, 5, 2, 3, 4)
UNIT_M = CONFIG["unit_mm"] / 1000
ZERO = 0.88
CORNER_M = 0.0040
BRACKET_SOUTH = -0.100
CAMERAS = {
    1: ((0, 0, 1.56), (0, 0, ZERO), 0.585, (0, 0, 0)),
    2: ((0, -0.660, ZERO + 0.037), (0, 0, ZERO + 0.037), 0.563, (1, 0, 0)),
    3: (
        (-0.560, 0.035, ZERO + 0.048),
        (-0.170, 0.035, ZERO + 0.048),
        0.218,
        (1, 0, -1),
    ),
    4: ((-0.161, -0.148, ZERO + 0.036), (-0.0725, -0.101, ZERO + 0.036), 0.133, None),
    5: ((0.154, -0.025, 1.40), (0.154, -0.025, ZERO), 0.099, (0, 0, 0)),
}
# Two photographed calibrating screw pairs give independent common x/y and z
# scale. Positions of the visible feature groups are part of the fixture.
PALE_UV = ((-8.9, -6.42), (8.9, -6.42), (8.9, 6.45))
LEVEL_XZ = ((-9.5, -2.66), (9.5, -2.66), (9.5, 5.48))


def serial(value: object) -> object:
    if isinstance(value, Fraction):
        return float(value)
    if isinstance(value, dict):
        return {key: serial(row) for key, row in value.items()}
    if isinstance(value, (list, tuple)):
        return [serial(row) for row in value]
    return value


def geometry() -> Record:
    fields = ("brass", "hoops", "tagged", "ribbon_anchor")
    rows = {"base": CONFIG} | {f"omit_{r}": alternative(CONFIG, r) for r in CORE}
    return {
        "worlds": {
            k: {name: serial(row[name]) for name in fields} for k, row in rows.items()
        },
        "unit_mm": CONFIG["unit_mm"],
        "wire_radius_unit": float(Fraction(CONFIG["wire_radius"])),
        "bend_radius_mm": CORNER_M * 1000,
    }


def state_for(variant: str, view: int) -> tuple[int, str]:
    if view < 100:
        return view, "base" if variant == "base" else "omit_4"
    return view % 10, f"omit_{(view - 100) // 10}"


def view(index: int) -> View:
    role, state = state_for("base", index)
    eye, aim, *_ = CAMERAS[role]
    return View(index, f"Hoop photograph {role} {state}", eye, aim, 50)


def private_views() -> tuple[View, ...]:
    return tuple(view(100 + 10 * omit + role) for omit in CORE for role in (*CORE, 5))

"""Sight through both faces of two offset gallery door slabs."""

from fractions import Fraction
from itertools import product
from math import ceil, floor, pi

from spatial_benchmark.dataset.authoring.service_scene import (
    BASE,
    INK,
    PALETTE,
    STONE,
    TIMBER,
    Space,
    make_layout,
    point,
)
from spatial_benchmark.dataset.authoring.spec import Record

METAL = (203, 179, 125)
GOLD = (238, 179, 58)
TEAL = (55, 122, 119)
BRICK = (158, 97, 77)
WALL = (192, 181, 164)
HEAD = 1.6
THICK = 0.07
SEATS = dict(zip("ABCD", (-4.0, -1.4, 1.4, 4.0), strict=True))
REFERENCE = {"1": (-0.54, -0.15, 4.8), "2": (4.31, 2.2, 7.6), "3": (8.44, 6.2, 10.8)}
FIELDS = ("sx", "sy", "ex", "g1x", "g1lo", "g1hi", "g2x", "g2lo", "g2hi", *SEATS)
MARGIN_FIELDS = tuple(
    f"{letter.lower()}_{gate}_{face}_{jamb}"
    for letter, gate, face, jamb in product(
        SEATS, ("g1", "g2"), ("front", "back"), ("lo", "hi")
    )
)
BASE_WORLD = dict(
    zip(
        FIELDS,
        (1000, 300, 0, 300, -260, 240, 700, 130, 360, -400, -140, 140, 400),
        strict=True,
    )
)
TWIN_WORLD = BASE_WORLD | {"sy": 200}
CONTROLS = {
    "ignore_near_door": (BASE_WORLD | {"g1hi": 500}, "BCD"),
    "far_sign_shift": (TWIN_WORLD, "C"),
    "ignore_far_door": (BASE_WORLD | {"g2lo": -500}, "ABC"),
}


def clearance(world: dict[str, int], letter: str, gate: str) -> int:
    sx, sy, ex, ey = (world[key] for key in ("sx", "sy", "ex", letter))
    span = sx - ex
    x, lo, hi = (world[gate + key] for key in ("x", "lo", "hi"))
    if not ex < x - 7 < x + 7 < sx:
        raise ValueError("A gate must be between the eyes and the sign.")
    bounds = [ey * span + (face - ex) * (sy - ey) for face in (x - 7, x + 7)]
    return min(min(bounds) - lo * span, hi * span - max(bounds))


def answer(world: dict[str, int]) -> str:
    return "".join(
        letter
        for letter in SEATS
        if min(clearance(world, letter, gate) for gate in ("g1", "g2")) > 0
    )


def draw(world: dict[str, int]) -> Space:
    scene = Space()
    scene.floor((5, 0), (13, 10.2), z=0, color=STONE)
    for y in (-4, -3, -2, -1, 0, 1, 2, 3, 4):
        scene.beam(
            (-0.75, y, 0.007),
            (10.25, y, 0.007),
            0.024,
            METAL,
            "Longitudinal paving joint",
        )
    for x in range(11):
        scene.beam(
            (x, -4.98, 0.007), (x, 4.98, 0.007), 0.020, METAL, "Transverse paving joint"
        )
    scene.box((5, -5.06, 0.49), (12.4, 0.18, 0.98), WALL, "South gallery wall")
    scene.box((5, 5.06, 0.60), (12.4, 0.18, 1.20), WALL, "North gallery wall")
    scene.beam(
        (-0.85, 4.8, 1.24),
        (10.25, 4.8, 1.24),
        0.077,
        GOLD,
        "Continuous stair-side registration rail",
    )
    for index, (prefix, color) in enumerate((("g1", TEAL), ("g2", BRICK))):
        x, lo, hi = (world[prefix + key] / 100 for key in ("x", "lo", "hi"))
        for y0, y1 in ((-5.00, lo), (hi, 5.00)):
            scene.box(
                (x, (y0 + y1) / 2, 1.45),
                (2 * THICK, y1 - y0, 2.9),
                color,
                "Solid partition beside straight aperture",
            )
        for name, y, direction in (("lo", lo, -1), ("hi", hi, 1)):
            scene.cylinder(
                (x, y + direction * 0.15, 2.937),
                0.144,
                0.069,
                METAL,
                "Jamb-side reference peg",
            )
            scene.mark(
                prefix + name, (x, y + direction * 0.15, 2.982), PALETTE[6], 0.116
            )
        scene.label(str(index + 1), (x - 0.29, 4.3, 0.055), 0.24, color=INK)
    ex = world["ex"] / 100
    for i, letter in enumerate(SEATS):
        y = world[letter] / 100
        scene.box((-0.52, y, 0.28), (0.69, 0.86, 0.50), TIMBER, "Marked gallery bench")
        scene.beam(
            (ex, y, 0.03), (ex, y, HEAD), 0.065, BASE, "Marked eye point tripod post"
        )
        scene.mark("eye" + letter, (ex, y, HEAD), PALETTE[i], 0.135)
        scene.label(letter, (-0.54, y, 0.55), 0.34, color=INK)
    sx, sy = world["sx"] / 100, world["sy"] / 100
    scene.box((10.26, 0, 1.51), (0.16, 10.0, 3.02), WALL, "Terminal wall")
    scene.box((sx + 0.045, sy, HEAD), (0.10, 0.86, 0.82), GOLD, "Fixed yellow sign")
    scene.beam(
        (sx + 0.12, sy, HEAD), (sx + 0.24, sy, HEAD), 0.075, METAL, "Wall sign standoff"
    )
    scene.mark("sign", (sx, sy, HEAD + 0.431), GOLD, 0.118)
    for i, (view, (xr, x0, x1)) in enumerate(REFERENCE.items()):
        for prefix, xyz, color in (
            ("left", (xr, -4.61, 0.024), TEAL),
            ("right", (xr, 4.55, 0.024), BRICK),
            ("front", (x0, -4.19, 0.024), PALETTE[6]),
            ("back", (x1, -4.19, 0.024), PALETTE[0]),
        ):
            scene.mark(view + prefix, xyz, color, 0.138)
        scene.clutter((xr + 0.44, 4.81, 0.31), color=TIMBER, size=(0.58, 0.40, 0.58))
    scene.floor((6.3, -8.45), (5.8, 4.4), z=0, color=STONE)
    scene.box((6.75, -8.81, 0.76), (0.10, 1.25, 1.26), GOLD, "Unmounted spare panel")
    scene.box(
        (6.95, -8.85, 0.31), (1.07, 1.76, 0.62), TIMBER, "Equipment support crate"
    )

    def refs(view: str) -> tuple[str, ...]:
        return tuple(view + prefix for prefix in ("left", "right", "front", "back"))

    eyes = tuple("eye" + letter for letter in SEATS)
    gates = tuple(prefix + side for prefix in ("g1", "g2") for side in ("lo", "hi"))
    scene.shot((2, 0, 25), (2, 0, 0), 10.94, *refs("1"), *eyes, yaw=pi / 2)
    scene.shot((5, 0, 25), (5, 0, 0), 10.94, *refs("2"), *gates, yaw=pi / 2)
    scene.shot((8.45, 0, 25), (8.45, 0, 0), 10.94, *refs("3"), "sign", yaw=pi / 2)
    scene.shot((10.53, -12.6, 4.13), (6.53, -8.65, 0.67), 4.25)
    return scene


def register(
    frame: Record, view: str, mark: str, axis: str
) -> tuple[float, tuple[float, float]]:
    if axis == "x":
        names = (view + "front", view + "back")
        known = REFERENCE[view][1:]
        index = 1
    else:
        names = (view + "left", view + "right")
        known = (-4.61, 4.55)
        index = 0
    p = point(frame, mark)[index]
    a, b = (point(frame, name)[index] for name in names)
    low, high = known
    dx = high - low
    if abs(b - a) < 10:
        raise ValueError("The tiled direction needs distinct datums.")
    nominal = low + (p - a) * dx / (b - a)
    values = [
        low + (p + dp - a - da) * dx / (b + db - a - da)
        for dp, da, db in product((-3, 3), repeat=3)
    ]
    return nominal, (min(values), max(values))


def observed(evidence: Record) -> tuple[dict[str, int], dict[str, tuple[float, float]]]:
    target, intervals = {}, {}

    def bind(
        name: str, view: str, mark: str, axis: str, correction: float = 0.0
    ) -> None:
        nominal, bounds = register(evidence[view], view, mark, axis)
        target[name] = round(10 * (nominal + correction)) * 10
        intervals[name] = (bounds[0] + correction, bounds[1] + correction)

    bind("ex", "1", "eyeA", "x")
    for letter in SEATS:
        bind(letter, "1", "eye" + letter, "y")
    for gate in ("g1", "g2"):
        bind(gate + "x", "2", gate + "lo", "x")
        # Read peg centers before removing the visible jamb-tab offsets.
        bind(gate + "lo", "2", gate + "lo", "y", 0.15)
        bind(gate + "hi", "2", gate + "hi", "y", -0.15)
    bind("sx", "3", "sign", "x")
    bind("sy", "3", "sign", "y")
    return target, intervals


def exact_face_margins(world: dict[str, int]) -> dict[str, int]:
    result = {}
    for letter, gate, (side, face) in product(
        SEATS, ("g1", "g2"), (("front", -7), ("back", 7))
    ):
        sx, sy, ex, ey = (world[key] for key in ("sx", "sy", "ex", letter))
        x = world[gate + "x"] + face
        ordinate = ey + Fraction((sy - ey) * (x - ex), sx - ex)
        stem = f"{letter.lower()}_{gate}_{side}"
        result[stem + "_lo"] = floor(10 * (ordinate - world[gate + "lo"]))
        result[stem + "_hi"] = floor(10 * (world[gate + "hi"] - ordinate))
    return result


def audit(evidence: Record) -> Record:
    world, bounds = observed(evidence)
    all_margins, face_intervals = {}, {}
    for letter in SEATS:
        readings = {}
        for gate in ("g1", "g2"):
            dimensions = (
                "sx",
                "sy",
                "ex",
                letter,
                gate + "x",
                gate + "lo",
                gate + "hi",
            )
            values = []
            face_values = {
                f"{face}_{jamb}": []
                for face, jamb in product(("front", "back"), ("lo", "hi"))
            }
            for sx, sy, ex, ey, x, lo, hi in product(
                *(bounds[name] for name in dimensions)
            ):
                if not ex < x - THICK < x + THICK < sx:
                    raise ValueError(
                        "The source does not order the viewing slab and endpoints."
                    )
                # The ray-face ordinate is monotone or constant in each independent
                # variable when the others are fixed and depth is strictly ordered.
                faces = [
                    ey + (sy - ey) * (f - ex) / (sx - ex)
                    for f in (x - THICK, x + THICK)
                ]
                for face, ordinate in zip(("front", "back"), faces, strict=True):
                    face_values[face + "_lo"].append(ordinate - lo)
                    face_values[face + "_hi"].append(hi - ordinate)
                values.append(min(min(faces) - lo, hi - max(faces)))
            minimum, maximum = min(values), max(values)
            if minimum <= 0 <= maximum:
                raise ValueError(f"The jamb margin is unresolved at {letter}, {gate}.")
            if (minimum > 0) != (clearance(world, letter, gate) > 0):
                raise ValueError(
                    "The continuous native margin disagrees with the discrete verdict."
                )
            readings[gate] = [minimum, maximum]
            for key, samples in face_values.items():
                face_intervals[f"{letter.lower()}_{gate}_{key}"] = [
                    floor(1000 * min(samples)) - 1,
                    ceil(1000 * max(samples)) + 1,
                ]
        all_margins[letter] = readings
    return {
        "jamb_clearances_under_3px": all_margins,
        "intervals_m": {name: list(values) for name, values in bounds.items()},
        "face_intervals_mm": face_intervals,
    }


def decode(evidence: Record) -> dict[str, int]:
    return observed(evidence)[0]


def geometry() -> Record:
    return make_layout(FIELDS, {"base": BASE_WORLD, "twin": TWIN_WORLD}, draw, answer)

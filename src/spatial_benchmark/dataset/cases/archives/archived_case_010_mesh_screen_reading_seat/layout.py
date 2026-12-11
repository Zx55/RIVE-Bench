"""Two measured screen rectangles clip rays from a finite label."""

from spatial_benchmark.dataset.authoring.service_scene import (
    BASE,
    PALETTE,
    TIMBER,
    Space,
    make_layout,
    point,
)
from spatial_benchmark.dataset.authoring.spec import Record

FIELDS = (
    "y0",
    "yn",
    "yf",
    "yt",
    *(f"{a}{q}" for a in "ABCD" for q in "xz"),
    *(f"{q}{end}" for q in ("n", "f", "t") for end in ("x0", "x1", "z0", "z1")),
)
BASE_WORLD = dict(
    zip(
        FIELDS,
        (
            0,
            20,
            60,
            80,
            -14,
            20,
            -4,
            31,
            10,
            20,
            0,
            18,
            -7,
            10,
            10,
            32,
            -9,
            5,
            14,
            24,
            -5,
            5,
            20,
            24,
        ),
        strict=True,
    )
)
TWIN_WORLD = {**BASE_WORLD, "fz0": 21, "fz1": 28}
CONTROLS = {
    "raised_far_opening": (TWIN_WORLD, "B"),
    "wider_near_aperture": ({**BASE_WORLD, "nx0": -16}, "AD"),
    "wider_far_aperture": ({**BASE_WORLD, "fx1": 8}, "CD"),
}
WIDTH = 5.5
HEIGHT = 760
PIXELS = 1120
LOOK_Z = 2.15
LOOK_Y = 4.0


def fits(w: dict[str, int], label: str, hole: str) -> bool:
    first = w["y0"]
    depth = w["yt"] - first
    aperture = w[f"y{hole}"] - first
    for coord in "xz":
        eye = w[f"{label}{coord}"]
        for end in "01":
            target = w[f"t{coord}{end}"]
            projection = eye * (depth - aperture) + target * aperture
            if (
                not w[f"{hole}{coord}0"] * depth
                < projection
                < w[f"{hole}{coord}1"] * depth
            ):
                return False
    return True


def answer(w: dict[str, int]) -> str:
    return "".join(
        letter for letter in "ABCD" if fits(w, letter, "n") and fits(w, letter, "f")
    )


def screen(
    s: Space,
    world: dict[str, int],
    group: str,
    depth: float,
) -> None:
    x0, x1, z0, z1 = (world[f"{group}{k}"] / 10 for k in ("x0", "x1", "z0", "z1"))
    color = (90, 125, 103)
    for lo, hi, bottom, top in (
        (-2.25, x0, 0.0, 3.75),
        (x1, 2.25, 0.0, 3.75),
        (x0, x1, 0.0, z0),
        (x0, x1, z1, 3.75),
    ):
        x, z = (lo + hi) / 2, (bottom + top) / 2
        s.box(
            (x, depth, z), (hi - lo, 0.17, top - bottom), color, "Opaque green screen"
        )
        for inset in (0.16, 0.33):
            if hi - lo > 0.60:
                s.box(
                    (lo + inset, depth - 0.095, z),
                    (0.042, 0.035, top - bottom),
                    BASE,
                    "Screen slat",
                )
    for edge, x, z in (
        ("x0", x0, (z0 + z1) / 2),
        ("x1", x1, (z0 + z1) / 2),
        ("z0", (x0 + x1) / 2, z0),
        ("z1", (x0 + x1) / 2, z1),
    ):
        s.mark(f"{group}{edge}", (x, depth + 0.111, z), PALETTE[6], 0.052, face="back")


def draw(w: dict[str, int]) -> Space:
    s = Space()
    s.floor((0.0, 4.3), (5.4, 10.8), 0.0, (165, 167, 139))
    for y in (0.13, 1.2, 3.8, 5.2, 7.25, 8.55):
        s.box(
            (2.36, y, 1.7),
            (0.115, 0.115, 3.4),
            BASE,
            "Continuous right window rail upright",
        )
        s.box(
            (-2.36, y, 1.7),
            (0.115, 0.115, 3.4),
            BASE,
            "Continuous left window rail upright",
        )
    for x in (-2.36, 2.36):
        s.beam((x, -0.7, 3.4), (x, 8.72, 3.4), 0.12, BASE, "Kiosk top rail")
        s.beam((x, -0.7, 0.18), (x, 8.72, 0.18), 0.12, BASE, "Kiosk base rail")
    s.box(
        (-2.60, 4.0, 0.086), (0.21, 9.2, 0.16), TIMBER, "Overhead depth reference rail"
    )
    for key in ("0", "n", "f", "t"):
        s.mark(f"y{key}", (-2.60, w[f"y{key}"] / 10, 0.17), PALETTE[1], 0.10)
    for i, letter in enumerate("ABCD"):
        x, z = (w[f"{letter}{k}"] / 10 for k in ("x", "z"))
        s.box((x, 0.0, z - 0.40), (0.72, 0.53, 0.13), PALETTE[i], "Seat pad")
        s.box(
            (x, 0.23, (z - 0.40) / 2),
            (0.21, 0.20, z - 0.40),
            TIMBER,
            "Tall seat pedestal",
        )
        s.box((x, -0.22, z), (0.22, 0.16, 0.11), INK_COLOR, "Striped eye fixture")
        for dx in (-0.072, 0.072):
            s.box(
                (x + dx, -0.308, z),
                (0.027, 0.024, 0.115),
                PALETTE[6],
                "Eye-height stripe",
            )
        s.mark(f"{letter}eye", (x, -0.33, z), PALETTE[i], 0.047, face="front")
        s.label(letter, (x, -0.305, z - 0.23), 0.24, face="front", color=PALETTE[i])
    for code in ("n", "f"):
        screen(s, w, code, w[f"y{code}"] / 10)
    x0, x1, z0, z1 = (w[f"t{k}"] / 10 for k in ("x0", "x1", "z0", "z1"))
    target_y = w["yt"] / 10
    s.box(
        ((x0 + x1) / 2, target_y, (z0 + z1) / 2),
        (x1 - x0, 0.10, z1 - z0),
        PALETTE[3],
        "Red label",
    )
    s.label(
        "SERVICE",
        (0.0, target_y - 0.057, (z0 + z1) / 2),
        0.16,
        face="front",
        color=PALETTE[6],
    )
    for key, x, z in (
        ("x0", x0, (z0 + z1) / 2),
        ("x1", x1, (z0 + z1) / 2),
        ("z0", (x0 + x1) / 2, z0),
        ("z1", (x0 + x1) / 2, z1),
    ):
        s.mark(f"t{key}", (x, target_y - 0.07, z), PALETTE[1], 0.046, face="front")
    for y in (0.0, 3.8, 7.2):
        s.clutter((2.08, y, 0.35), size=(0.43, 0.59, 0.70))
        s.clutter((-1.93, y + 0.4, 0.23), color=BASE, size=(0.33, 0.52, 0.46))
    for z in (0.12, 2.6):
        s.beam((5.5, 4.0, z), (7.5, 4.0, z), 0.12, BASE, "Detached trellis rail")
    for x in (5.5, 7.5):
        s.beam((x, 4.0, 0.12), (x, 4.0, 2.6), 0.12, BASE, "Detached trellis uprights")
    s.beam(
        (5.5, 4.0, 0.12), (7.5, 4.0, 2.6), 0.13, PALETTE[0], "Detached diagonal brace"
    )
    s.clutter((6.92, 4.6, 0.35), size=(0.52, 0.73, 0.70))
    s.shot(
        (0.0, LOOK_Y, 25.0),
        (0.0, LOOK_Y, 0.2),
        14.8,
        *(f"y{k}" for k in ("0", "n", "f", "t")),
    )
    for pre, y, keys in (
        ("seats", -1.1, tuple(f"{a}eye" for a in "ABCD")),
        ("near", 2.7, tuple(f"n{k}" for k in ("x0", "x1", "z0", "z1"))),
        ("far", 6.7, tuple(f"f{k}" for k in ("x0", "x1", "z0", "z1"))),
        ("label", 7.25, tuple(f"t{k}" for k in ("x0", "x1", "z0", "z1"))),
    ):
        s.shot(
            (0.0, y, LOOK_Z),
            (0.0, y + (1.0 if pre in ("seats", "label") else -1.0), LOOK_Z),
            WIDTH,
            *keys,
        )
    s.shot((6.3, 0.1, 3.0), (6.5, 4.0, 1.25), 5.0)
    return s


INK_COLOR = (52, 58, 54)


def decode(e: Record) -> dict[str, int]:
    output = {}

    def bin_value(value: float) -> int:
        result = round(value)
        if abs(value - result) >= 0.43:
            raise ValueError(
                f"At least one aperture after raster tolerance straddles a bin: {value}."
            )
        return result

    for name in ("0", "n", "f", "t"):
        y = point(e["1"], f"y{name}")[1]
        output[f"y{name}"] = bin_value(10 * (LOOK_Y + (HEIGHT / 2 - y) * 14.8 / PIXELS))
    for a in "ABCD":
        x, z = point(e["2"], f"{a}eye")
        output[f"{a}x"] = bin_value(10 * (x - PIXELS / 2) * WIDTH / PIXELS)
        output[f"{a}z"] = bin_value(10 * (LOOK_Z + (HEIGHT / 2 - z) * WIDTH / PIXELS))
    for idx, label in enumerate("nft", 3):
        for dim, end in ((d, u) for d in "xz" for u in "01"):
            key = f"{label}{dim}{end}"
            x, z = point(e[str(idx)], key)
            output[key] = bin_value(
                10 * (x - PIXELS / 2) * WIDTH / PIXELS * (-1 if idx in (3, 4) else 1)
                if dim == "x"
                else 10 * (LOOK_Z + (HEIGHT / 2 - z) * WIDTH / PIXELS)
            )
    return output


def geometry() -> Record:
    return make_layout(FIELDS, {"base": BASE_WORLD, "twin": TWIN_WORLD}, draw, answer)

"""Vertical paths through finite openings share a fixed column frame."""

from spatial_benchmark.dataset.authoring.service_scene import (
    PALETTE,
    BASE,
    TIMBER,
    Space,
    make_layout,
    point,
)
from spatial_benchmark.dataset.authoring.spec import Record

FIELDS = tuple(f"{a}{k}" for a in "ABCD" for k in "stmb") + tuple(
    f"{a}Width" for a in "ABCD"
)
BASE_WORLD = dict(
    zip(
        FIELDS,
        (0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 49, 49, 16, 49),
        strict=True,
    )
)
TWIN_WORLD = {**BASE_WORLD, "Bm": 0}
CONTROLS = {
    "centered_lower_cutout": (TWIN_WORLD, "ABD"),
    "wider_upper_cutout": ({**BASE_WORLD, "CWidth": 49}, "ACD"),
    "offset_release": ({**BASE_WORLD, "As": 1}, "D"),
    "offset_bin": ({**BASE_WORLD, "Db": 1}, "A"),
}
LEVELS = (5.90, 4.28, 2.66, 1.04)
PUCK_RADIUS_CM = 32
HALF_OPEN_CM = 49
NARROW_OPEN_CM = 16


def answer(w: dict[str, int]) -> str:
    return "".join(
        a
        for a in "ABCD"
        if all(
            abs(w[f"{a}s"] - w[f"{a}{k}"]) * 100 + PUCK_RADIUS_CM
            < (w[f"{a}Width"] if k == "t" else HALF_OPEN_CM)
            for k in "tmb"
        )
    )


def deck(
    s: Space,
    x: float,
    y: float,
    z: float,
    offset: float,
    half_open: float,
    color: tuple[int, int, int],
    measure_width: bool,
) -> None:
    rim_left = x - 1.80
    rim_right = x + 1.80
    center = x + offset
    for left, right in (
        (rim_left, center - half_open),
        (center + half_open, rim_right),
    ):
        s.floor(((left + right) / 2, y), (right - left, 1.35), z, color)
    for side in (-1, 1):
        s.floor((x, y + side * 0.86), (3.60, 0.35), z - 0.006, color)
        s.box(
            (center + side * (half_open + 0.054), y, z + 0.025),
            (0.11, 0.81, 0.049),
            TIMBER,
            "Lipped aperture",
        )
    s.mark(f"cut{x:.1f}_{z:.1f}", (center, y + 0.69, z + 0.02), PALETTE[1], 0.107)
    if measure_width:
        for label, side in (("left", -1), ("right", 1)):
            s.mark(
                f"{label}{x:.1f}",
                (center + side * half_open, y - 0.85, z + 0.02),
                PALETTE[2],
                0.092,
            )


def draw(w: dict[str, int]) -> Space:
    s = Space(lighting=(0.47, 155.0))
    s.floor((0.0, -0.0), (24.0, 13.0), 0.0, (137, 144, 135))
    for i, a in enumerate("ABCD"):
        x = 4.20 * (i - 1.5)
        for k, z in zip("stmb", LEVELS, strict=True):
            offset = w[f"{a}{k}"]
            color = (175, 166, 137) if k in "stm" else (128, 144, 140)
            half_open = (w[f"{a}Width"] if k == "t" else HALF_OPEN_CM) / 100
            deck(s, x, 0.0, z, offset, half_open, color, k == "t")
            if k == "b":
                s.box(
                    (x + offset, 0.0, z - 0.29),
                    (1.19, 1.22, 0.22),
                    PALETTE[i],
                    "Bin receptacle",
                )
                for side in (-1, 1):
                    s.box(
                        (x + offset + side * 0.62, 0.0, z - 0.19),
                        (0.10, 1.29, 0.34),
                        PALETTE[i],
                        "Bin side",
                    )
            if k in "sb":
                s.box(
                    (x + 0.66, -0.84, z + 0.031),
                    (0.58, 0.31, 0.055),
                    PALETTE[i],
                    "Matching slot label fixture",
                )
                s.label(a, (x + 0.66, -0.84, z + 0.062), 0.33, color=PALETTE[6])
            s.clutter((x + 1.43, 0.28, z + 0.18), size=(0.41, 0.35, 0.36))
    for x in (-8.65, 8.65):
        for y in (-1.61, 1.61):
            s.beam(
                (x, y, 0.0), (x, y, 6.8), 0.24, BASE, "Continuous registration column"
            )
    for z in LEVELS:
        s.beam((-8.61, 1.61, z), (8.61, 1.61, z), 0.18, BASE, "Back shelf structure")
        for x in (-8.65, 8.65):
            s.box(
                (x, 1.61, z + 0.091),
                (0.45, 0.43, 0.15),
                BASE,
                "One-notch structural key",
            )
            s.box(
                (x + 0.18, 1.54, z + 0.175),
                (0.20, 0.19, 0.055),
                PALETTE[6],
                "Square witness key notch",
            )
            s.mark(
                f"datum{x:.2f}_{z:.1f}", (x - 0.067, 1.61, z + 0.181), PALETTE[0], 0.13
            )
        s.label(
            ("RELEASE", "UPPER", "LOWER", "BINS")[LEVELS.index(z)],
            (-7.48, -0.77, z + 0.055),
            0.21,
        )
    puck_x, puck_y = -8.0, -0.18
    s.cylinder(
        (puck_x, puck_y, LEVELS[0] + 0.06),
        PUCK_RADIUS_CM / 100,
        0.12,
        PALETTE[1],
        "Brass puck",
    )
    for label, side in (("left", -1), ("right", 1)):
        s.mark(
            f"puck-{label}",
            (puck_x + side * PUCK_RADIUS_CM / 100, puck_y, LEVELS[0] + 0.124),
            PALETTE[2],
            0.084,
        )
    s.label("PUCK", (-7.95, -0.60, LEVELS[0] + 0.014), 0.20)
    s.floor((0.0, 4.8), (7.4, 2.2), 0.29, TIMBER)
    for x in (-1.19, 0.32, 1.42):
        s.box((x, 4.8, 0.49), (0.50, 1.55, 0.40), BASE, "Spare shelf lap")
    for y in (4.16, 5.44):
        s.box((0.10, y, 0.49), (3.2, 0.25, 0.40), BASE, "Spare shelf surround")
    for off in (-0.75, 0.75):
        s.cylinder((off, 4.8, 0.74), 0.11, 0.09, PALETTE[6], "Two-head fitting")
    for z in LEVELS:
        s.shot(
            (0.0, 0.35, z + 0.85),
            (0.0, 0.35, z),
            19.8,
            *(f"cut{4.2 * (i - 1.5):.1f}_{z:.1f}" for i in range(4)),
            f"datum{-8.65:.2f}_{z:.1f}",
            f"datum{8.65:.2f}_{z:.1f}",
            *(
                f"{label}{4.2 * (i - 1.5):.1f}"
                for i in range(4)
                for label in ("left", "right")
                if z == LEVELS[1]
            ),
            *(("puck-left", "puck-right") if z == LEVELS[0] else ()),
        )
    s.shot((-0.3, 3.66, 7.0), (0.0, 4.8, 0.35), 7.7)
    return s


def datum(shot: Record, z: float) -> tuple[float, float]:
    left, right = (point(shot, f"datum{x:.2f}_{z:.1f}")[0] for x in (-8.65, 8.65))
    return left, right


def half_span_cm(
    shot: Record, left: str, right: str, datum_span: float
) -> tuple[float, float]:
    """Bound a measured half-span when each rim and datum pick can move four pixels."""
    span = point(shot, right)[0] - point(shot, left)[0]
    span_error = 8
    return (
        865 * max(0, span - span_error) / (datum_span + span_error),
        865 * (span + span_error) / (datum_span - span_error),
    )


def decode(e: Record) -> dict[str, int]:
    out = {}
    left, right = datum(e["1"], LEVELS[0])
    puck_low, puck_high = half_span_cm(e["1"], "puck-left", "puck-right", right - left)
    if not PUCK_RADIUS_CM - 14 < puck_low <= puck_high < PUCK_RADIUS_CM + 14:
        raise ValueError("The puck radius is outside its calibrated size interval.")

    for j, (k, z) in enumerate(zip("stmb", LEVELS, strict=True), 1):
        shot = e[str(j)]
        left, right = datum(shot, z)
        for i, a in enumerate("ABCD"):
            x = 4.2 * (i - 1.5)
            p = point(shot, f"cut{x:.1f}_{z:.1f}")[0]
            actual = 17.30 * (p - (left + right) / 2) / (right - left)
            offset = actual - x
            if abs(offset - round(offset)) > 0.25:
                raise ValueError("The measured aperture is outside its lateral cell.")
            out[f"{a}{k}"] = round(offset)
            if k == "t":
                hole_low, hole_high = half_span_cm(
                    shot, f"left{x:.1f}", f"right{x:.1f}", right - left
                )
                if hole_high < puck_low:
                    out[f"{a}Width"] = NARROW_OPEN_CM
                elif hole_low > puck_high:
                    out[f"{a}Width"] = HALF_OPEN_CM
                else:
                    raise ValueError(
                        "The photographed aperture width straddles the size boundary."
                    )
    return out


def geometry() -> Record:
    return make_layout(FIELDS, {"base": BASE_WORLD, "twin": TWIN_WORLD}, draw, answer)

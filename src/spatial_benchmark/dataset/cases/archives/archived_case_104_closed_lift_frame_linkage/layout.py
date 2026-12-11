"""World geometry and registered source observations for closed lifting frame and hanging loops."""

from spatial_benchmark.dataset.authoring.service_scene import (
    BASE,
    PALETTE,
    STONE,
    TIMBER,
    Space,
    make_layout,
    point,
)
from spatial_benchmark.dataset.authoring.spec import Record

FIELDS = ("frame", "Bb", "Be", "Cb", "Ce", "Db", "De", "Ab", "Ae")
BASE_WORLD = dict(zip(FIELDS, (0, 0, 4, 3, 8, 3, 4, 8, 11), strict=True))
TWIN_WORLD = BASE_WORLD | {"frame": 1}
CONTROLS = {
    "alternate_selected_carrier": (TWIN_WORLD, "AC"),
    "two_piercings_enter_selected_disk": (BASE_WORLD | {"Db": 1}, "BCD"),
}
SCALE = 0.64
X = {"A": 4.9, "B": -4.9, "C": -1.63, "D": 1.63}


def answer(state: dict[str, int]) -> str:
    bounds = (5, 10) if state["frame"] else (2, 7)
    return "".join(
        c
        for c in "ABCD"
        if sum(bounds[0] < state[c + k] < bounds[1] for k in ("b", "e")) == 1
    )


def draw(state: dict[str, int]) -> Space:
    s = Space()
    s.floor((0, 3.0), (18.5, 12.4), z=-0.07)
    for index, (lo, hi, z) in enumerate(((2, 7, 1.8), (5, 10, 3.0))):
        left_edge, right_edge = lo * SCALE, hi * SCALE
        for a, b in (
            ((-6.1, left_edge, z), (6.1, left_edge, z)),
            ((6.1, left_edge, z), (6.1, right_edge, z)),
            ((6.1, right_edge, z), (-6.1, right_edge, z)),
            ((-6.1, right_edge, z), (-6.1, left_edge, z)),
        ):
            s.beam(
                a,
                b,
                0.12,
                PALETTE[1] if index == 0 else TIMBER,
                "Closed rectangular brass frame",
            )
        s.box(
            (6.65, (left_edge + right_edge) / 2, z),
            (0.96, 0.28, 0.31),
            TIMBER,
            "Bolted frame eye",
        )
        s.beam(
            (6.74, (left_edge + right_edge) / 2, z),
            (7.39, (left_edge + right_edge) / 2, 4.04),
            0.11,
            BASE,
            "Concealed hanger bracket",
        )
        s.box(
            (6.62, (left_edge + right_edge) / 2, 4.36),
            (0.28, 0.41, 0.39),
            TIMBER,
            "Raised bracket identity plate",
        )
        s.beam(
            (6.62, (left_edge + right_edge) / 2, 4.28),
            (7.39, (left_edge + right_edge) / 2, 4.04),
            0.13,
            TIMBER,
            "Pin label plate mounting arm",
        )
        s.mark(
            f"pin{index}", (6.62, (left_edge + right_edge) / 2, 4.58), PALETTE[1], 0.12
        )
        s.mark(f"frame{index}lo", (-5.68, left_edge, z + 0.08), PALETTE[index], 0.109)
        s.mark(f"frame{index}hi", (-5.68, right_edge, z + 0.08), PALETTE[index], 0.109)
    for index, k in enumerate("BCDA"):
        x = X[k]
        lo = state[k + "b"] * SCALE
        hi = state[k + "e"] * SCALE
        # The loop is closed and extends across both frame elevations.
        bottom, top = 0.54, 3.7
        shade = PALETTE[(index + 2) % len(PALETTE)]
        for a, b in (
            ((x, lo, bottom), (x, lo, top)),
            ((x, lo, top), (x, hi, top)),
            ((x, hi, top), (x, hi, bottom)),
            ((x, hi, bottom), (x, lo, bottom)),
        ):
            s.beam(a, b, 0.085, shade, "Closed hanging rectangular loop")
        s.mark(k + "b", (x, lo, top + 0.064), shade, 0.086)
        s.mark(k + "e", (x, hi, top + 0.064), shade, 0.086)
        s.box(
            (x, (lo + hi) / 2, 3.78),
            (0.62, 0.48, 0.17),
            PALETTE[6],
            "Loop letter plate",
        )
        s.label(k, (x, (lo + hi) / 2, 3.87), 0.49)
    active = (5 + 10) * SCALE / 2 if state["frame"] else (2 + 7) * SCALE / 2
    s.box((8.58, 4.06, 4.90), (0.48, 4.26, 0.37), STONE, "Pulley housing")
    s.beam(
        (8.39, active, 4.74), (7.42, active, 4.08), 0.19, PALETTE[0], "Loaded hook nose"
    )
    s.mark("loaded", (7.52, active, 5.18), PALETTE[0], 0.118)
    s.mark("scale0", (-7.03, 0.0, 0.08), PALETTE[2])
    s.mark("scale1", (-7.03, 6.4, 0.08), PALETTE[3])
    s.box((0.9, 8.50, 0.87), (4.61, 1.23, 0.29), TIMBER, "Loop accessory shelf")
    for x in (0.1, 1.0, 1.9):
        s.cylinder((x, 8.52, 1.07), 0.29, 0.12, PALETTE[1], "Loose frame collar")
    for x, y in ((-7.5, 7.81), (7.6, 7.62), (-6.8, -1.1), (2.0, -1.1)):
        s.clutter((x, y, 0.38))
    measure = tuple(k + e for k in "ABCD" for e in ("b", "e"))
    s.shot((-0.78, 3.6, 19.0), (-0.78, 3.6, 0.0), 15.0, "scale0", "scale1", *measure)
    s.shot((12.60, 4.10, 9.8), (7.67, 4.10, 4.12), 5.3, "pin0", "pin1", "loaded")
    s.shot((0.92, 10.82, 4.31), (0.92, 8.50, 0.85), 5.66)
    return s


def geometry() -> Record:
    return make_layout(FIELDS, {"base": BASE_WORLD, "twin": TWIN_WORLD}, draw, answer)


def decode(evidence: Record) -> dict[str, int]:
    plan, pin = evidence["1"], evidence["2"]
    # In the oblique seat image y is predominantly horizontal.
    a, b, p = (point(pin, name)[0] for name in ("pin0", "pin1", "loaded"))
    if abs(abs(a - p) - abs(b - p)) < 110:
        raise ValueError(f"Unresolved loaded bracket: {(a, b, p)}")
    zero, ref = (point(plan, key)[1] for key in ("scale0", "scale1"))
    values = {"frame": int(abs(b - p) < abs(a - p))}
    for name in FIELDS[1:]:
        raw = 10 * (point(plan, name)[1] - zero) / (ref - zero)
        if abs(raw - round(raw)) > 0.25:
            raise ValueError(f"Unclear loop leg register for {name}: {raw}")
        values[name] = round(raw)
    return values

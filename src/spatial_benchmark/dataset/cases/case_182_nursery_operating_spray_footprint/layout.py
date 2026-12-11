"""World geometry and registered source observations for nursery spray footprint and keyed shelf."""

from spatial_benchmark.dataset.authoring.service_scene import (
    BASE,
    PALETTE,
    TIMBER,
    Space,
    make_layout,
    point,
)
from spatial_benchmark.dataset.authoring.spec import Record

FIELDS = ("origin",)
BASE_WORLD = {"origin": 0}
TWIN_WORLD = {"origin": 7}
CONTROLS = {"use_unconnected_shelf": (TWIN_WORLD, "BD")}
TRAYS = {
    "A": ((-4, 0), (3, 6)),
    "B": ((2, 8), (4, 8)),
    "C": ((-1, 2), (10, 16)),
    "D": ((8, 12), (8, 13)),
}
U = 0.53


def answer(state: dict[str, int]) -> str:
    return "".join(
        k
        for k, ((a, b), (c, d)) in TRAYS.items()
        if -6 + state["origin"] < a <= b < 6 + state["origin"] and 2 < c <= d < 14
    )


def draw(state: dict[str, int]) -> Space:
    s = Space()
    s.floor((3.9, 3.0), (24.1, 19.4))
    for x, y, key in ((0.0, 0.0, "left"), (7 * U, 0.0, "right")):
        s.box((x, y, 0.18), (0.98, 0.84, 0.34), BASE, "Identical socket base")
        s.cylinder((x, y, 0.75), 0.19, 1.14, PALETTE[1], "Shelf connector")
        s.box((x, y, 1.35), (0.61, 0.56, 0.22), TIMBER, "Riser and empty nozzle seat")
        s.mark(key, (x, -2.16, 0.42), PALETTE[1], 0.100, face="front")
        s.box((x, -0.35, 0.46), (0.66, 0.60, 0.71), BASE, "Socket privacy cover")
        for j in range(7):
            s.box(
                (x + (j - 3) * 0.08, 0.0, 0.40),
                (0.035, 0.71, 0.036),
                PALETTE[j % 2],
                "Matching floor origin stripes",
            )
    s.box(
        (1.855, -1.16, 1.54),
        (4.94, 1.72, 0.16),
        BASE,
        "Opaque rain cover over both pipe unions",
    )
    x = state["origin"] * U
    s.beam(
        (x, -0.55, 1.18),
        (x, -1.63, 1.18),
        0.22,
        PALETTE[0],
        "Pipe visibly connected under sole operating shelf",
    )
    s.mark("live", (x, -1.77, 1.18), PALETTE[0], 0.127, face="front")
    for i, (k, ((a, b), (c, d))) in enumerate(TRAYS.items()):
        x, y = (a + b) / 2 * U, (c + d) / 2 * U
        s.box(
            (x, y, 0.15),
            ((b - a) * U, (d - c) * U, 0.27),
            PALETTE[i],
            "Planting tray footprint",
        )
        for off in (-1, 1):
            s.box(
                (x + off * (b - a) * U * 0.46, y, 0.315),
                (0.068, (d - c) * U, 0.13),
                TIMBER,
                "Tray lip",
            )
        s.box((x, y, 0.319), (0.60, 0.60, 0.07), PALETTE[6], "Tray letter")
        s.label(k, (x, y, 0.36), 0.59)
    ox, oy = -8.0, 1.24
    s.floor((ox, oy + 4.0), (7.7, 8.45), z=0.043, color=(176, 175, 153))
    for a, b in (
        ((-6, 2), (6, 2)),
        ((6, 2), (6, 14)),
        ((6, 14), (-6, 14)),
        ((-6, 14), (-6, 2)),
    ):
        s.beam(
            (ox + a[0] * U, oy + a[1] * U, 0.078),
            (ox + b[0] * U, oy + b[1] * U, 0.078),
            0.077,
            PALETTE[6],
            "Measured chalk spray boundary",
        )
    s.cylinder((ox, oy, 0.10), 0.23, 0.17, TIMBER, "Floor transfer origin")
    for step in range(14):
        s.box(
            (ox + (step - 6) * U, oy, 0.084),
            (0.035, 0.31, 0.025),
            BASE,
            "Datum rail tick",
        )
        s.box((ox, oy + step * U, 0.084), (0.24, 0.035, 0.025), BASE, "Depth tick")
    for off in range(-7, 14):
        s.box((off * U, 0.0, 0.032), (0.035, 0.23, 0.055), BASE, "Shared x pitch rail")
    for off in range(17):
        s.box((0.0, off * U, 0.032), (0.21, 0.035, 0.055), BASE, "Shared y pitch rail")
    s.box((5.5, -4.8, 0.63), (4.67, 1.1, 0.27), TIMBER, "Packing bench")
    s.beam(
        (4.3, -4.82, 0.78),
        (6.7, -4.82, 0.78),
        0.17,
        PALETTE[1],
        "Unfitted capped nozzle",
    )
    s.cylinder((5.3, -4.80, 1.0), 0.23, 0.29, BASE, "Transport plug")
    for x, y in ((4.2, 6.0), (-5.0, -3.0), (7.6, -1.9), (6.6, 8.6)):
        s.clutter((x, y, 0.33), color=PALETTE[2])
    s.shot((ox, oy + 4.08, 15.0), (ox, oy + 4.08, 0.0), 14.2)
    s.shot((2.02, 4.21, 21.0), (2.02, 4.21, 0.0), 15.4)
    s.shot((1.80, -9.13, 3.0), (1.80, -0.68, 1.01), 9.1, "left", "right", "live")
    s.shot((5.58, -7.18, 4.80), (5.58, -4.83, 0.65), 5.4)
    return s


def geometry() -> Record:
    return make_layout(FIELDS, {"base": BASE_WORLD, "twin": TWIN_WORLD}, draw, answer)


def decode(evidence: Record) -> dict[str, int]:
    left, right, live = (
        point(evidence["3"], key)[0] for key in ("left", "right", "live")
    )
    if abs(abs(left - live) - abs(right - live)) < 250:
        raise ValueError(f"Indeterminate operating socket: {(left, right, live)}")
    return {"origin": 0 if abs(left - live) < abs(right - live) else 7}

"""Actual stair contacts determine two-flight reachability."""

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

FIELDS = tuple(f"{a}{b}" for a in "ABCD" for b in ("start", "meet", "roof"))
BASE_WORLD = dict(zip(FIELDS, (1, 1, 1, 1, 1, 1, 0, 1, 1, 1, 0, 1), strict=True))
TWIN_WORLD = {**BASE_WORLD, "Bmeet": 0}
CONTROLS = {
    "raised_second_landing": (TWIN_WORLD, "A"),
    "join_start": ({**BASE_WORLD, "Cstart": 1}, "ABC"),
    "no_exit_b": ({**BASE_WORLD, "Broof": 0}, "A"),
}


def answer(w: dict[str, int]) -> str:
    return "".join(
        a for a in "ABCD" if all(w[f"{a}{b}"] for b in ("start", "meet", "roof"))
    )


def flight(
    s: Space, x: float, y0: float, y1: float, z0: float, z1: float, striped: bool
) -> None:
    count = 7
    for k in range(count):
        y = y0 + (y1 - y0) * (k + 0.5) / count
        z = z0 + (z1 - z0) * (k + 1) / count
        color = (
            PALETTE[6] if striped and k % 2 else (100, 132, 143) if striped else STONE
        )
        s.box(
            (x, y, z - 0.11),
            (1.09, (y1 - y0) / count + 0.017, 0.22),
            color,
            "Solid stair tread",
        )
    for dx in (-0.58, 0.58):
        s.beam(
            (x + dx, y0, z0 + 0.37), (x + dx, y1, z1 + 0.37), 0.05, BASE, "Stair rail"
        )


def draw(w: dict[str, int]) -> Space:
    s = Space()
    s.floor((0.0, 0.2), (23.0, 14), -0.34, (123, 139, 141))
    s.floor((0.0, -5.5), (18.4, 2.28), 0.225, PALETTE[0])
    for i, a in enumerate("ABCD"):
        x = 4.65 * (i - 1.5)
        begin = 0.24 if w[f"{a}start"] else 1.0
        arrive = 2.05 + 0.18 * (i % 2)
        depart = arrive if w[f"{a}meet"] else arrive + 0.82
        roof = 3.86 + 0.1 * i
        s.floor(
            (x, -4.32),
            (1.55, 0.90),
            begin,
            PALETTE[0] if w[f"{a}start"] else PALETTE[5],
        )
        flight(s, x, -4.07, -1.07, begin, arrive, True)
        s.floor((x, -0.52), (1.35, 1.14), arrive, (170, 151, 111))
        s.floor((x, 0.56), (1.35, 1.14), depart - 0.004, (172, 159, 131))
        flight(s, x, 1.06, 4.1, depart, roof, False)
        s.floor(
            (x, 4.64), (1.55, 1.09), roof if w[f"{a}roof"] else roof + 0.70, PALETTE[i]
        )
        s.label(a, (x, 4.73, roof + 0.025), 0.55, color=PALETTE[6])
        s.mark(f"{a}start0", (x - 0.3, -4.83, 0.29), PALETTE[i], 0.137)
        s.mark(f"{a}start1", (x + 0.3, -4.55, begin + 0.05), PALETTE[i], 0.137)
        s.mark(f"{a}end0", (x - 0.3, -0.23, arrive + 0.054), PALETTE[i], 0.137)
        s.mark(f"{a}end1", (x + 0.3, 0.22, depart + 0.05), PALETTE[i], 0.137)
        s.mark(f"{a}roof0", (x - 0.28, 4.045, roof + 0.045), PALETTE[i], 0.13)
        final_roof = roof if w[f"{a}roof"] else roof + 0.70
        s.mark(f"{a}roof1", (x + 0.28, 4.37, final_roof + 0.049), PALETTE[i], 0.13)
        for y, z in ((-0.52, arrive), (0.56, depart), (4.82, roof)):
            s.beam(
                (x - 0.58, y, 0.0),
                (x - 0.58, y, z - 0.1),
                0.09,
                TIMBER,
                "Intermediate support post",
            )
            s.beam(
                (x + 0.58, y, 0.0),
                (x + 0.58, y, z - 0.1),
                0.09,
                TIMBER,
                "Intermediate support post",
            )
        s.clutter((x - 1.03, -5.55, 0.52), size=(0.4, 0.44, 0.56))
        s.clutter((x + 0.98, 4.85, 0.30), color=BASE, size=(0.54, 0.43, 0.60))
    s.shot(
        (0.0, -13.0, 17.0),
        (0.0, -4.65, 0.38),
        17.6,
        *(f"{a}start{k}" for a in "ABCD" for k in (0, 1)),
        height_pixels=380,
    )
    s.shot(
        (0.0, -17.0, 13.0),
        (0.0, 0.0, 2.18),
        17.6,
        *(f"{a}end{k}" for a in "ABCD" for k in (0, 1)),
        height_pixels=235,
    )
    s.shot(
        (0.0, 1.44, 21.0),
        (0.0, 4.55, 3.4),
        17.6,
        *(f"{a}roof{k}" for a in "ABCD" for k in (0, 1)),
        height_pixels=360,
    )
    s.shot((2.60, -5.9, 3.90), (2.21, -0.1, 2.05), 4.6)
    return s


def decode(e: Record) -> dict[str, int]:
    returns = {}
    for a in "ABCD":
        arrival = point(e["1"], f"{a}start0")[1] - point(e["1"], f"{a}start1")[1]
        bridge = point(e["2"], f"{a}end0")[1] - point(e["2"], f"{a}end1")[1]
        finish = point(e["3"], f"{a}roof0")[1] - point(e["3"], f"{a}roof1")[1]
        returns.update(
            {
                f"{a}start": int(arrival < 28),
                f"{a}meet": int(bridge < 42),
                f"{a}roof": int(finish < 35),
            }
        )
    return returns


def geometry() -> Record:
    return make_layout(FIELDS, {"base": BASE_WORLD, "twin": TWIN_WORLD}, draw, answer)

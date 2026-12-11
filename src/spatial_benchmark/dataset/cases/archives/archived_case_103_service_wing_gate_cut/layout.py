"""World geometry and registered source observations for service wing gate cut."""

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

FIELDS = ("through",)
BASE_WORLD = {"through": 1}
TWIN_WORLD = {"through": 0}
CONTROLS = {"miss_parallel_walk": (TWIN_WORLD, "CD")}
J, K, L = 1, 2, 3
GATES = {"A": (J, 4), "B": (J, K), "C": (J, L), "D": (L, 5)}


def answer(state: dict[str, int]) -> str:
    edges = {(0, J), *GATES.values()}
    if state["through"]:
        edges.add((K, L))
    allowed = []
    for gate, edge in GATES.items():
        reached = {0}
        for _ in range(6):
            reached |= {v for u, v in edges - {edge} if u in reached}
        if 4 in reached and 5 not in reached:
            allowed.append(gate)
    return "".join(allowed)


def passage(
    s: Space,
    a: tuple[float, float],
    b: tuple[float, float],
    hue: tuple[int, int, int],
    name: str,
    *,
    rise: float = 0.0,
) -> None:
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = (dx * dx + dy * dy) ** 0.5
    unit = dx / n, dy / n
    across = -unit[1], unit[0]
    s.beam((*a, rise), (*b, rise), 1.10, hue, name)
    for u in (0.43, 0.78):
        x, y = a[0] + u * dx, a[1] + u * dy
        nose = (x + 0.38 * unit[0], y + 0.38 * unit[1], 0.57)
        for h in (-1, 1):
            s.beam(
                (x + h * 0.20 * across[0], y + h * 0.20 * across[1], 0.57),
                nose,
                0.055,
                PALETTE[6],
                "Directional floor arrow",
            )


def gate(
    s: Space, place: tuple[float, float], letter: str, walk_dir: tuple[float, float]
) -> None:
    x, y = place
    dx, dy = walk_dir
    for i in (-1, 1):
        s.cylinder(
            (x - i * dy * 0.66, y + i * dx * 0.66, 0.97), 0.09, 0.82, INK, "Gate post"
        )
    s.beam(
        (x - dy * 0.62, y + dx * 0.62, 1.23),
        (x + dy * 0.62, y - dx * 0.62, 1.23),
        0.12,
        TIMBER,
        "Swing gate",
    )
    s.box((x, y, 1.31), (0.62, 0.57, 0.14), PALETTE[6], "Gate letter plate")
    s.label(letter, (x, y, 1.39), 0.45)


def draw(state: dict[str, int]) -> Space:
    s = Space()
    s.floor((0.0, 0.0), (21.0, 18.0), z=-0.57)
    j, k, ell = (-3.4, -2.7), (-3.4, 2.7), (4.1, 2.7)
    for i, (a, b, shade, name) in enumerate(
        (
            ((-3.4, -7.7), j, PALETTE[0], "Mat entrance"),
            (j, (-8.5, -2.7), PALETTE[0], "Clean passage"),
            (j, k, PALETTE[2], "Ribbed bypass"),
            (j, ell, PALETTE[1], "Direct passage"),
            (ell, (9.1, 2.7), PALETTE[3], "Storage passage"),
            ((0.4, 2.7), ell, PALETTE[2], "Far bypass deck"),
        )
    ):
        passage(s, a, b, shade, name, rise=0.005 * i)
    end = 0.40 if state["through"] else -1.50
    passage(s, k, (end, 2.7), PALETTE[2], "Near bypass deck", rise=0.025)
    for y in (2.18, 3.22):
        s.beam(
            (-3.40, y, 0.96),
            (end, y, 0.96),
            0.065,
            PALETTE[2],
            "Near continuous handrail",
        )
        s.beam(
            (0.40, y, 0.96),
            (4.10, y, 0.96),
            0.065,
            PALETTE[2],
            "Far continuous handrail",
        )
    for p, tag, d in (
        ((-6.2, -2.7), "A", (-1.0, 0.0)),
        ((-3.4, -0.35), "B", (0.0, 1.0)),
        ((0.2, -0.1), "C", (0.81, 0.59)),
        ((6.9, 2.7), "D", (1.0, 0.0)),
    ):
        gate(s, p, tag, d)
    for d in range(5):
        s.box(
            (-3.4, -7.3 + 0.14 * d, 0.57),
            (1.10, 0.10, 0.035),
            PALETTE[d % 2],
            "Striped doormat",
        )
    for x, y, title in ((-8.4, -1.55, "CLEAN ROOM"), (8.3, 3.89, "STORAGE")):
        s.box((x, y, 0.54), (2.7, 0.66, 0.12), PALETTE[6], "Room name plate")
        s.label(title, (x, y, 0.62), 0.30)
    s.mark("near", (end - 0.09, 2.7, 0.59), PALETTE[6], 0.115)
    s.mark("far", (0.49, 2.7, 0.59), PALETTE[1], 0.115)
    s.floor((-6.9, 5.5), (5.6, 2.9), z=0.52, color=BASE)
    s.box((-7.1, 5.5, 1.05), (3.1, 0.33, 1.05), STONE, "Detached cleaning rail")
    s.label("WASH", (-7.2, 6.2, 0.56), 0.39, color=PALETTE[6])
    for x, y in ((-8.2, -5.8), (6.5, -5.0), (-4.2, 7.1), (8.2, 5.7), (7.5, 6.0)):
        s.clutter((x, y, -0.20), size=(0.73, 0.61, 0.70))
    s.shot((-2.9, -4.5, 23.0), (-2.9, -4.5, 0.0), 15.0)
    s.shot((5.9, 2.7, 21.0), (5.9, 2.7, 0.0), 9.2)
    s.shot((-1.4, -1.0, 15.0), (-1.4, 2.5, 0.40), 11.8, "near", "far")
    s.shot((-7.2, 8.3, 7.0), (-7.2, 5.5, 0.6), 6.8)
    return s


def geometry() -> Record:
    return make_layout(FIELDS, {"base": BASE_WORLD, "twin": TWIN_WORLD}, draw, answer)


def decode(evidence: Record) -> dict[str, int]:
    near, far = (point(evidence["3"], name)[0] for name in ("near", "far"))
    separation = abs(near - far)
    if not (separation < 35 or separation > 130):
        raise ValueError(f"Unresolved handrail continuation: {separation:.1f} px")
    return {"through": int(separation < 35)}

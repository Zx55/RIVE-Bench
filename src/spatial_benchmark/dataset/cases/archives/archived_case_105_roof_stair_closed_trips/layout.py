"""World geometry and registered source observations for roof stairs and no-repeat round trips."""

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

FIELDS = ("landing",)
BASE_WORLD = {"landing": 0}
TWIN_WORLD = {"landing": 1}
CONTROLS = {"inferred_shared_landing": (TWIN_WORLD, "ABCD")}
LINKS = ((0, 1), (1, 2), (0, 2), (2, 3), (3, 4), (2, 4), (0, 5), (5, 6), (6, 7), (5, 7))
MARKED = {"A": 6, "B": 7, "C": 1, "D": 3}


def answer(state: dict[str, int]) -> str:
    def walk(node: int, seen: set[int], links: tuple[tuple[int, int], ...]) -> set[int]:
        out = set(seen) if node == 0 else set()
        for i, e in enumerate(links):
            if node in e:
                v = e[1 - e.index(node)]
                out |= walk(v, seen | {v}, links[:i] + links[i + 1 :])
        return out

    links = (*LINKS, (2, 7)) if state["landing"] else LINKS
    seen = walk(0, {0}, links)
    return "".join(k for k, v in MARKED.items() if v in seen)


def stairs(
    s: Space,
    a: tuple[float, float, float],
    b: tuple[float, float, float],
    color: tuple[int, int, int],
) -> None:
    from math import hypot

    dx, dy = b[0] - a[0], b[1] - a[1]
    norm = hypot(dx, dy)
    ux, uy = dx / norm, dy / norm
    for i in range(10):
        t = i / 10
        p = (a[0] + dx * t, a[1] + dy * t, a[2] + (b[2] - a[2]) * (i + 1) / 10)
        q = (p[0] + dx * 0.1001, p[1] + dy * 0.1001, p[2])
        s.beam(p, q, 0.53, color if i % 2 else STONE, "Non-slip stair tread")
    for sign in (-1, 1):
        x, y = -uy * 0.44 * sign, ux * 0.44 * sign
        s.beam(
            (a[0] + x, a[1] + y, a[2] + 0.59),
            (b[0] + x, b[1] + y, b[2] + 0.59),
            0.06,
            color,
            "Continuous handrail",
        )


def draw(state: dict[str, int]) -> Space:
    s = Space()
    s.floor((0, 0), (22.0, 17.0), z=-0.38)
    points = (
        (-7.0, -3.8, 0.86),
        (-1.7, -6.0, 1.42),
        (-0.2, -2.3, 3.0),
        (5.0, -5.3, 2.18),
        (6.1, -0.42, 1.42),
        (-7.2, 2.62, 2.94),
        (-3.28, 5.8, 4.20),
        (-0.2, 0.33, 4.56),
    )
    colors = (BASE, PALETTE[0], BASE, PALETTE[1], BASE, TIMBER, PALETTE[2], PALETTE[3])
    for i, (x, y, z) in enumerate(points):
        s.box((x, y, z - 0.13), (1.43, 1.43, 0.27), colors[i], "Walkable landing")
        for shift in (-0.54, 0.54):
            s.box(
                (x + shift, y, z / 2 - 0.19),
                (0.16, 0.19, z + 0.32),
                BASE,
                "Landing post",
            )
    for link_index, (u, v) in enumerate(LINKS):
        stairs(
            s,
            points[u],
            points[v],
            (PALETTE[0], PALETTE[2], PALETTE[1])[link_index // 4],
        )
    xa, ya, za = points[2]
    xb, yb, zb = points[7]
    if state["landing"]:
        stairs(s, (xa, ya + 0.57, za - 0.1), (xb, yb - 0.57, zb - 0.1), PALETTE[3])
    else:
        for x, y, z in ((xa, ya + 0.52, za), (xb, yb - 0.52, zb)):
            s.beam(
                (x - 0.48, y, z + 0.46),
                (x + 0.48, y, z + 0.46),
                0.12,
                PALETTE[3],
                "Retaining rail at blank landing edge",
            )
    # A high bridge-level baffle hides this local connection from the plan-like shots.
    s.box(
        (-0.20, -0.39, 6.21),
        (2.0, 3.54, 0.19),
        BASE,
        "Roof awning over the projected crossing",
    )
    for k, n in MARKED.items():
        x, y, z = points[n]
        dx, dy = (-1.43, 0.0) if k == "B" else (0.0, 0.91 if k == "A" else -0.86)
        s.beam(
            (x, y, z - 0.05),
            (x + dx, y + dy, z + 0.56),
            0.125,
            BASE,
            "Landing sign support",
        )
        s.box(
            (x + dx, y + dy, z + 0.59),
            (0.64, 0.60, 0.082),
            PALETTE[6],
            "Raised stop letter plate",
        )
        s.label(k, (x + dx, y + dy, z + 0.639), 0.55)
    x, y, z = points[0]
    s.box(
        (x - 0.46, y - 0.39, z + 0.10),
        (0.69, 0.71, 0.20),
        BASE,
        "Frame for striped roof mat",
    )
    for j in range(6):
        s.box(
            (x - 0.46, y - 0.39 + (j - 2.5) * 0.108, z + 0.208),
            (0.61, 0.091, 0.028),
            PALETTE[j % 2],
            "Striped roof start mat",
        )
    s.box((1.84, -2.38, 2.79), (0.58, 0.12, 2.25), BASE, "Side survey landing staff")
    s.mark(
        "stair_foot",
        (1.67, -2.56, 3.72 if state["landing"] else 2.33),
        PALETTE[1],
        0.12,
        face="front",
    )
    s.mark("stair_datum", (2.02, -2.56, 3.64), PALETTE[2], 0.12, face="front")
    s.floor((7.0, 4.50), (3.8, 2.67), z=1.09, color=TIMBER)
    s.beam((6.15, 4.40, 1.12), (6.15, 5.25, 3.3), 0.14, BASE, "Maintenance ladder rail")
    s.beam((7.21, 4.40, 1.12), (7.21, 5.25, 3.3), 0.14, BASE, "Maintenance ladder rail")
    for j in range(5):
        s.beam(
            (6.15, 4.44 + j * 0.16, 1.29 + j * 0.4),
            (7.21, 4.44 + j * 0.16, 1.29 + j * 0.4),
            0.06,
            BASE,
            "Ladder rung",
        )
    for x, y in ((-8.4, -6.3), (5.8, -6.8), (-8.6, 4.8), (8.7, 4.1)):
        s.clutter((x, y, -0.04), size=(0.55, 0.49, 0.65))
    s.shot((-1.7, -7.24, 24.0), (-1.7, -2.99, 1.25), 19.3)
    s.shot((-2.4, 1.42, 19.8), (-2.4, 1.46, 2.35), 17.7)
    s.shot((9.0, -7.6, 5.6), (-0.22, -0.71, 3.60), 7.9, "stair_foot", "stair_datum")
    s.shot((9.3, 4.3, 5.7), (6.8, 4.82, 1.95), 5.1)
    return s


def geometry() -> Record:
    return make_layout(FIELDS, {"base": BASE_WORLD, "twin": TWIN_WORLD}, draw, answer)


def decode(evidence: Record) -> dict[str, int]:
    foot, datum = (
        point(evidence["3"], name)[1] for name in ("stair_foot", "stair_datum")
    )
    delta = abs(foot - datum)
    if not (delta < 35 or delta > 130):
        raise ValueError(f"Indeterminate landing connection: {delta:.1f}px")
    return {"landing": int(delta < 35)}

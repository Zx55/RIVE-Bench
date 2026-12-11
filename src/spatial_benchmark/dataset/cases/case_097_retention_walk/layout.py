"""The retention court, sill samples and dry-span walkway above it."""

from collections.abc import Iterable

from spatial_benchmark.dataset.authoring.spec import Record

from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    BRASS,
    CREAM,
    INK,
    ORIGIN,
    PAINT,
    UNIT,
    Plate,
    layout,
)

CASE_ID = "retention_walk"
TITLE = "Retention-court walk"
QUESTION = (
    "When the pump holds the water at the black line, which lettered pads can you reach "
    "from the white start without using a submerged span? The numbered cutaways match "
    "the covered connections. Water fills basins connected to the inlet by sills below "
    "the held line. A span submerges when the basin with its colored inset fills. "
    "Select all that apply. One or more choices may be correct."
)
OPTIONS = {letter: f"Pad {letter}" for letter in "ABCD"}
QUERY = "walk_after_sill_threshold_flood"
GATES = ((0, 1), (0, 2), (1, 3), (1, 4), (2, 3), (2, 4))
WALK = ((0, 1, 2), (0, 2, 1), (1, 2, 3), (1, 3, 4), (2, 4, 3), (2, 5, 1), (1, 6, 2))
HEIGHTS = ("held", *(f"sill{i}" for i in range(1, 7)))
NODE_KEYS = (
    *(f"gate{i}_{side}" for i in range(1, 7) for side in ("from", "to")),
    *(f"walk{i}_{side}" for i in range(7) for side in ("from", "to", "basin")),
)
NAMES = HEIGHTS + NODE_KEYS
BASE = dict(
    zip(
        NAMES,
        (
            4,
            2,
            5,
            5,
            3,
            2,
            5,
            *(n for pair in GATES for n in pair),
            *(n for triple in WALK for n in triple),
        ),
        strict=True,
    )
)
TWIN = BASE | {"sill1": 5}
CONTROLS = {
    "east_bank": (BASE | {"sill4": 5}, "ABD"),
    "held_line": (BASE | {"held": 1}, "ABCD"),
}


def reached(start: int, edges: Iterable[tuple[int, int]]) -> set[int]:
    graph = list(edges)
    nodes = {start}
    for _ in range(7):
        nodes |= {b for a, b in graph if a in nodes} | {
            a for a, b in graph if b in nodes
        }
    return nodes


def answer(state: dict[str, int]) -> str:
    wet = reached(
        0,
        (edge for i, edge in enumerate(GATES, 1) if state[f"sill{i}"] < state["held"]),
    )
    dry = reached(0, ((a, b) for a, b, basin in WALK if basin not in wet))
    return "".join(letter for i, letter in enumerate("ABCD", 3) if i in dry)


def blueprints(state: dict[str, int]) -> list[Plate]:
    reservoir = Plate("Covered inlet basin model")
    coords = ((-6, 0), (-1.5, 2.8), (-1.5, -2.8), (5.4, 0), (-1.5, 0))
    for i, (a, b) in enumerate(GATES, 1):
        p, q = coords[a], coords[b]
        mid = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
        reservoir.strip(p, q, (133, 138, 148), width=0.54, z=0.22)
        reservoir.rect(mid, (0.74, 0.60), CREAM, depth=0.12, z=0.24)
        reservoir.label(mid, str(i), size=0.45)
        for k, endpoint in enumerate((a, b)):
            at = tuple(
                0.44 * c + 0.56 * m for c, m in zip(coords[endpoint], mid, strict=True)
            )
            reservoir.stud(f"gate{i}_end{k}", at, PAINT[endpoint], radius=0.10, z=0.35)
    reservoir.strip((-7.8, 0), (-5.2, 0), (32, 104, 151), width=0.50, z=0.18)
    for i, xy in enumerate(coords):
        reservoir.rect(xy, (1.4, 1.41), (69, 75, 74), depth=0.25, z=0.20)
        reservoir.rect(xy, (1.22, 1.23), (155, 146, 125), depth=0.08, z=0.255)
        stud = (xy[0] - 0.30, xy[1] - 0.25)
        reservoir.stud(f"basin{i}", stud, PAINT[i], radius=0.22, z=0.33)
        reservoir.label(
            (xy[0] + 0.19, xy[1] + 0.20), "IN" if i == 0 else f"{i}", size=0.42
        )
    reservoir.label((-6, -1.1), "Pump return", size=0.29)

    banks = []
    for first in (1, 4):
        plate = Plate("Indexed sill cutaways")
        for gate, x in zip(range(first, first + 3), (-4.8, 0.0, 4.8), strict=True):
            field = f"sill{gate}"
            value = state[field]
            scale = 0.88
            baseline = -2.8
            height = baseline + scale * value
            plate.rect((x, 0), (3.26, 6.4), (93, 99, 103))
            plate.rect((x, 0), (2.99, 6.15), (174, 173, 163), z=0.17)
            plate.rect(
                (x + 0.35, (height + 2.9) / 2),
                (1.61, 2.9 - height),
                (41, 51, 57),
                z=0.21,
            )
            plate.rect((x + 0.35, height - 0.08), (1.74, 0.16), BRASS, z=0.245)
            for tick in range(7):
                y = baseline + scale * tick
                plate.strip((x - 1.42, y), (x - 1.07, y), INK, width=0.035, z=0.252)
            low, high, probe = f"zero{gate}", f"six{gate}", f"lip{gate}"
            plate.stud(low, (x - 0.86, baseline), ORIGIN, z=0.33)
            plate.stud(high, (x - 0.86, baseline + 6 * scale), UNIT, z=0.38)
            plate.stud(
                probe, (x - 0.50, height), PAINT[(gate - 1) % len(PAINT)], z=0.33
            )
            plate.measuring(field, probe, low, high, axis="y", units=6, value=value)
            plate.label((x, -3.64), str(gate), size=0.53)
        banks.append(plate)

    foot = Plate("Dry span mock-up and basin inlays")
    coords = (
        (-6.7, 0),
        (-2.9, 1.35),
        (-2.9, -1.35),
        (3.3, 1.35),
        (3.3, -1.35),
        (5.4, -3.52),
        (5.4, 3.52),
    )
    for i, (a, b, basin) in enumerate(WALK):
        p, q = coords[a], coords[b]
        foot.strip(p, q, (133, 84, 49), width=0.52, z=0.20 + i * 0.001)
        for k, t in enumerate((0.18, 0.82)):
            end = tuple(c + t * (e - c) for c, e in zip(p, q, strict=True))
            foot.stud(f"walk{i}_end{k}", end, BRASS, radius=0.075, z=0.28)
        for j in range(1, 8):
            d = j / 8
            center = tuple(c + d * (e - c) for c, e in zip(p, q, strict=True))
            foot.rect(center, (0.16, 0.29), (160, 107, 62), z=0.231, depth=0.025)
        mid = tuple((c + e) / 2 for c, e in zip(p, q, strict=True))
        foot.stud(f"walk{i}", mid, PAINT[basin], radius=0.17)
    for i, xy in enumerate(coords):
        foot.disk(xy, 0.41, CREAM if i != 0 else (250, 249, 242), z=0.20)
        foot.stud(f"junction{i}", (xy[0] - 0.19, xy[1]), INK, radius=0.09, z=0.25)
        if i >= 3:
            foot.label((xy[0] + 0.12, xy[1]), "ABCD"[i - 3], size=0.47)
    foot.label((-6.7, -0.78), "START", size=0.32)

    height = Plate("Held-line water gauge")
    scale, origin = 0.9, -2.75
    level = origin + state["held"] * scale
    height.rect((0, 0), (7.2, 6.9), (93, 99, 103), z=0.16)
    height.rect((0, 0), (6.9, 6.6), CREAM, z=0.23)
    height.rect(
        (-1.5, (origin + level) / 2), (2.7, level - origin), (52, 137, 186), z=0.29
    )
    height.strip((-2.98, level), (1.9, level), INK, width=0.09, z=0.34)
    for tick in range(7):
        y = origin + scale * tick
        height.strip((2.18, y), (2.54, y), INK, width=0.035, z=0.344)
    height.stud("zero", (2.70, origin), ORIGIN, z=0.38)
    height.stud("six", (2.70, origin + 6 * scale), UNIT, z=0.38)
    height.stud("held", (1.8, level), BRASS, z=0.38)
    height.measuring(
        "held", "held", "zero", "six", axis="y", units=6, value=state["held"]
    )
    height.label((-0.2, -3.73), "HELD WATER LINE", size=0.41)

    spare = Plate("Detached access stair on joinery bench")
    spare.rect((0.0, 0), (7.8, 2.8), (145, 95, 54), depth=0.34, z=0.19)
    for i in range(8):
        spare.rect(
            (-3.1 + 0.85 * i, 0), (0.60, 2.5), (166, 116, 65), depth=0.26, z=0.35
        )
    for side in (-1, 1):
        y = side * 1.2
        spare.strip((-3.9, y), (3.9, y), (69, 82, 81), width=0.10, z=0.52)
    spare.rect((5.29, 0), (0.3, 3.6), (237, 177, 53), depth=0.6, z=0.4)
    spare.label((0, -2.7), "SPARE ACCESS", size=0.49)

    return [reservoir, *banks, foot, height, spare]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(NAMES, worlds, lambda variant: blueprints(worlds[variant]), answer)

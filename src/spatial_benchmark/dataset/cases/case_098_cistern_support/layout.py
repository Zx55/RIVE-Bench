"""Cross-indexed support tally and the physically indexed inspection cells."""

from itertools import product

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    BRASS,
    INK,
    ORIGIN,
    PAINT,
    UNIT,
    Plate,
    layout,
)

CASE_ID = "cistern_support"
TITLE = "Cistern support pattern"
QUESTION = (
    "Which bridgelets can stand with both feet directly above support blocks? Each raised tally "
    "pin counts one block in its marked row or column. The open viewports expose the indexed "
    "cells. Select all that apply. One or more choices may be correct."
)
OPTIONS = {letter: f"Bridgelet {letter}" for letter in "ABCD"}
QUERY = "projected_support_tallies_and_bridgelet_feet"
MASK = (1, 1, 1, 0, 1, 0, 0, 1, 0, 1, 1, 0, 1, 0, 1, 0)
ALTERNATE = MASK[:9] + (0,) + MASK[10:]
PAIRS = ((0, 2), (4, 8), (9, 10), (12, 14))
SLOT_FIELDS = tuple(
    f"foot{pair}{end}{axis}" for pair in range(4) for end in range(2) for axis in "xy"
)
NAMES = (
    *(f"row{i}" for i in range(4)),
    *(f"col{i}" for i in range(4)),
    "east_viewport",
    "west_viewport",
    *SLOT_FIELDS,
)


def readings(mask: tuple[int, ...]) -> dict[str, int]:
    return dict(
        zip(
            NAMES,
            (
                *(sum(mask[i : i + 4]) for i in range(0, 16, 4)),
                *(sum(mask[i::4]) for i in range(4)),
                mask[7],
                mask[8],
                *(
                    index
                    for pair in PAIRS
                    for spot in pair
                    for index in (spot % 4, spot // 4)
                ),
            ),
            strict=True,
        )
    )


BASE = readings(MASK)
TWIN = readings(ALTERNATE)


def options_on(mask: tuple[int, ...], state: dict[str, int]) -> str:
    passing = []
    for i, letter in enumerate("ABCD"):
        locs = tuple(
            state[f"foot{i}{end}x"] + 4 * state[f"foot{i}{end}y"] for end in range(2)
        )
        if all(mask[index] for index in locs):
            passing.append(letter)
    return "".join(passing)


def candidates(state: dict[str, int]) -> list[tuple[int, ...]]:
    sums = tuple(state[f"row{i}"] for i in range(4))
    cols = tuple(state[f"col{i}"] for i in range(4))
    labels = tuple(tuple((mask >> x) & 1 for x in range(4)) for mask in range(16))
    rows = tuple(tuple(row for row in labels if sum(row) == score) for score in sums)
    return [
        sum(grid, ())
        for grid in product(*rows)
        if tuple(map(sum, zip(*grid, strict=True))) == cols
        and grid[1][3] == state["east_viewport"]
        and grid[2][0] == state["west_viewport"]
    ]


def answer(state: dict[str, int]) -> str:
    supported = {options_on(mask, state) for mask in candidates(state)}
    assert len(supported) == 1
    return next(iter(supported))


def tallies(state: dict[str, int], side: str) -> Plate:
    plate = Plate(f"{side.title()} relief pin racks")
    serial = "1234" if side == "row" else "WXYZ"
    zero, pitch = -2.25, 1.18
    for i, label in enumerate(serial):
        x = -6 + 4 * i
        color = PAINT[i]
        n = state[f"{side}{i}"]
        plate.rect((x, 0), (2.48, 6.17), (140, 147, 156), depth=0.15, z=0.16)
        for j in range(5):
            y = zero + j * pitch
            plate.strip((x - 1.04, y), (x - 0.48, y), INK, width=0.035, z=0.254)
        plate.stud(f"zero{i}", (x - 0.7, zero), ORIGIN, z=0.3)
        plate.stud(f"four{i}", (x - 0.7, zero + 4 * pitch), UNIT, z=0.3)
        for j in range(n):
            y = zero + (j + 1) * pitch
            plate.disk((x + 0.3, y), 0.27, INK, z=0.29)
            if j + 1 < n:
                plate.disk((x + 0.3, y), 0.18, color, z=0.33)
        plate.stud(f"last{i}", (x + 0.3, zero + n * pitch), color, radius=0.18, z=0.37)
        plate.measuring(
            f"{side}{i}", f"last{i}", f"zero{i}", f"four{i}", axis="y", units=4, value=n
        )
        plate.label((x, -3.56), label, size=0.63)
    return plate


def viewport(spot: int, filled: int) -> Plate:
    deck = Plate("Indexed open inspection port")
    scale = 1.65
    for i in range(4):
        x, y = scale * (i - 1.5), -scale * (i - 1.5)
        deck.label((x, -3.68), "WXYZ"[i], size=0.44)
        deck.label((-3.80, y), "1234"[i], size=0.44)
        for j in range(4):
            target_x = scale * (j - 1.5)
            on = 4 * i + j == spot
            base = (114, 129, 130) if on else (57, 67, 71)
            deck.rect((target_x, y), (1.54, 1.54), base, z=0.17, depth=0.14)
            if on:
                for xx in (-0.58, 0.58):
                    deck.rect(
                        (target_x + xx, y),
                        (0.26, 1.38),
                        (152, 163, 170),
                        z=0.39,
                        depth=0.57,
                    )
                for yy in (-0.58, 0.58):
                    deck.rect(
                        (target_x, y + yy),
                        (1.38, 0.26),
                        (152, 163, 170),
                        z=0.39,
                        depth=0.57,
                    )
                if filled:
                    deck.rect(
                        (target_x, y), (0.60, 0.60), (150, 104, 49), z=0.38, depth=0.45
                    )
                else:
                    deck.rect(
                        (target_x, y), (0.75, 0.75), (43, 51, 56), z=0.245, depth=0.06
                    )
                deck.stud(
                    "inside",
                    (target_x, y),
                    BRASS if filled else INK,
                    z=0.64 if filled else 0.29,
                    radius=0.21,
                )
            else:
                deck.disk((target_x, y), 0.17, (152, 154, 149), z=0.249)
    return deck


def proposals(state: dict[str, int]) -> Plate:
    plate = Plate("Bridgelet shoe templates")
    pitch = 1.63
    x0 = -3 * pitch / 2
    y0 = x0
    for col in range(4):
        x = x0 + col * pitch
        plate.label((x, -3.64), "WXYZ"[col], size=0.42)
    for row in range(4):
        y = y0 + row * pitch
        plate.label((-3.40, y), "1234"[row], size=0.42)
        for col in range(4):
            x = x0 + col * pitch
            plate.rect((x, y), (pitch - 0.11, pitch - 0.11), (138, 145, 147), z=0.13)
    plate.stud("x0", (x0, -3.30), ORIGIN, z=0.28)
    plate.stud("x3", (x0 + 3 * pitch, -3.30), UNIT, z=0.28)
    plate.stud("y0", (3.48, y0), ORIGIN, z=0.28)
    plate.stud("y3", (3.48, y0 + 3 * pitch), UNIT, z=0.28)
    for i, letter in enumerate("ABCD"):
        ends = tuple(
            (x0 + state[f"foot{i}{n}x"] * pitch, y0 + state[f"foot{i}{n}y"] * pitch)
            for n in range(2)
        )
        a, b = ends
        color = PAINT[i]
        plate.strip(a, b, color, width=0.23, z=0.28)
        for end, xy in enumerate(ends):
            plate.stud(f"foot{i}_{end}", xy, color, radius=0.19, z=0.34)
            for axis in "xy":
                field = f"foot{i}{end}{axis}"
                plate.measuring(
                    field,
                    f"foot{i}_{end}",
                    axis + "0",
                    axis + "3",
                    axis=axis,
                    units=3,
                    value=state[field],
                )
        center = tuple((u + v) / 2 for u, v in zip(a, b, strict=True))
        plate.label((center[0] + 0.30, center[1] + 0.28), letter, size=0.44)
    return plate


def retired() -> Plate:
    old = Plate("Retired post fixture")
    old.rect((0, 0), (7.4, 6.7), (86, 96, 111), z=0.2)
    for row in range(4):
        for col in range(4):
            x, y = 1.60 * (col - 1.5), 1.42 * (row - 1.5)
            old.disk((x, y), 0.45, (142, 115, 66), z=0.26)
            if (row + col) % 3:
                old.disk((x, y), 0.22, (179, 146, 85), z=0.52)
    old.label((0, -3.68), "OLD FRAME", size=0.59)
    return old


def plates(state: dict[str, int]) -> list[Plate]:
    return [
        tallies(state, "row"),
        tallies(state, "col"),
        viewport(7, state["east_viewport"]),
        viewport(8, state["west_viewport"]),
        proposals(state),
        retired(),
    ]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(NAMES, worlds, lambda variant: plates(worlds[variant]), answer) | {
        "post_worlds": {"base": MASK, "twin": ALTERNATE},
    }

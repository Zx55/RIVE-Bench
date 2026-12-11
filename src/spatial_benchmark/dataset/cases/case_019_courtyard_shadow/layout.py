"""Metric courtyard geometry shared across capture and verification."""

from fractions import Fraction

from spatial_benchmark.dataset.authoring.spec import Record

TILE = 500
ANCHORS = (-4000, -150, 2000, 4500)
RIG_X = 34.0


def geometry() -> Record:
    return {
        "units": "mm",
        "tile": TILE,
        "axis_band_x": [0, 2000],
        "post_base": [620, -11500],
        "post_height": 1000,
        "screen_box": [[-11500, -60, 0], [11500, 60, 1600]],
        "ring_radii": [230, 130],
        "ring_thickness": 6,
        "drain_half": 110,
        "anchor_x": list(ANCHORS),
        "states": {variant: state(variant) for variant in ("base", "twin")},
        "controls": {str(i): state(f"omit{i}") for i in range(1, 6)},
        "regions": [
            {"label": "Receiving paving", "corners": [[-11.5, -16], [11.5, 0]]},
            {"label": "Anchor paving", "corners": [[-11.5, 0], [11.5, 10]]},
        ],
        "boxes": [
            {
                "id": "Privacy screen",
                "kind": "wall",
                "center": [0, 0, 0.8],
                "size": [23, 0.12, 1.6],
            }
        ],
    }


def state(variant: str) -> Record:
    result = {
        "d": [1000, -1600],
        "ring": [400, 800, 2500],
        "plates": [[-2380, -1020], [720, 1720]],
        "drain_y": 3400,
        "band_y": 2750,
        "anchor_y": 6200,
        "query_shift": 0,
    }
    if variant == "omit1":
        result.update(d=[200, -1600], ring=[2400, 800, 2500])
    elif variant in {"twin", "omit2"}:
        result.update(ring=[2400, 800, 2500])
    elif variant == "omit3":
        result.update(ring=[-400, 2080, 3300])
    elif variant == "omit4":
        result.update(plates=[[1750, 3110], [720, 1720]])
    elif variant == "omit5":
        result.update(drain_y=6900, band_y=6250, anchor_y=9700, query_shift=3500)
    return result


def landing(point: list[int], height: int, displacement: list[int]) -> list[Fraction]:
    return [
        coordinate + Fraction(d * height, 1000)
        for coordinate, d in zip(point, displacement, strict=True)
    ]


def spans(layout: Record, variant: Record) -> list[tuple[Fraction, Fraction]]:
    x, y, _ = variant["ring"]
    ay = variant["anchor_y"]
    half = layout["drain_half"]
    edges = (variant["drain_y"] - half, variant["drain_y"] + half)
    if not y < edges[0] < edges[1] < ay:
        raise ValueError("Every proposed string must span the two edges of the drain.")
    return [
        tuple(sorted(x + (ax - x) * Fraction(q - y, ay - y) for q in edges))
        for ax in layout["anchor_x"]
    ]


def answer(layout: Record, state: Record) -> str:
    return "".join(
        letter
        for letter, (lo, hi) in zip("ABCD", spans(layout, state), strict=True)
        if any(left < lo and hi < right for left, right in state["plates"])
    )

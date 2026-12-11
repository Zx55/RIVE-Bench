"""Build exact worlds and outward interval checks for the lean case instance."""

from fractions import Fraction
from itertools import product
from math import ceil, floor, lcm

from spatial_benchmark.dataset.authoring.spec import Record

LETTERS = "ABCD"
GLOBAL_KEYS = (
    "tealSlope",
    "tealOffset",
    "rustSlope",
    "rustOffset",
    "handleX",
    "handleY",
    "stripY",
)
PAIR_KEYS = ("px", "py", "qx", "qy")


def rational(value: int | float) -> Fraction:
    return Fraction(str(value)).limit_denominator(1_000_000)


def world_values(settings: Record, state: str) -> Record:
    node = settings["worlds"][state]
    globals_ = {}
    pairs = {}
    for name, wheel in zip(("teal", "rust"), node["wheels"], strict=True):
        x, y = map(rational, wheel["center"])
        slope = rational(wheel["slope"])
        globals_[f"{name}Slope"] = slope * 1000
        globals_[f"{name}Offset"] = (y - slope * x) * 1000
    for key, value in zip(
        ("handleX", "handleY", "stripY"),
        (*settings["handle"], settings["strip_y"]),
        strict=True,
    ):
        globals_[key] = rational(value) * 1000
    for letter, link in node["pairs"].items():
        pairs[letter] = {
            key: rational(value) * 1000
            for key, value in zip(PAIR_KEYS, (*link["pin"], *link["disc"]), strict=True)
        }

    values = [
        *globals_.values(),
        *(x for pair in pairs.values() for x in pair.values()),
    ]
    scale = lcm(*(value.denominator for value in values))
    d = globals_["tealSlope"] - globals_["rustSlope"]
    if d == 0 or globals_["stripY"] >= globals_["handleY"]:
        raise ValueError("An archived trolley lacks a feasible direction.")
    sx, tx = globals_["tealSlope"], globals_["rustSlope"]
    a, b = globals_["tealOffset"], globals_["rustOffset"]
    cx, cy = 1000 * (b - a) / d, (sx * b - tx * a) / d
    if cx == globals_["handleX"]:
        raise ValueError("The handle cannot orient this rotation.")
    direction = 1 if cx > globals_["handleX"] else -1
    verdicts = []
    exact_signs = {}
    for letter, pair in pairs.items():
        px, py, qx, qy = (pair[key] for key in PAIR_KEYS)
        s = direction * ((px - cx) * (qy - py) - (py - cy) * (qx - px))
        exact_signs[letter] = str(s)
        if s > 0:
            verdicts.append(letter)

    return {
        "scale": scale,
        "globals": {key: int(round(value * scale)) for key, value in globals_.items()},
        "pairs": {
            letter: {key: int(round(value * scale)) for key, value in pair.items()}
            for letter, pair in pairs.items()
        },
        "answer": "".join(verdicts),
        "center_mm": [str(cx), str(cy)],
        "approach_mm2": exact_signs,
    }


def subtract(left: list[int], right: list[int]) -> list[int]:
    return [left[0] - right[1], left[1] - right[0]]


def multiply(left: list[int], right: list[int]) -> list[int]:
    xs = [a * b for a, b in product(left, right)]
    return [min(xs), max(xs)]


def source_guard(source: Record) -> Record:
    columns = source["globals"]
    s, t, a, b = (
        columns[key] for key in ("tealSlope", "rustSlope", "tealOffset", "rustOffset")
    )
    den = subtract(s, t)
    if den[0] <= 0:
        raise ValueError(
            "The independent photographed slopes do not resolve the axle ordering."
        )
    if subtract(columns["handleY"], columns["stripY"])[0] <= 0:
        raise ValueError("The strip is not consistently south of the handle.")

    x_nodes, y_nodes = [], []
    for st, tt, at, bt in product(s, t, a, b):
        x_nodes.append(Fraction(1000 * (bt - at), st - tt))
        y_nodes.append(Fraction(st * bt - tt * at, st - tt))
    cx = [floor(min(x_nodes)) - 1, ceil(max(x_nodes)) + 1]
    cy = [floor(min(y_nodes)) - 1, ceil(max(y_nodes)) + 1]
    if cx[0] <= columns["handleX"][1]:
        raise ValueError("The center's side of the handle is unresolved.")

    signs = {}
    y_deltas = {}
    for letter, row in source["pairs"].items():
        px, py, qx, qy = (row[key] for key in PAIR_KEYS)
        h = multiply(subtract(px, cx), subtract(qy, py))
        v = multiply(subtract(py, cy), subtract(qx, px))
        band = subtract(h, v)
        if band[0] <= 0 <= band[1]:
            raise ValueError(
                f"The source measurement straddles the approach decision at {letter}: {band}"
            )
        signs[letter] = band
        y_deltas[letter] = subtract(qy, py)
        if y_deltas[letter][0] <= 0 <= y_deltas[letter][1]:
            raise ValueError(
                f"The private shortcut diagnostic is ambiguous at {letter}."
            )

    actual = "".join(letter for letter in LETTERS if signs[letter][0] > 0)
    photo_down = "".join(
        ch
        for ch, band in y_deltas.items()
        if (band[1] < 0 if ch in "AB" else band[0] > 0)
    )
    straight_south = "".join(ch for ch, band in y_deltas.items() if band[1] < 0)
    if actual in (photo_down, straight_south):
        raise ValueError("A translation shortcut still agrees with the actual answer.")

    return {
        "x_mm": cx,
        "y_mm": cy,
        "slope_difference_thousandths": den,
        "signed_approach_mm2": signs,
        "answer": actual,
        "shortcut_checks": {
            "disc_minus_pin_y_mm": y_deltas,
            "image_down_answer": photo_down,
            "straight_south_answer": straight_south,
        },
    }


def check_witness(facts: Record, world: Record) -> None:
    scale = world["scale"]
    for name, (lo, hi) in facts["globals"].items():
        if not scale * lo <= world["globals"][name] <= scale * hi:
            raise ValueError(
                f"Nominal geometry falls outside the observed {name} band."
            )
    for letter, row in facts["pairs"].items():
        for name, (lo, hi) in row.items():
            if not scale * lo <= world["pairs"][letter][name] <= scale * hi:
                raise ValueError(
                    f"Nominal geometry falls outside observed {letter} {name}."
                )

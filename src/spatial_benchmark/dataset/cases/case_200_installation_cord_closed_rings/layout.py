"""A planar rectangular closed cord and four independently judged perpendicular hoops."""

from itertools import product
from math import cos, pi, sin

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

BLUE = (42, 111, 175)
IVORY = (220, 206, 167)
GOLD = (219, 173, 65)
SHELL = (115, 130, 132)
TRACKS = (-110, 80)
X_ENDS = (-2.5, 18.4)
HOOPS = {
    "A": (1.0, 80, 130, 90),
    "B": (5.5, 80, 250, 200),
    "C": (10.2, -110, 400, 90),
    "D": (14.73, 80, 380, 110),
}
FIELDS = (
    "depth",
    "bottom",
    "top",
    *(letter + coord for letter in HOOPS for coord in ("depth", "height", "radius")),
)
BASE_WORLD = {"depth": 80, "bottom": 100, "top": 400} | {
    letter + axis: v
    for letter, (_, y, z, r) in HOOPS.items()
    for axis, v in zip(("depth", "height", "radius"), (y, z, r), strict=True)
}
TWIN_WORLD = BASE_WORLD | {"depth": -110}
CONTROLS = {
    "other_channel": (TWIN_WORLD, "C"),
    "C_mistaken_in_same_plane": (BASE_WORLD | {"Cdepth": 80}, "ACD"),
}


def signed_crossings(w: dict[str, int], letter: str) -> int:
    y, z, r = (w[letter + key] for key in ("depth", "height", "radius"))
    d = w["depth"] - y
    return int(d * d + (w["bottom"] - z) ** 2 < r * r) - int(
        d * d + (w["top"] - z) ** 2 < r * r
    )


def answer(w: dict[str, int]) -> str:
    return "".join(letter for letter in HOOPS if signed_crossings(w, letter))


def draw(w: dict[str, int]) -> Space:
    s = Space()
    s.floor((7.95, 0), (25, 10.8), z=-0.02, color=STONE)
    low, up = w["bottom"] / 100, w["top"] / 100
    y = w["depth"] / 100
    for z in (low, up):
        s.beam(
            (X_ENDS[0], y, z),
            (X_ENDS[1], y, z),
            0.068,
            BLUE,
            "Continuous blue tensioned cord run",
        )
    for x, key in zip(X_ENDS, ("near", "far"), strict=True):
        s.beam(
            (x, y, low),
            (x, y, up),
            0.068,
            BLUE,
            "Closed blue cord return to the opposing branch",
        )
        for i, dep in enumerate(TRACKS):
            ty = dep / 100
            s.box(
                (x, ty, 0.14),
                (0.54, 0.41, 0.24),
                GOLD if dep == w["depth"] else SHELL,
                "Installed socket or alternate empty track",
            )
            s.mark(
                key + str(i), (x - 0.22, ty, 0.274), PALETTE[6 if i == 0 else 1], 0.12
            )
        if key == "far":
            for name, z in (
                ("returnLow", low + 0.24),
                ("returnMid", (low + up) / 2),
                ("returnHigh", up - 0.24),
            ):
                s.mark(name, (x, y - 0.049, z), BLUE, 0.095, face="front")
        if key == "near":
            s.box(
                (x + 0.14, y, low),
                (0.31, 0.37, 0.31),
                GOLD,
                "Fitted retaining keeper around the real return",
            )
            s.mark("engaged", (x + 0.11, y, low + 0.168), BLUE, 0.126)
    for dep in TRACKS:
        ty = dep / 100
        s.beam(
            (-1.47, ty, 5.85),
            (17.53, ty, 5.85),
            0.105,
            SHELL,
            "Ally covers obscure only individual runs from top",
        )
        for x in (-1.55, 17.6):
            s.beam(
                (x, ty + 0.24, 0.05),
                (x, ty + 0.24, 5.79),
                0.17,
                BASE,
                "Independent cowl support away from all hoops",
            )
    for i, (letter, (x, *_)) in enumerate(HOOPS.items()):
        yc, zc, r = (w[letter + coord] / 100 for coord in ("depth", "height", "radius"))
        color = PALETTE[i]
        path = [
            (x, yc + r * cos(k * pi / 24), zc + r * sin(k * pi / 24)) for k in range(49)
        ]
        for a, b in zip(path, path[1:]):
            s.beam(a, b, 0.109, color, "Continuous rigid closed hoop stock")
        # Physical locating cuffs at the hoop's horizontal and vertical extremes.
        for j, sgn in enumerate((-1, 1)):
            s.mark(letter + "yr" + str(j), (x, yc + sgn * r, zc + 0.078), color, 0.124)
            s.mark(
                letter + "zr" + str(j),
                (x, yc - 0.068, zc + sgn * r),
                color,
                0.139,
                face="front",
            )
        s.label(letter, (x, yc - 0.16, zc + r + 0.26), 0.36, face="front", color=INK)
        s.label(letter, (x, -3.36, 0.024), 0.43, color=INK)
    for z, key in ((low, "b"), (up, "t")):
        s.mark("cord" + key, (0.11, y - 0.052, z), BLUE, 0.10, face="front")
    for x, yc in ((2, -3.8), (9.2, 3.5), (15.1, -3.6)):
        s.clutter((x, yc, 0.35), size=(0.63, 0.50, 0.65))
    s.floor((6.24, 6.34), (4.7, 3.3), z=0.0, color=STONE)
    s.box((6.24, 6.34, 0.43), (3.42, 1.58, 0.78), TIMBER, "Spare fitting shelf")
    spare = [
        (6.2 + r * cos(i * pi / 20), 6.34 + r * sin(i * pi / 20), 0.9)
        for i in range(4, 34)
        for r in (0.60,)
    ]
    for a, b in zip(spare, spare[1:]):
        s.beam(a, b, 0.144, BASE, "Unlatched spare open hoop")
    side = tuple(letter + "zr" + str(i) for letter in HOOPS for i in (0, 1))
    plan = tuple(letter + "yr" + str(i) for letter in HOOPS for i in (0, 1))
    s.shot((1.60, -22.4, 2.85), (7.85, 0, 2.85), 17.6, "cordb", "cordt", *side)
    s.shot((7.83, 0, 26), (7.83, 0, 0), 17.8, *plan, height_pixels=490)
    s.shot((-2.72, 0, 14), (-2.72, 0, 0), 4.95, "near0", "near1", "engaged")
    s.shot(
        (20.48, -6.75, 4.2),
        (17.67, y, 1.91),
        5.85,
        "returnLow",
        "returnMid",
        "returnHigh",
    )
    s.shot((8.85, 9.74, 5.08), (6.24, 6.34, 0.55), 4.66)
    return s


def classification(snapshot: Record) -> tuple[dict[str, int], dict[str, list[float]]]:
    first, second, third = (snapshot[str(i)] for i in (1, 2, 3))
    engage, f0, f1 = (point(third, name)[1] for name in ("engaged", "near0", "near1"))
    if abs(abs(engage - f0) - abs(engage - f1)) <= 15:
        raise ValueError("The keeper must be registered to one of the two track lines.")
    result = {"depth": TRACKS[int(abs(engage - f1) < abs(engage - f0))]}
    centers = {}
    for name, key in (("bottom", "cordb"), ("top", "cordt")):
        v = 2.85 + (380 - point(first, key)[1]) * 17.6 / 1120
        result[name] = round(v * 10) * 10
        centers[name] = [v - 0.05, v + 0.05]
    for letter in HOOPS:
        u, v = (point(second, letter + "yr" + str(i))[1] for i in (0, 1))
        zl, zh = (point(first, letter + "zr" + str(i))[1] for i in (0, 1))
        center_y = (245 - (u + v) / 2) * 17.8 / 1120
        center_z = 2.85 + (380 - (zl + zh) / 2) * 17.6 / 1120
        r = abs(v - u) * 17.8 / 2240
        pitch = 5 if letter == "A" else 10
        result[letter + "depth"] = round(100 * center_y / pitch) * pitch
        result[letter + "height"] = round(100 * center_z / pitch) * pitch
        result[letter + "radius"] = round(100 * r / 10) * 10
        centers[letter] = [center_y, center_z, r]
    return result, centers


def decode(evidence: Record) -> dict[str, int]:
    return classification(evidence)[0]


def audit(evidence: Record) -> Record:
    w, coords = classification(evidence)
    row = {}
    for letter in HOOPS:
        y, z, r = coords[letter]
        thickness = 0.11
        distances = []
        flags = []
        for name in ("bottom", "top"):
            choices = []
            for dy, dz, dr, other in product(
                (-0.052, 0.052), (-0.054, 0.054), (-0.052, 0.052), coords[name]
            ):
                r2 = (w["depth"] / 100 - y - dy) ** 2 + (other - z - dz) ** 2
                choices.append(
                    (r2, (r - dr - thickness) ** 2, (r + dr + thickness) ** 2)
                )
            lower = min(min(inner - sq for sq, inner, _ in choices), 0)
            if all(sq < inner for sq, inner, _ in choices):
                flags.append(True)
                distances.append(min(inner - sq for sq, inner, _ in choices))
            elif all(sq > outer for sq, _, outer in choices):
                flags.append(False)
                distances.append(min(sq - outer for sq, _, outer in choices))
            else:
                raise ValueError(
                    f"Hoop {letter} contains a boundary-sensitive branch {name}, guard {lower}."
                )
        if int(flags[0]) - int(flags[1]) != signed_crossings(w, letter):
            raise ValueError("Continuous reading and discrete link disagree.")
        if all(flags):
            motion = {
                "axis": "x",
                "until_center_is_beyond_loop_end": X_ENDS[1] + 2,
                "end_return_remains_inside_disk": True,
            }
        elif not any(flags):
            direction = 1 if y >= w["depth"] / 100 else -1
            motion = {
                "axis": "y",
                "move_away_from_cord_plane": direction,
                "each_chord_distance_increases": True,
            }
        else:
            motion = {
                "obstruction": "nonzero oriented intersection of rectangular cord with hoop disk"
            }
        row[letter] = {
            "disk_contains_branches": flags,
            "min_squared_clearance_m2": distances,
            "pairwise_separation": motion,
        }
    return row


def geometry() -> Record:
    return make_layout(FIELDS, {"base": BASE_WORLD, "twin": TWIN_WORLD}, draw, answer)

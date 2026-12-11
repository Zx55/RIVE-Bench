"""Intersection of loaded hull clearance intervals at two separate channel cuts."""

from itertools import product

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

WATER = (60, 133, 160)
GILT = (222, 178, 57)
COPPER = (174, 94, 68)
TEAL = (66, 126, 123)
LANES = {letter: -4.5 + 3 * i for i, letter in enumerate("ABCD")}
HEIGHT_REFERENCES = {"bed": (1.0, 3.72), "head": (4.0, 6.0)}
FIELDS = (
    "low",
    "high",
    "draft",
    "rise",
    *(name + letter for letter in LANES for name in ("sill", "beam")),
)
BASE_WORLD = dict(
    zip(
        FIELDS, (200, 450, 65, 115, 180, 510, 355, 485, 345, 575, 200, 430), strict=True
    )
)
TWIN_WORLD = BASE_WORLD | {"rise": 215}
CONTROLS = {
    "tall_rig": (TWIN_WORLD, "A"),
    "lower_sleeper_on_B": (BASE_WORLD | {"sillB": 250}, "ABCD"),
}


def interval(w: dict[str, int], letter: str) -> tuple[int, int]:
    return max(w["low"], w["sill" + letter] + w["draft"]), min(
        w["high"], w["beam" + letter] - w["rise"]
    )


def answer(w: dict[str, int]) -> str:
    return "".join(letter for letter in LANES if (r := interval(w, letter))[0] < r[1])


def staff(s: Space, stem: str, x: float, y: float, top: float) -> None:
    s.beam((x, y, 0.04), (x, y, top), 0.073, BASE, "Shared level gauge staff")
    for h in (1, 2, 3, 4, 5, 6):
        if h >= top:
            break
        s.box((x + 0.15, y, h), (0.36, 0.10, 0.046), GILT, "Height graduation")
        s.label(str(h), (x + 0.46, y - 0.071, h), 0.25, face="front", color=INK)
    low, high = HEIGHT_REFERENCES.get(stem, (1.0, 5.0))
    for suffix, height, color in (("0", low, PALETTE[0]), ("1", high, PALETTE[6])):
        s.mark(stem + suffix, (x + 0.10, y - 0.062, height), color, 0.14, face="front")


def draw(w: dict[str, int]) -> Space:
    s = Space()
    s.floor((4.1, 0), (15.7, 13.4), z=-0.10, color=(149, 166, 153))
    for i, (letter, y) in enumerate(LANES.items()):
        color = PALETTE[i]
        s.floor((5.2, y), (10, 2.6), z=0, color=STONE)
        for d in (-1, 1):
            s.box(
                (5.2, y + d * 1.39, 0.44),
                (10, 0.17, 0.88),
                BASE,
                "Continuous independent channel wall",
            )
        sill = w["sill" + letter] / 100
        beam = w["beam" + letter] / 100
        s.box(
            (2.7, y, sill / 2),
            (0.68, 2.61, sill),
            TIMBER,
            "Finite transverse bed sleeper",
        )
        s.box((6.0, y, beam + 0.17), (0.37, 2.75, 0.34), color, "Finite overhead beam")
        s.box(
            (6.0, y - 1.33, beam / 2), (0.33, 0.16, beam), TEAL, "Fixed beam side pier"
        )
        s.label(letter, (1.8, y, 0.019), 0.43, color=INK)
        s.label(letter, (7.2, y, 0.019), 0.43, color=INK)
        s.label(letter, (2.69, y - 1.322, sill - 0.35), 0.34, face="front", color=INK)
        s.label(letter, (6.0, y - 1.39, beam + 0.18), 0.30, face="front", color=INK)
        s.mark("sill" + letter, (2.69, y - 1.34, sill), color, 0.14, face="front")
        s.mark("beam" + letter, (6.0, y - 1.47, beam), color, 0.16, face="front")
        s.clutter((10.28, y - 0.51, 0.41), size=(0.72, 0.52, 0.70))
    staff(s, "bed", 2.62, -6.53, 6.2)
    staff(s, "head", 5.9, -6.53, 6.2)
    wx, wy = -25.0, 0.0
    s.floor((wx, wy), (4.8, 3.15), z=0.00)
    s.box((wx, wy, 1.38), (3.7, 2.37, 2.76), WATER, "Gauge basin in the adjoining dock")
    staff(s, "tide", wx - 0.80, wy - 1.43, 6.2)
    s.beam(
        (wx + 0.76, wy - 1.42, 0.04),
        (wx + 0.76, wy - 1.42, 5.14),
        0.070,
        BASE,
        "Fixed tide range stop rail",
    )
    s.label("RANGE", (wx + 0.76, wy - 1.51, 5.37), 0.242, face="front", color=INK)
    for idx, lab in enumerate(("low", "high")):
        h = w[lab] / 100
        s.box((wx + 0.76, wy - 1.42, h), (0.56, 0.11, 0.088), GILT, "Tide limit stop")
        s.mark(lab, (wx + 0.76, wy - 1.50, h), PALETTE[idx + 1], 0.15, face="front")
    cx, cy = -37.0, 0.0
    s.floor((cx, cy), (7.9, 4.8), z=0.03, color=STONE)
    level = 2.65
    bottom, top = level - w["draft"] / 100, level + w["rise"] / 100
    s.box(
        (cx, cy, (bottom + level + 0.18) / 2),
        (4.83, 1.30, level + 0.18 - bottom),
        TEAL,
        "Loaded punt hull",
    )
    s.beam(
        (cx - 2.35, cy - 0.667, level),
        (cx + 2.35, cy - 0.667, level),
        0.046,
        GILT,
        "Actual loaded waterline stripe",
    )
    s.box((cx, cy, top - 0.065), (3.2, 1.26, 0.13), TIMBER, "Fixed installed rig roof")
    for x in (cx - 1.49, cx + 1.42):
        for y in (cy - 0.62, cy + 0.62):
            s.beam(
                (x, y, level + 0.06),
                (x, y, top - 0.063),
                0.083,
                BASE,
                "Fixed rig upright on loaded hull",
            )
    staff(s, "boat", cx + 3.04, cy - 0.725, 5.7)
    for name, z, col in (
        ("waterline", level, GILT),
        ("keel", bottom, PALETTE[0]),
        ("rig", top, PALETTE[1]),
    ):
        x = cx if name != "rig" else cx - 0.47
        s.mark(name, (x, cy - 0.745, z), col, 0.142, face="front")
    s.box(
        (cx - 0.95, cy + 0.44, 0.97),
        (1.35, 0.59, 1.89),
        BASE,
        "Dry lift stand below boat",
    )
    s.floor((5.7, 10.3), (5.6, 2.9), z=0.03, color=STONE)
    s.box((5.7, 10.3, 0.32), (3.4, 1.55, 0.12), TIMBER, "Unmounted spare flat canopy")
    s.shot((wx, wy - 11, 3.21), (wx, wy, 3.21), 7.65, "tide0", "tide1", "low", "high")
    s.shot(
        (-7.4, -4.3, 2.03),
        (2.63, 0, 2.03),
        14.30,
        "bed0",
        "bed1",
        *("sill" + c for c in LANES),
        height_pixels=326,
    )
    s.shot(
        (16.45, -4.7, 5.37),
        (6.1, 0, 5.37),
        14.50,
        "head0",
        "head1",
        *("beam" + c for c in LANES),
        height_pixels=247,
    )
    s.shot(
        (cx, cy - 16.9, 3.18),
        (cx, cy, 3.18),
        9.84,
        "boat0",
        "boat1",
        "waterline",
        "keel",
        "rig",
    )
    s.shot((9.2, 12.4, 4.6), (5.7, 10.3, 0.41), 5.08)
    return s


def height(photo: Record, stem: str, key: str) -> float:
    p, a, b = (point(photo, k)[1] for k in (key, stem + "0", stem + "1"))
    if abs(b - a) < 60:
        raise ValueError("Gauge staff is not independently calibrated in the original.")
    lo, hi = HEIGHT_REFERENCES.get(stem, (1.0, 5.0))
    return lo + (hi - lo) * (p - a) / (b - a)


def decode(e: Record) -> dict[str, int]:
    w = {f: round(20 * height(e["1"], "tide", f)) * 5 for f in ("low", "high")}
    for name, view, stem in (("sill", "2", "bed"), ("beam", "3", "head")):
        for letter in LANES:
            key = name + letter
            w[key] = round(20 * height(e[view], stem, key)) * 5
    water, keel, rig = (height(e["4"], "boat", k) for k in ("waterline", "keel", "rig"))
    w["draft"] = round(20 * (water - keel)) * 5
    w["rise"] = round(20 * (rig - water)) * 5
    return w


def height_band(
    photo: Record, stem: str, key: str, subtract: str | None = None
) -> tuple[float, float]:
    p, a, b = (point(photo, k)[1] for k in (key, stem + "0", stem + "1"))
    lo, hi = HEIGHT_REFERENCES.get(stem, (1.0, 5.0))
    if subtract is None:
        values = [
            lo + (hi - lo) * (p + dp - a - da) / (b + db - a - da)
            for dp, da, db in product((-3, 3), repeat=3)
        ]
    else:
        q = point(photo, subtract)[1]
        values = [
            (hi - lo) * (p + dp - q - dq) / (b + db - a - da)
            for dp, dq, da, db in product((-3, 3), repeat=4)
        ]
    return 100 * min(values), 100 * max(values)


def audit(e: Record) -> Record:
    drawn = decode(e)
    low = height_band(e["1"], "tide", "low")
    high = height_band(e["1"], "tide", "high")
    draft = height_band(e["4"], "boat", "waterline", "keel")
    rise = height_band(e["4"], "boat", "rig", "waterline")
    result = {}
    for letter in LANES:
        sill = height_band(e["2"], "bed", "sill" + letter)
        beam = height_band(e["3"], "head", "beam" + letter)
        left = max(low[0], sill[0] + draft[0]), max(low[1], sill[1] + draft[1])
        right = min(high[0], beam[0] - rise[1]), min(high[1], beam[1] - rise[0])
        bounds = [right[0] - left[1], right[1] - left[0]]
        if bounds[0] <= 0 <= bounds[1] or (bounds[0] > 0) != (letter in answer(drawn)):
            raise ValueError(
                f"Native common-tide interval of route {letter} is unresolved."
            )
        result[letter] = bounds
    return {
        "signed_common_tide_interval_width_cm": result,
        "loaded_rise_cm": list(rise),
        "loaded_draft_cm": list(draft),
    }


def geometry() -> Record:
    return make_layout(FIELDS, {"base": BASE_WORLD, "twin": TWIN_WORLD}, draw, answer)

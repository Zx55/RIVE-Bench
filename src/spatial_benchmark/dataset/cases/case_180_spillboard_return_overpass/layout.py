"""World geometry and registered source observations for spillboard and independent return channels."""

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

FIELDS = ("return_to_b", "overpass_join", "header", "c_sill")
BASE_WORLD = {"return_to_b": 1, "overpass_join": 0, "header": 8, "c_sill": 11}
TWIN_WORLD = BASE_WORLD | {"return_to_b": 0}
CONTROLS = {
    "alternate_return_sleeve": (TWIN_WORLD, "AD"),
    "concealed_interchange": (BASE_WORLD | {"overpass_join": 1}, "ABD"),
    "ignore_above_head_sill": (BASE_WORLD | {"c_sill": 7}, "BCD"),
}


def answer(state: dict[str, int]) -> str:
    vals = (
        not state["return_to_b"] or state["overpass_join"],
        state["return_to_b"],
        state["c_sill"] < state["header"],
        True,
    )
    return "".join(letter for letter, ok in zip("ABCD", vals, strict=True) if ok)


def trough(
    s: Space,
    a: tuple[float, float, float],
    b: tuple[float, float, float],
    name: str,
    hue: tuple[int, int, int] = PALETTE[0],
) -> None:
    s.beam(a, b, 0.48, hue, name)
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = (dx**2 + dy**2) ** 0.5
    for sign in (-1, 1):
        x, y = -sign * dy * 0.24 / length, sign * dx * 0.24 / length
        s.beam(
            (a[0] + x, a[1] + y, a[2] + 0.24),
            (b[0] + x, b[1] + y, b[2] + 0.24),
            0.085,
            BASE,
            "Channel rim",
        )


def draw(state: dict[str, int]) -> Space:
    s = Space()
    s.floor((0.0, 0.0), (20.5, 16.0))
    for k, x in zip("ABCD", (3.15, 6.25, 8.0, -3.35), strict=True):
        bed_y = 3.15 if k != "C" else -3.24
        bed_z = state["c_sill"] * 0.29 if k == "C" else 0.21
        s.box((x, bed_y, bed_z / 2), (2.20, 1.65, bed_z), STONE, "Collection bed")
        s.box(
            (x, bed_y, bed_z + 0.07), (1.98, 1.50, 0.14), PALETTE[2], "Planting surface"
        )
        s.label(k, (x, bed_y, bed_z + 0.15), 0.75, color=PALETTE[6])
        if k != "C":
            s.box((x, bed_y, 1.79), (0.12, 0.12, 2.99), TIMBER, "Bed sign post")
            s.box((x, bed_y, 3.28), (0.72, 0.17, 0.67), PALETTE[6], "Bed letter plate")
            s.label(k, (x, bed_y - 0.10, 3.30), 0.49, face="front")
        else:
            s.label(k, (x, bed_y - 0.84, 2.48), 0.62, face="front", color=PALETTE[6])
    s.box((-6.0, -2.2, 1.21), (2.30, 2.68, 2.42), BASE, "Constant-head header")
    s.box((-6.0, -2.21, 2.46), (2.17, 2.54, 0.10), PALETTE[0], "Water surface datum")
    trough(s, (-4.82, -2.21, 1.91), (-3.43, -2.21, 1.72), "Open upper feed")
    trough(s, (-3.43, -2.21, 1.72), (-3.43, 2.72, 1.52), "Elevated chute to bed D")
    trough(s, (-3.43, -2.21, 0.53), (-3.43, 1.17, 0.55), "Isolated low feed")
    trough(
        s,
        (-4.03, 1.17, 0.61),
        (3.15, 1.17, 0.48),
        "Low channel beneath span",
        PALETTE[1],
    )
    trough(s, (3.15, 1.17, 0.48), (3.15, 2.72, 0.38), "Low outlet to A", PALETTE[1])
    s.box(
        (-3.43, -0.84, 0.79),
        (0.92, 0.12, 1.22),
        PALETTE[3],
        "Lower spillboard in its lowered guides",
    )
    for x in (-3.92, -2.93):
        s.box((x, -0.84, 0.83), (0.12, 0.39, 1.47), BASE, "Spillboard guide")
    if state["overpass_join"]:
        s.box(
            (-3.43, 1.15, 1.03),
            (0.37, 0.38, 0.96),
            PALETTE[0],
            "Discharge tee beneath optional upper crossing",
        )
    trough(s, (-4.82, -3.27, 2.06), (6.25, -3.27, 1.95), "Header to return sleeve")
    for x, y in ((3.15, 2.72), (6.25, 2.72)):
        trough(s, (x, -1.55, 1.15), (x, y, 0.57), "Return water outflow")
        s.box(
            (x, -1.90, 1.23), (0.77, 0.75, 0.85), BASE, "Seated return outlet collars"
        )
    active_x = 6.25 if state["return_to_b"] else 3.15
    s.box(
        (active_x, -2.57, 1.49), (0.57, 1.01, 0.52), PALETTE[0], "Seated return sleeve"
    )
    for x in (3.15, 6.25):
        if x != active_x:
            s.box((x, -2.17, 1.42), (0.55, 0.22, 0.48), PALETTE[3], "Blind cap")
    trough(s, (6.25, -3.27, 1.95), (7.96, -3.27, 1.90), "Dry high sill approach")
    s.box((7.96, -3.51, 1.52), (0.36, 0.22, 3.06), BASE, "High sill staff")
    s.mark(
        "head", (-5.68, -3.56, state["header"] * 0.28 + 0.27), PALETTE[0], face="front"
    )
    s.mark(
        "sill", (7.78, -4.07, state["c_sill"] * 0.28 + 0.27), PALETTE[1], face="front"
    )
    s.mark("datum", (-5.15, -4.02, 0.23), PALETTE[3], face="front")
    s.mark("guide", (-4.66, -4.02, 1.63), PALETTE[2], face="front")
    s.box((4.75, -3.02, 1.59), (5.74, 0.17, 0.88), BASE, "Return selector apron")
    s.mark("slot_a", (3.15, -2.57, 1.89), PALETTE[1])
    s.mark("slot_b", (6.25, -2.57, 1.89), PALETTE[1])
    s.mark("seated", (active_x, -2.31, 1.99), PALETTE[0])
    s.box((-2.20, 2.20, 1.25), (0.32, 0.18, 1.64), BASE, "Local cross-section staff")
    s.mark("cross_above", (-2.20, 2.35, 1.89), PALETTE[1], 0.105, face="back")
    s.mark(
        "cross_below",
        (-2.20, 2.35, 1.18 if state["overpass_join"] else 0.64),
        PALETTE[3],
        face="back",
    )
    s.box((2.0, 5.6, 0.71), (5.1, 1.25, 0.28), TIMBER, "Maintenance shelf")
    s.cylinder((2.4, 5.6, 1.01), 0.39, 0.38, PALETTE[1], "Loose maintenance sleeve")
    for x, y in ((-7.9, -5.9), (8.1, 5.6), (-6.5, 5.4), (4.5, 5.6)):
        s.clutter((x, y, 0.31))
    s.shot(
        (0.96, -15.9, 4.00), (0.96, -2.1, 2.52), 17.5, "head", "sill", "datum", "guide"
    )
    s.shot((4.70, -7.55, 12.0), (4.70, -2.21, 1.20), 7.5, "slot_a", "slot_b", "seated")
    s.shot((-0.75, 4.4, 2.65), (-3.20, 1.30, 1.20), 6.2, "cross_above", "cross_below")
    s.shot((2.0, 7.2, 4.5), (2.0, 5.55, 0.82), 5.8)
    return s


def geometry() -> Record:
    return make_layout(FIELDS, {"base": BASE_WORLD, "twin": TWIN_WORLD}, draw, answer)


def decode(evidence: Record) -> dict[str, int]:
    one, two, three = (evidence[str(i)] for i in range(1, 4))
    head, sill = (point(one, name)[1] for name in ("head", "sill"))
    zero, ref = (point(one, name)[1] for name in ("datum", "guide"))
    scaled = [5 * (v - zero) / (ref - zero) for v in (head, sill)]
    if any(abs(x - round(x)) > 0.47 for x in scaled):
        raise ValueError(f"Unclear height register: {scaled}")
    a, b, p = (point(two, name)[0] for name in ("slot_a", "slot_b", "seated"))
    delta = abs(point(three, "cross_above")[1] - point(three, "cross_below")[1])
    if abs(abs(a - p) - abs(b - p)) < 100 or 159 < delta < 183:
        raise ValueError(f"Unclear water path: {(a, b, p, delta)}")
    return {
        "return_to_b": int(abs(b - p) < abs(a - p)),
        "overpass_join": int(delta <= 159),
        "header": round(scaled[0]),
        "c_sill": round(scaled[1]),
    }

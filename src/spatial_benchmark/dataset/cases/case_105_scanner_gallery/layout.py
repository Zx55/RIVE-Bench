"""Frozen survey geometry for reconstruct a scanner cone in a return gallery."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.room_survey import (
    BRASS,
    IVORY,
    RUST,
    STEEL,
    TEAL,
    WOOD,
    Survey,
)
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout

CASE_ID = "scanner_gallery"
TITLE = "Reconstruct a scanner cone in a return gallery"
QUESTION = "Which reflector centres can the installed scanner reach directly? The brass wedge shows the cone's edge slope, and the fitted shield is opaque. Choose all that apply."
OPTIONS = {
    "A": "Reflector A",
    "B": "Reflector B",
    "C": "Reflector C",
    "D": "Reflector D",
}
QUERY = "room_scanner_gallery"
NAMES = (
    "fx",
    "fy",
    "fz",
    "rise",
    "run",
    "ax",
    "ay",
    "az",
    "bx",
    "by",
    "bz",
    "cx",
    "cy",
    "cz",
    "dx",
    "dy",
    "dz",
    "plane",
    "seat",
    "width",
    "bottom",
    "top",
)
BASE = {
    "fx": 4,
    "fy": 3,
    "fz": 2,
    "rise": 4,
    "run": 5,
    "ax": 8,
    "ay": 4,
    "az": 1,
    "bx": 3,
    "by": 1,
    "bz": 8,
    "cx": 3,
    "cy": 7,
    "cz": 3,
    "dx": 5,
    "dy": 2,
    "dz": 7,
    "plane": 2,
    "seat": 3,
    "width": 3,
    "bottom": 1,
    "top": 4,
}
TWIN = BASE | {"seat": -1}
CONTROLS = {
    name: (BASE | changes, label)
    for name, changes, label in [
        ("narrow_wedge", {"rise": 2}, "A"),
        ("mirrored_head", {"fy": -3}, ""),
        ("downward_head", {"fz": -2}, "A"),
        ("higher_d", {"dz": 11}, "A"),
        ("lower_b", {"bz": 2}, "ABD"),
        ("bring_b_forward", {"bx": 7}, "ABD"),
        ("ignore_screen", {"plane": 9}, "ACD"),
        ("screen_nearer", {"plane": 1}, "ACD"),
        ("raise_screen", {"bottom": 3}, "ACD"),
        ("use_other_seat", {"seat": -1}, "AC"),
    ]
}


def answer(s: dict[str, int]) -> str:
    d = tuple(s[k] for k in ("fx", "fy", "fz"))
    a, b = s["rise"], s["run"]
    out = ""
    for k in "abcd":
        p = tuple(s[k + c] for c in "xyz")
        x, y, z = p
        dot = sum(x * y for x, y in zip(d, p, strict=True))
        inside = dot > 0 and (a * a + b * b) * dot**2 > b * b * sum(
            x * x for x in d
        ) * sum(x * x for x in p)
        plane, seat = s["plane"], s["seat"]
        blocked = (
            0 < plane < x
            and x * seat <= plane * y <= x * (seat + s["width"])
            and x * s["bottom"] <= plane * z <= x * s["top"]
        )
        if inside and not blocked:
            out += k.upper()
    return out


def head(state: dict[str, int], side: bool) -> Plate:
    obs = Survey(
        "Side of live scanner and matched calibration wedge"
        if side
        else "Plan of the live scanner mount",
        (-2, 7, -4, 6),
        theme="slate" if side else "linen",
    )
    obs.axis("x", 0, 6)
    obs.axis("y", -3, 5)
    obs.rect((-0.53, 0), (1.06, 2.55), STEEL, height=0.71)
    obs.text((1.65, 5.49), "SIDE X/Z" if side else "PLAN X/Y", size=0.39, z=0.87)
    axis = "fz" if side else "fy"
    nose = state["fx"], state[axis]
    obs.arrow((0, 0), nose, TEAL)
    obs.mark("mount", (0, 0), color=BRASS, label="EMITTER", z=0.99)
    obs.mark("nose", nose, color=IVORY, label="AXIS MARK", z=0.66)
    obs.read(axis, "nose", "y", state[axis])
    if side:
        a, b = state["rise"], state["run"]
        root = (0, 0)
        vertex = (b, a)
        obs.segment(root, (vertex[0], 0), BRASS, width=0.16, height=0.49)
        obs.segment((vertex[0], 0), vertex, BRASS, width=0.16, height=0.49)
        obs.segment(root, vertex, BRASS, width=0.14, height=0.49)
        # Datum offsets are visible on the mounted wedge ruler.
        obs.mark("slope", (b, a), color=RUST, label="GAUGE", z=0.75)
        obs.text((b + 0.31, -0.4), "RUN", size=0.27, z=0.65)
        obs.text((b + 0.48, a / 2), "RISE", size=0.27, z=0.65)
        obs.read("rise", "slope", "y", a)
        obs.read("run", "slope", "x", b)
    else:
        obs.read("fx", "nose", "x", state["fx"])
        obs.rect((0.45, -1.65), (0.62, 0.45), WOOD, height=0.33)
    return obs.plate


def reflectors(state: dict[str, int], elevation: bool) -> Plate:
    obs = Survey(
        "Reflectors on their installed wall rails"
        if elevation
        else "Floor plan of the installed reflector rails",
        (0, 9.5, -4, 10.7 if elevation else 8),
        theme="clay",
    )
    obs.axis("x", 0, 9)
    obs.axis("y", -3, 9 if elevation else 7)
    obs.text(
        (3.8, 10.02 if elevation else 7.65),
        "REFLECTOR LEVELS" if elevation else "REFLECTOR PLAN X/Y",
        size=0.37,
        z=0.72,
    )
    for j, k in enumerate("abcd"):
        x = state[k + "x"] if not elevation else 1.3 + 2.1 * j
        axis = "z" if elevation else "y"
        y = state[k + axis]
        obs.rect((x, y), (1.13, 0.55), STEEL if elevation else WOOD, height=0.31)
        obs.mark(k, (x, y), color=BRASS, label=k.upper(), z=0.61, size=0.154)
        obs.read(k + axis, k, "y", y)
        if not elevation:
            obs.read(k + "x", k, "x", state[k + "x"])
    return obs.plate


def panel_section(state: dict[str, int]) -> Plate:
    obs = Survey(
        "Opaque screen section and fixed mounting heights",
        (-0.7, 5.9, -0.4, 5.8),
        theme="slate",
    )
    obs.axis("x", 0, 5)
    obs.axis("y", 0, 5)
    width, low, high = state["width"], state["bottom"], state["top"]
    obs.rect((width / 2, (low + high) / 2), (width, high - low), STEEL, height=0.54)
    obs.segment((0, low), (0, 0), WOOD, width=0.17, height=0.55)
    for offset in (0, 0.36):
        obs.segment((0, offset), (width, offset), WOOD, width=0.14, height=0.50)
    obs.mark("lower_pin", (0, low), color=IVORY, z=0.86)
    obs.mark("upper_pin", (width, high), color=BRASS, z=0.86)
    obs.read("width", "upper_pin", "x", width)
    obs.read("bottom", "lower_pin", "y", low)
    obs.read("top", "upper_pin", "y", high)
    obs.text((2.75, 5.30), "SCREEN SECTION  Y / Z", size=0.43, z=0.84)
    obs.text((3.69, 0.42), "FIXED HEIGHT DATUM", size=0.32, z=0.80)
    return obs.plate


def panel_lock(state: dict[str, int]) -> Plate:
    obs = Survey(
        "Top view of the installed screen clamp", (-0.7, 5.2, -2.5, 7.4), theme="linen"
    )
    obs.axis("x", 0, 5)
    obs.axis("y", -2, 7)
    x, seat, width = (state[field] for field in ("plane", "seat", "width"))
    obs.segment((x, -1.55), (x, 6.42), WOOD, width=0.55, height=0.52)
    for other in (-1, 3):
        obs.rect((x, other), (0.62, 0.47), STEEL, height=0.26, foot=0.43)
    obs.segment((x, seat), (x, seat + width), STEEL, width=0.24, height=0.81)
    obs.mark("locked", (x, seat), label="SEATED LOCK", color=BRASS, z=1.02)
    obs.read("plane", "locked", "x", x)
    obs.read("seat", "locked", "y", seat)
    obs.mark("emitter", (0, 0), label="EMITTER", color=IVORY, z=0.54)
    obs.text((2.5, 7.05), "MOUNTED SHIELD  X / Y", size=0.37, z=0.82)
    return obs.plate


def plates(state: dict[str, int]) -> list[Plate]:
    spare = Survey(
        "Similar optical head in a cart's round saddle",
        (0, 10, -3, 4),
        theme="limestone",
    )
    spare.rect((4.9, 0.2), (7.3, 4.2), WOOD, height=0.51)
    spare.segment((2.3, -0.9), (7.1, 2.1), TEAL, width=0.51, height=0.82)
    spare.mark("lens", (7.1, 2.1), label="LENS", z=0.89)
    spare.text((4.94, 3.21), "PARKED OPTICAL HEAD", size=0.44, z=1.15)
    for y in (-1.22, 1.34):
        spare.plate.disk(spare.xy(3.41, y), 0.25, STEEL, z=0.86)
    return [
        head(state, False),
        head(state, True),
        reflectors(state, False),
        reflectors(state, True),
        spare.plate,
        panel_section(state),
        panel_lock(state),
    ]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(NAMES, worlds, lambda variant: plates(worlds[variant]), answer)

"""Frozen survey geometry for runoff from the offset shed ridge."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.room_survey import (
    BRASS,
    RUST,
    STEEL,
    STONE,
    TEAL,
    WOOD,
    Survey,
)
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout

CASE_ID = "off_axis_roof_gutters"
TITLE = "Runoff from the offset shed ridge"
QUESTION = (
    "Upper-roof runoff goes downhill perpendicular to its level ridge. Only fitted pipes "
    "carry it onto the lower awning, where it runs straight downhill. "
    "Which marks feed the teal downspout? Choose all that apply."
)
OPTIONS = {"A": "Mark A", "B": "Mark B", "C": "Mark C", "D": "Mark D"}
QUERY = "room_off_axis_roof_gutters"
NAMES = (
    "r0",
    "r1",
    "gutterx",
    "guttery",
    "ax",
    "ay",
    "bx",
    "by",
    "cx",
    "cy",
    "dx",
    "dy",
    "north_y",
    "gold_x",
    "gold_y",
    "silver_x",
    "silver_y",
    "sink_y",
    "z0",
    "z_east",
    "z_north",
)
BASE = {
    "r0": 1,
    "r1": 5,
    "gutterx": 8,
    "guttery": 3,
    "ax": 1,
    "ay": 2,
    "bx": 4,
    "by": 4,
    "cx": 7,
    "cy": 3,
    "dx": 6,
    "dy": 2,
    "north_y": 6,
    "gold_x": 1,
    "gold_y": 4,
    "silver_x": 7,
    "silver_y": 4,
    "sink_y": 0,
    "z0": 10,
    "z_east": 2,
    "z_north": 16,
}
TWIN = BASE | {"z_east": 18}
CONTROLS = {
    name: (BASE | changes, label)
    for name, changes, label in [
        ("ridge_moved", {"r0": 2, "r1": 6}, ""),
        ("west_cap_moved", {"r0": 3}, ""),
        ("east_cap_moved", {"r1": 3}, "BC"),
        ("mark_a_moved", {"ax": 2, "ay": 3}, "AB"),
        ("gold_gutter_moved_south", {"north_y": 0}, "D"),
        ("silver_drop_nearer", {"silver_x": 2}, "BC"),
        ("trough_north", {"sink_y": 6}, ""),
        ("crossfall_reversed", {"z_east": 18}, "C"),
    ]
}
SILVER = (171, 180, 187)


def first_eave(s: dict[str, int], x: int, y: int) -> str:
    origin, rise = s["r0"], s["r1"] - s["r0"]
    sign = 8 * (y - origin) - rise * x
    if sign > 0:
        north_lag = rise * (6 - y) - 8 * x
        return "north" if north_lag < 0 else "west" if north_lag > 0 else ""
    if sign < 0:
        east_lag = 8 * (8 - x) - rise * y
        return "east" if east_lag < 0 else "south" if east_lag > 0 else ""
    return ""


def feeds_sink(s: dict[str, int], x: int, y: int) -> bool:
    dx = 6 * (s["z0"] - s["z_east"])
    dy = 8 * (s["z0"] - s["z_north"])
    toward_y = 0 if dy < 0 else 6
    if dy == 0 or toward_y != s["sink_y"]:
        return False
    reach_x = 8 - x if dx >= 0 else x
    return abs(dx) * abs(toward_y - y) < abs(dy) * reach_x


def answer(s: dict[str, int]) -> str:
    feeds = []
    if s["north_y"] in (0, 6):
        feeds.append(
            ("north" if s["north_y"] == 6 else "south", s["gold_x"], s["gold_y"])
        )
    if s["gutterx"] == 8 or s["guttery"] == 0:
        feeds.append(
            ("east" if s["gutterx"] == 8 else "south", s["silver_x"], s["silver_y"])
        )
    out = ""
    for k in "abcd":
        x, y = s[k + "x"], s[k + "y"]
        eave = first_eave(s, x, y)
        if any(side == eave and feeds_sink(s, px, py) for side, px, py in feeds):
            out += k.upper()
    return out


def ridge(s: dict[str, int], right: bool) -> Plate:
    obs = Survey(
        "East ridge cap keyed to the shed eave"
        if right
        else "West ridge cap at its fixed height",
        (4.6, 8.8, -0.76, 6.88) if right else (-0.76, 3.4, -0.76, 6.88),
        theme="slate",
    )
    obs.axis("y", 0, 6)
    x = 8 if right else 0
    h = s["r1" if right else "r0"]
    inward = -1.65 if right else 1.65
    lo, hi = (max(4.73, x - 2.99), x) if right else (x, min(3.25, x + 2.99))
    obs.rect(((lo + hi) / 2, 3), (hi - lo, 6), WOOD, height=0.14)
    for y in (0.22, 1.16, 2.12, 3.08, 4.04, 4.99, 5.85):
        obs.segment((lo, y), (hi, y), STONE, width=0.048, height=0.47)
    obs.segment(
        (x, h),
        (x + inward, h + inward * (s["r1"] - s["r0"]) / 8),
        BRASS,
        width=0.19,
        height=0.61,
    )
    obs.mark("ridge", (x, h), color=BRASS, z=0.69)
    obs.read("r1" if right else "r0", "ridge", "y", h)
    obs.text((x + inward * 0.45, 0.32), "X=" + str(x), size=0.36, z=0.57)
    return obs.plate


def marks(s: dict[str, int]) -> Plate:
    obs = Survey(
        "Four rain start marks on the board roof",
        (-0.75, 8.75, -0.75, 6.75),
        theme="clay",
    )
    obs.axis("x", 0, 8)
    obs.axis("y", 0, 6)
    obs.rect((4, 3), (8, 6), WOOD, height=0.12)
    for x in (1, 2, 3, 4, 5, 6, 7):
        obs.segment((x, 0.02), (x, 5.98), STONE, width=0.043, height=0.37)
    for k, color in zip("abcd", (RUST, BRASS, TEAL, (119, 91, 153)), strict=True):
        x, y = s[k + "x"], s[k + "y"]
        obs.mark(k, (x, y), color=color, label=k.upper(), z=0.53)
        obs.read(k + "x", k, "x", x)
        obs.read(k + "y", k, "y", y)
    return obs.plate


def gutters(s: dict[str, int]) -> Plate:
    obs = Survey(
        "In-use gutter bracket layout and both downturned pipes",
        (-0.84, 8.84, -0.84, 6.84),
        theme="linen",
    )
    obs.axis("x", 0, 8)
    obs.axis("y", 0, 6)
    x, y = s["gutterx"], s["guttery"]
    obs.rect((4, 3), (8, 6), WOOD, height=0.17)
    north_y = s["north_y"]
    obs.segment((0, north_y), (8, north_y), STEEL, width=0.24, height=0.53)
    if x == 8:
        obs.segment((8, 0), (8, 6), STEEL, width=0.24, height=0.53)
    else:
        obs.segment((0, 0), (8, 0), STEEL, width=0.24, height=0.53)
    for i in range(4):
        bracket_y = north_y - 0.11 if north_y == 6 else north_y + 0.11
        obs.rect((1 + 2 * i, bracket_y), (0.24, 0.42), TEAL, height=0.08, foot=0.57)
        mount = (7.94, 0.75 + 1.5 * i) if x == 8 else (1 + 2 * i, 0.05)
        obs.rect(mount, (0.25, 0.42), TEAL, height=0.08, foot=0.57)
    obs.mark(
        "gold",
        (3.75, north_y),
        color=BRASS,
        label="GOLD PIPE",
        z=0.69,
        label_offset=(-0.05, -0.43),
    )
    obs.read("north_y", "gold", "y", north_y)
    obs.mark(
        "coupler",
        (x, y),
        color=SILVER,
        label="SILVER PIPE",
        z=0.66,
        label_offset=(-0.48, 0.27),
    )
    obs.read("gutterx", "coupler", "x", x)
    obs.read("guttery", "coupler", "y", y)
    return obs.plate


def lower_plan(s: dict[str, int]) -> Plate:
    obs = Survey(
        "Receiving awning plan and teal downspout",
        (-0.86, 8.86, -0.88, 7.0),
        theme="linen",
    )
    obs.axis("x", 0, 8)
    obs.axis("y", 0, 6)
    obs.rect((4, 3), (8, 6), WOOD, height=0.19)
    for x in (2, 4, 6):
        obs.segment((x, 0), (x, 6), STONE, width=0.04, height=0.46)
    for key, paint in (("gold", BRASS), ("silver", SILVER)):
        x, y = (s[key + axis] for axis in ("_x", "_y"))
        obs.rect((x, y), (0.47, 0.39), STEEL, height=0.30)
        obs.mark(
            key,
            (x, y),
            color=paint,
            label=key.upper() + " DROP",
            z=0.77,
            label_offset=(0, 0.32),
        )
        obs.read(key + "_x", key, "x", x)
        obs.read(key + "_y", key, "y", y)
    sink_y = s["sink_y"]
    obs.segment((0, sink_y), (8, sink_y), TEAL, width=0.33, height=0.58)
    obs.rect((4, sink_y), (0.8, 0.57), TEAL, height=0.22, foot=0.58)
    obs.mark(
        "sink",
        (4, sink_y),
        color=TEAL,
        label="TEAL DOWNSPOUT",
        z=0.87,
        label_offset=(0, 0.38),
    )
    obs.read("sink_y", "sink", "y", sink_y)
    obs.text((4, 6.52), "LOWER AWNING  X / Y", size=0.39, z=0.71)
    return obs.plate


def lower_levels(s: dict[str, int]) -> Plate:
    obs = Survey(
        "Three support elevations against one common datum",
        (-1, 21, -1.5, 24.3),
        theme="slate",
    )
    obs.axis("y", 0, 22)
    base, east, north = (s[field] for field in ("z0", "z_east", "z_north"))
    obs.segment((2.9, 0), (18.4, 0), STONE, width=0.19, height=0.54)
    obs.segment((11, base), (3.6, north), WOOD, width=0.32, height=0.56)
    obs.segment((11, base), (17.8, east), WOOD, width=0.32, height=0.56)
    for field, x, level, label, paint in (
        ("z0", 11, base, "ORIGIN", BRASS),
        ("z_east", 17.8, east, "EAST END  +X", SILVER),
        ("z_north", 3.6, north, "NORTH END  +Y", TEAL),
    ):
        obs.segment((x, 0), (x, level), STEEL, width=0.21, height=0.42)
        obs.mark(
            field,
            (x, level),
            color=paint,
            label=label,
            z=0.76,
            label_offset=(0.05, 0.24),
        )
        obs.read(field, field, "y", level)
    obs.text((10.7, 22.96), "LOWER AWNING HEIGHTS", size=0.43, z=0.72)
    obs.text((10.1, -0.91), "COMMON HEIGHT DATUM", size=0.36, z=0.60)
    return obs.plate


def plates(s: dict[str, int]) -> list[Plate]:
    spare = Survey(
        "An unmounted soffit trough on service stands",
        (-0.75, 8.75, -0.85, 6.85),
        theme="slate",
    )
    spare.rect((4, 3), (6, 2.1), WOOD, height=0.48)
    spare.segment((1.65, 3), (6.35, 3), STEEL, width=0.31, height=0.92)
    for x in (1.7, 6.3):
        spare.rect((x, 3), (0.31, 0.77), STONE, height=0.25, foot=0.73)
    return [
        ridge(s, False),
        ridge(s, True),
        marks(s),
        gutters(s),
        spare.plate,
        lower_plan(s),
        lower_levels(s),
    ]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(NAMES, worlds, lambda variant: plates(worlds[variant]), answer)

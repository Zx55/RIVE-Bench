"""Indexed working geometry and separate photographed registration views."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    BRASS,
    CREAM,
    ORIGIN,
    UNIT,
    Plate,
    layout,
)
from spatial_benchmark.dataset.authoring.survey_exhibit.survey_features import Axis
from spatial_benchmark.dataset.authoring.workshop_fixture.marking import (
    ALLOY,
    AMBER,
    BLUE,
    IRON,
    RED,
    TEAL,
    WOOD,
    arrow,
    rail,
    tag,
)

CASE_ID = "staged_spillway_basin_graph"
TITLE = "Staged spillway basins"
QUERY = CASE_ID
QUESTION = (
    "As water is added slowly to the initially empty inlet, which basins receive water before it overflows? Water can cross each sill only in the marked direction."
    + " Select all that apply. One or more may be correct."
)
OPTIONS = {letter: f"Basin {letter}" for letter in "ABCD"}

EDGES = {
    "sk": "SK",
    "sj": "SJ",
    "ja": "JA",
    "jb": "JB",
    "jd": "JD",
    "kc": "KC",
    "bd": "BD",
    "kb": "KB",
}
FIELDS = (*EDGES, "feed", "check", "feed_forward", "check_forward", "limit")
BASE = dict(zip(FIELDS, (8, 2, 7, 4, 9, 6, 8, 3, 3, 1, 1, 1, 15), strict=True))
TWIN = BASE | {"check_forward": 0}
CONTROLS = {
    "reverse_only_feed": (BASE | {"feed_forward": 0}, "AB"),
    "omit_both_mounted_sills": (BASE | {"feed": 8, "check": 8}, "AB"),
    "inlet_high_crest": (BASE | {"limit": 19}, "ABCD"),
    "lower_right_basin_lip": (BASE | {"bd": 6}, "ABCD"),
    "high_left_basin_lip": (BASE | {"ja": 8}, "BC"),
    "strict_at_overflow": (BASE | {"limit": 14}, "BC"),
}


def answer(s: dict[str, int]) -> str:
    sills = [
        *((edge, s[key]) for key, edge in EDGES.items()),
        ("JK" if s["feed_forward"] else "KJ", s["feed"]),
        ("DJ" if s["check_forward"] else "JD", s["check"]),
    ]
    early = [edge for edge, crest in sills if 2 * crest < s["limit"]]

    seen = {"S"}
    for _ in range(6):
        seen |= {target for origin, target in early if origin in seen}

    return "".join(basin for basin in "ABCD" if basin in seen)


def bank(s: dict[str, int], east: bool) -> Plate:
    plate = Plate(
        "Right bank channels" if east else "Inlet and left bank channels", 20, 15
    )
    tag(
        plate,
        (0, 6.35),
        "RIGHT BANK / ONE-WAY SILLS" if east else "INLET AND LEFT BANK",
        size=0.47,
    )
    nodes = (
        {"K": (-5.4, 2.05), "C": (5.5, 4.72), "D": (6.6, 1.6), "B": (3.1, -0.82)}
        if east
        else {
            "S": (-6.9, 1.6),
            "J": (-2.89, 2.80),
            "K": (-2.89, -1.70),
            "A": (5.8, 4.35),
            "B": (5.8, 2.66),
            "D": (5.8, 0.25),
        }
    )
    keys = FIELDS[5:8] if east else FIELDS[:5]
    for i, key in enumerate(keys):
        a, b = EDGES[key]
        p, q = nodes[a], nodes[b]

        def f(t: float) -> tuple[float, float]:
            return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)

        plate.strip(p, q, ALLOY, width=0.65, z=0.27)
        plate.strip(p, q, BLUE, width=0.37, z=0.33)
        mid = f(0.68)
        plate.rect(mid, (0.26, 0.44), BRASS, depth=0.16, z=0.41)
        arrow(plate, f(0.31), f(0.58), CREAM, width=0.08, z=0.40)
        col = i % 2
        row = i // 2
        oy = -2.98 - 1.25 * row
        sx = -6.92 + 8.83 * col
        cal = Axis(key, "x", sx, oy, 0.62, 10)
        cal.draw(plate, z=0.41)
        cal.read(plate, key, s[key], oy + 0.51, BRASS, z=0.49)
        tag(plate, (sx - 0.82, oy), a + "→" + b, size=0.29)
    for a, p in nodes.items():
        plate.disk(p, 0.47, BLUE, z=0.37)
        plate.disk(p, 0.38, TEAL if a in "JK" else IRON, z=0.44)
        tag(plate, (p[0], p[1] + 0.65), a, size=0.47)
    return plate


def mounted_sill(
    plate: Plate,
    state: dict[str, int],
    key: str,
    end_names: str,
    y: float,
    label: str,
) -> None:
    left, right = -6.15, 6.15
    plate.strip((left, y), (right, y), ALLOY, width=1.00, z=0.24)
    plate.strip((left, y), (right, y), BLUE, width=0.70, z=0.33)
    for x, name in zip((left, right), end_names, strict=True):
        tag(plate, (x, y + 0.87), name, size=0.62)
        pin_x = x - 0.53 if x > 0 else x + 0.53
        plate.disk((pin_x, y - 0.66), 0.17, BRASS, z=0.46)
    tag(plate, (0, y + 0.88), label, size=0.34)

    direction = key + "_forward"
    tip_y = y + 0.11
    axis = Axis(direction, "x", -4.67, y - 0.20, 9.34, 1)
    plate.stud(direction + "0", axis.point(0), ORIGIN, radius=0.10, z=0.45)
    plate.stud(direction + "n", axis.point(1), UNIT, radius=0.10, z=0.45)
    arrow(
        plate,
        axis.point(1 - state[direction], tip_y),
        axis.point(state[direction], tip_y),
        CREAM,
        width=0.12,
        z=0.43,
    )
    plate.stud(
        direction,
        axis.point(state[direction], tip_y),
        AMBER,
        radius=0.10,
        z=0.49,
    )
    plate.measuring(
        direction,
        direction,
        direction + "0",
        direction + "n",
        axis="x",
        units=1,
        value=state[direction],
    )

    rail(
        plate,
        key,
        y - 1.21,
        ((key, state[key], AMBER),),
        label="",
        start=-1.71,
        pitch=0.60,
        count=10,
    )
    tag(plate, (-3.92, y - 1.21), f"CREST {state[key]}", size=0.40)


def head(state: dict[str, int]) -> Plate:
    plate = Plate("Mounted interbank sills and inlet overflow", 19, 13)
    tag(plate, (0, 5.45), "INSTALLED INTERBANK SILLS", size=0.54)
    mounted_sill(plate, state, "feed", "JK", 2.78, "FEED SILL")
    mounted_sill(plate, state, "check", "DJ", -1.02, "LOW CHECK LIP")
    rail(
        plate,
        "limit",
        -4.27,
        (("limit", state["limit"], AMBER),),
        label="",
        start=-1.71,
        pitch=0.46,
        count=18,
    )
    tag(
        plate,
        (-4.44, -4.27),
        f"INLET OVERFLOW {state['limit'] / 2:g}",
        size=0.36,
    )
    tag(
        plate,
        (0, -5.52),
        "COMMON DATUM   /   BANK TICK = 1   /   OVERFLOW TICK = 0.5",
        size=0.30,
    )
    return plate


def parked_spillway() -> Plate:
    plate = Plate("Parked bench spillway and dry control caps", 17, 11)
    tag(plate, (0, 4.23), "DETACHED TEST SPILLWAY", size=0.52)
    plate.rect((0, 0.07), (13.0, 6.27), WOOD, depth=0.27, z=0.18)
    for x, y in ((-4.0, 0.61), (4.05, -1.16)):
        plate.disk((x, y), 1.18, BLUE, z=0.31)
        plate.disk((x, y), 0.82, IRON, z=0.38)
        plate.rect((x, y - 1.43), (0.62, 0.62), AMBER, depth=0.41, z=0.39)
    plate.strip((-3.92, 0.60), (4.03, -1.18), ALLOY, width=0.64, z=0.40)
    plate.strip((-3.92, 0.60), (4.03, -1.18), BLUE, width=0.33, z=0.45)
    arrow(
        plate,
        (-2.38, 0.25),
        (1.92, -0.71),
        CREAM,
        width=0.08,
        z=0.50,
    )
    plate.rect((0.67, -0.42), (0.61, 0.65), RED, depth=0.36, z=0.52)
    tag(plate, (0.10, 1.38), "TEST CAP / SQUARE FEET", size=0.33)
    return plate


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(
        FIELDS,
        worlds,
        lambda v: [
            bank(worlds[v], False),
            bank(worlds[v], True),
            head(worlds[v]),
            parked_spillway(),
        ],
        answer,
    )

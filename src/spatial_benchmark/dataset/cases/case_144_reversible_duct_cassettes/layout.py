"""Indexed working geometry and separate photographed registration views."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout
from spatial_benchmark.dataset.authoring.survey_exhibit.survey_features import Axis
from spatial_benchmark.dataset.authoring.workshop_fixture.marking import (
    AMBER,
    BLACK,
    BLUE,
    COLORS,
    IRON,
    RED,
    TEAL,
    WOOD,
    tag,
)

CASE_ID = "reversible_duct_cassettes"
TITLE = "Reversible duct cassettes"
QUERY = CASE_ID
QUESTION = "With both teal inlets feeding the mounted cassettes, which outlets receive air? Select all that apply."
OPTIONS = {letter: f"Outlet {letter}" for letter in "ABCD"}

BRIDGE_ROUTES = ((0, 1, 2, 3), (3, 2, 1, 0))
ROUTE_FIELDS = tuple(f"r{key}{i}" for key in range(2) for i in range(4))
FIELDS = (
    "blank",
    *(f"{prefix}{i}" for prefix in "lpq" for i in range(4)),
    "key",
    *ROUTE_FIELDS,
)
BASE = dict(
    zip(
        FIELDS,
        (
            2,
            1,
            0,
            1,
            0,
            2,
            0,
            3,
            1,
            3,
            1,
            0,
            2,
            1,
            *(3 - route for core in BRIDGE_ROUTES for route in core),
        ),
        strict=True,
    )
)
TWIN = BASE | {"key": 0}
CONTROLS = {
    "use_other_bridge": (TWIN, "C"),
    "interface_unplugged": (BASE | {"blank": 4}, "BD"),
    "alternate_intake": (BASE | {"p2": 1, "p3": 3}, "A"),
    "alternate_outlet": (BASE | {"q0": 1, "q1": 3}, "B"),
    "changed_core": (
        BASE | dict(zip(ROUTE_FIELDS[4:], range(3, -1, -1), strict=True)),
        "C",
    ),
}


def answer(s: dict[str, int]) -> str:
    live = [s[f"p{i}"] for i in range(4) if s[f"l{i}"]]
    key = s["key"]
    bridged = [3 - s[f"r{key}{j}"] for j in live if j != s["blank"]]
    out = {s[f"q{i}"] for i in bridged}
    return "".join(a for i, a in enumerate("ABCD") if i in out)


def machine(s: dict[str, int], inlet: bool) -> Plate:
    plate = Plate(
        "Mounted first duct cassette" if inlet else "Mounted final cassette", 20, 15
    )
    tag(plate, (0, 6.35), "INTAKE CASSETTE" if inlet else "OUTLET CASSETTE", size=0.51)
    y = [3.65, 1.95, 0.25, -1.45]
    key = "p" if inlet else "q"
    for i, col in enumerate(COLORS):
        j = s[key + str(i)]
        z = 0.27 + i * 0.11
        p, q = (-7.20, y[i]), (7.22, y[j])
        plate.strip(p, (-3.39, y[i]), IRON, width=0.75, z=z)
        plate.strip((-3.39, y[i]), (3.63, y[j]), IRON, width=0.75, z=z)
        plate.strip((3.63, y[j]), q, IRON, width=0.75, z=z)
        plate.strip(p, (-3.39, y[i]), col, width=0.37, z=z + 0.025)
        plate.strip((-3.39, y[i]), (3.63, y[j]), col, width=0.37, z=z + 0.025)
        plate.strip((3.63, y[j]), q, col, width=0.37, z=z + 0.025)
        plate.disk(p, 0.27, TEAL if inlet and s["l" + str(i)] else IRON, z=0.77)
        plate.disk(q, 0.27, col, z=0.77)
        tag(plate, (p[0] - 0.66, p[1]), str(i + 1), size=0.42)
        tag(plate, (q[0] + 0.67, q[1]), str(j + 1) if inlet else "ABCD"[j], size=0.42)
        column = i % 2
        row = i // 2
        value = j
        cal = Axis(
            key + str(i), "x", -6.80 + 9.22 * column, -2.35 - 1.36 * row, 0.80, 3
        )
        cal.draw(plate, z=0.37)
        cal.read(plate, key + str(i), value, cal.fixed + 0.44, col, z=0.46)
        tag(plate, (cal.start - 0.64, cal.fixed), str(i + 1), size=0.30)
        if inlet:
            flag = Axis("l" + str(i), "x", 2.23 + 1.85 * i, -6.17, 0.57, 2)
            flag.draw(plate, z=0.43)
            flag.read(plate, "l" + str(i), s["l" + str(i)], -5.80, TEAL, z=0.47)
            tag(plate, (flag.start - 0.16, -6.73), str(i + 1), size=0.29)
    tag(plate, (-3.65, -5.73), "SEALED RUNS AT DIFFERENT HEIGHTS", size=0.28)
    if inlet:
        tag(plate, (5.54, -5.18), "TEAL PORTS FED", size=0.31)
    return plate


def landing(s: dict[str, int]) -> Plate:
    plate = Plate("Shared keyed intermediate blanking plate", 18, 11)
    tag(plate, (0, 4.3), "SHARED MIDDLE LANDING", size=0.52)
    cal = Axis("blank", "x", -5.25, -1.8, 2.3, 4)
    for i in range(4):
        x = cal.point(i)[0]
        plate.disk((x, 0.65), 0.58, IRON, z=0.39)
        plate.disk((x, 0.65), 0.45, RED if s["blank"] == i else BLACK, z=0.43)
        tag(plate, (x, 1.46), str(i + 1), size=0.41)
    cal.draw(plate, z=0.46)
    cal.read(plate, "blank", s["blank"], -1.08, RED, z=0.49)
    tag(plate, (0, -3.0), "RED FITTED CAP SEALS ONE PASSAGE", size=0.34)
    return plate


def bridge_key(plate: Plate, center: tuple[float, float], key: int, z: float) -> None:
    if key == 0:
        plate.disk(center, 0.40, AMBER, z=z)
    else:
        plate.rect(center, (0.69, 0.69), AMBER, depth=0.15, z=z)


def bridge_cores(s: dict[str, int]) -> Plate:
    plate = Plate("Cutaway samples of the two keyed bridge cores", 24, 16)
    tag(plate, (0, 6.82), "BRIDGE CORE CUTAWAYS", size=0.53)
    for key in range(2):
        floor = 3.70 - 7.10 * key
        rows = [floor + offset for offset in (1.92, 0.64, -0.64, -1.92)]
        plate.rect((0, floor), (17.2, 5.62), WOOD, depth=0.19, z=0.16)
        bridge_key(plate, (10.10, floor), key, 0.71)
        cal = Axis(f"core{key}", "y", rows[-1], 8.76, 1.28, 3)
        cal.draw(plate, z=0.61)
        for i in range(4):
            datum = f"r{key}{i}"
            j = 3 - s[datum]
            start_y, end_y = rows[i], rows[j]
            z = 0.34 + i * 0.12
            path = ((-6.95, start_y), (-4.15, start_y), (4.15, end_y), (6.95, end_y))
            color = COLORS[i]
            for a, b in zip(path[:-1], path[1:], strict=True):
                plate.strip(a, b, IRON, width=0.60, z=z)
                plate.strip(a, b, color, width=0.32, z=z + 0.027)
            for x, y, lane in ((-7.77, start_y, i), (7.77, end_y, j)):
                tag(plate, (x, y), str(lane + 1), size=0.40)
            cal.read(plate, datum, s[datum], 6.95, color, z=0.80)
    tag(plate, (-6.15, -6.82), "FROM LANDING", size=0.38)
    tag(plate, (6.15, -6.82), "TO OUTLET CASSETTE", size=0.38)
    return plate


def bridge_mount(s: dict[str, int]) -> Plate:
    plate = Plate("Side of the mounted bridge with its protruding key", 18, 11)
    tag(plate, (0, 4.19), "INSTALLED BRIDGE", size=0.48)
    plate.rect((0, 0.72), (13.1, 4.22), WOOD, depth=0.64, z=0.36)
    for i in range(4):
        y = -0.56 + i * 0.78
        plate.disk((-6.42, y), 0.26, IRON, z=0.67)
        plate.disk((6.42, y), 0.26, IRON, z=0.67)
    tag(plate, (-5.01, 2.03), "LANDING SIDE", size=0.27)
    tag(plate, (4.97, 2.03), "OUTLET SIDE", size=0.27)

    cal = Axis("key", "x", -2.24, -2.63, 4.48, 1)
    for key in range(2):
        x = cal.point(key)[0]
        if key == 0:
            plate.disk((x, -0.02), 0.49, IRON, z=0.69)
        else:
            plate.rect((x, -0.02), (0.93, 0.93), IRON, depth=0.17, z=0.70)
    key = s["key"]
    bridge_key(plate, cal.point(key, -0.02), key, 0.94)
    cal.draw(plate, z=0.68)
    cal.read(plate, "key", key, -0.02, AMBER, z=1.07)
    return plate


def cleaning_cassette() -> Plate:
    plate = Plate("Parked three-port cleaning cassette", 17, 11)
    tag(plate, (0, 4.37), "PARKED FLUSH CASSETTE", size=0.51)
    plate.rect((0, -0.1), (13.9, 6.87), WOOD, depth=0.31, z=0.22)
    for stem in (-1.92, 0.0, 1.92):
        plate.strip((-5.55, stem), (-1.21, stem), IRON, width=0.80, z=0.37)
        plate.strip((-1.21, stem), (3.89, stem + 0.82), IRON, width=0.80, z=0.37)
        plate.strip((-5.55, stem), (-1.21, stem), BLUE, width=0.46, z=0.43)
        plate.strip((-1.21, stem), (3.89, stem + 0.82), BLUE, width=0.46, z=0.43)
        plate.disk((-5.58, stem), 0.48, BLACK, z=0.47)
    plate.strip((3.89, -1.10), (3.89, 2.74), TEAL, width=0.67, z=0.46)
    plate.rect((5.33, -1.71), (0.70, 0.70), AMBER, depth=0.44, z=0.50)
    tag(plate, (4.21, -2.65), "SQUARE CLEANING KEY", size=0.31)
    return plate


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(
        FIELDS,
        worlds,
        lambda v: [
            machine(worlds[v], True),
            landing(worlds[v]),
            bridge_cores(worlds[v]),
            bridge_mount(worlds[v]),
            machine(worlds[v], False),
            cleaning_cassette(),
        ],
        answer,
    )

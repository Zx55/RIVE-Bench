"""Indexed working geometry and its independent photographed datums."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    BRASS,
    CREAM,
    Plate,
    layout,
)
from spatial_benchmark.dataset.authoring.survey_exhibit.survey_features import Axis
from spatial_benchmark.dataset.authoring.workshop_fixture.marking import (
    ALLOY,
    AMBER,
    BLACK,
    BLUE,
    IRON,
    TEAL,
    arrow,
    offcut,
    tag,
)

CASE_ID = "archive_one_way_crossover"
TITLE = "One-way archive crossover"
QUERY = CASE_ID
QUESTION = (
    "Which bays can you reach from both marked entries using only the pictured paths and their permitted directions?"
    + " Select all that apply. One or more may be correct."
)
OPTIONS = {letter: f"Bay {letter}" for letter in "ABCD"}

EDGES = {
    "sj": "SJ",
    "ja": "JA",
    "sc": "SC",
    "jc": "JC",
    "kb": "KB",
    "kd": "KD",
    "tk": "TK",
    "tc": "TC",
}
FIELDS = (*EDGES, "ramp")
BASE = dict.fromkeys(FIELDS, 1) | {"jc": 0, "tc": 0, "ramp": 0}
TWIN = BASE | {"ramp": 1}
CONTROLS = {
    "reversed_ramp": (TWIN, "BD"),
    "south_branch_opened": (BASE | {"jc": 1}, "AC"),
    "north_branch_opened": (BASE | {"tc": 1}, "AC"),
    "guessed_bidirectional_gate": (BASE | {"ramp": 2}, "ABD"),
}


def answer(state: dict[str, int]) -> str:
    edges = [pair for key, pair in EDGES.items() if state[key]]
    if state["ramp"] != 1:
        edges.append("KJ")
    if state["ramp"] != 0:
        edges.append("JK")
    both = []
    for entry in "ST":
        seen = set(entry)
        for _ in range(8):
            seen.update(b for a, b in edges if a in seen)
        both.append(seen)
    return "".join(x for x in "ABCD" if all(x in reached for reached in both))


def drive_mark(
    plate: Plate,
    key: str,
    point: tuple[float, float],
    value: int,
    color: tuple[int, int, int],
    *,
    height: float = 0.3,
    pitch: float = 0.62,
) -> None:
    x, y = point
    axis = Axis(key, "x", x - pitch, y, pitch, 2)
    axis.draw(plate, z=height)
    axis.read(plate, key, value, y + 0.39, color, z=height + 0.07)


def surface(state: dict[str, int], north: bool) -> Plate:
    plate = Plate("Northern route" if north else "Southern route", 17, 12)
    tag(plate, (0, 5.1), "NORTH PASSAGES" if north else "SOUTH PASSAGES", size=0.53)
    nodes = (
        {
            "T": (-6.1, 2.8),
            "K": (-1.7, 2.8),
            "B": (3.8, 3.95),
            "D": (3.8, 0),
        }
        if north
        else {"S": (-6, 0), "J": (-1.7, 0), "A": (3.9, 2.6), "C": (-0.4, -3.25)}
    )
    if north and state["tc"]:
        nodes["C"] = (-4.8, -3.45)
    keys = ("kb", "kd", "tk", "tc") if north else ("sj", "ja", "sc", "jc")
    for i, key in enumerate(keys):
        a, b = EDGES[key]
        if state[key]:
            p, q = nodes[a], nodes[b]
            mid = tuple((v + w) / 2 for v, w in zip(p, q, strict=True))
            plate.strip(p, q, IRON, width=0.96, z=0.17)
            plate.strip(p, q, CREAM, width=0.57, z=0.23)
            arrow(
                plate,
                tuple((3 * v + w) / 4 for v, w in zip(p, q, strict=True)),
                mid,
                BLACK,
                z=0.33,
            )
        drive_mark(plate, key, (-5.9 + i * 3.85, -4.72), state[key], TEAL)
        tag(plate, (-5.9 + i * 3.85, -5.33), f"{a} TO {b}", size=0.30)
    for letter, p in nodes.items():
        col = TEAL if letter in "JK" else BLUE if letter in "ST" else AMBER
        plate.disk(p, 0.48, col, z=0.36)
        tag(plate, (p[0] + 0.14, p[1] + 0.58), letter, size=0.52)
    if north and not state["tc"]:
        plate.rect((-5.79, 0.61), (2.1, 0.36), IRON, depth=0.34, z=0.43)
        tag(plate, (-5.79, -0.15), "END WALL", size=0.29)
    if not north and not state["jc"]:
        plate.rect((0.17, -1.48), (3.3, 0.36), IRON, depth=0.34, z=0.43)
        tag(plate, (0.17, -2.19), "SOLID WALL", size=0.29)
    return plate


def installed(state: dict[str, int]) -> Plate:
    plate = Plate("Installed ramp and raised crossing shown in section", 17, 12)
    tag(plate, (0, 5.04), "GATE ON INSTALLED RAMP", size=0.52)
    plate.strip((-5.7, 1.7), (5.7, 1.7), ALLOY, width=1.15, z=0.23)
    plate.disk((-5.7, 1.7), 0.41, TEAL, z=0.38)
    plate.disk((5.7, 1.7), 0.41, TEAL, z=0.38)
    tag(plate, (-5.6, 2.48), "J", size=0.52)
    tag(plate, (5.6, 2.48), "K", size=0.52)
    if state["ramp"] != 1:
        arrow(plate, (3.1, 1.72), (-3.1, 1.72), BLACK, z=0.38)
    if state["ramp"] != 0:
        arrow(plate, (-3.1, 1.43), (3.1, 1.43), TEAL, z=0.42)
    plate.rect((0, 2.22), (0.39, 0.45), BRASS, depth=0.23, z=0.48)
    plate.strip((-5.7, -2.45), (5.7, -1.62), ALLOY, width=0.36, z=0.31)
    plate.strip((-4.1, -0.55), (4.1, -0.55), BLUE, width=0.36, z=0.34)
    tag(plate, (0, -0.04), "UPPER DECK · NO STAIR", size=0.31)
    tag(plate, (0, -3.03), "RAMP BELOW DECK", size=0.34)
    pitch = 1.65
    drive_mark(plate, "ramp", (0, -4.30), state["ramp"], AMBER, pitch=pitch)
    for x, caption in ((-pitch, "K TO J"), (0, "J TO K"), (pitch, "BOTH")):
        tag(plate, (x, -5.14), caption, size=0.31)
    return plate


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(
        FIELDS,
        worlds,
        lambda v: [
            surface(worlds[v], False),
            surface(worlds[v], True),
            installed(worlds[v]),
            offcut(
                "Parked frame with incompatible square locating key",
                "shaft",
                color=TEAL,
            ),
        ],
        answer,
    )

"""Frozen survey geometry for sight lines across the archive return."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.room_survey import (
    BRASS,
    IVORY,
    RUST,
    STEEL,
    STONE,
    TEAL,
    WOOD,
    Survey,
)
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout

CASE_ID = "archive_return"
TITLE = "Sight lines across the archive return"
QUESTION = "Which marked floor positions have a clear sight line to the white tag that both sighting stands point toward? All eyes and the tag are at the same height. The shelf unit and walls block sight at that height. Choose all that apply."
OPTIONS = {"A": "Position A", "B": "Position B", "C": "Position C", "D": "Position D"}
QUERY = "room_archive_return"
NAMES = ("p", "q", "r", "s", "lo", "hi", "shelf_lo", "shelf_hi")
BASE = {
    "p": 2,
    "q": 6,
    "r": 18,
    "s": 14,
    "lo": 8,
    "hi": 12,
    "shelf_lo": 11,
    "shelf_hi": 14,
}
TWIN = BASE | {"q": 4, "s": 12}
CONTROLS = {
    name: (BASE | changes, label)
    for name, changes, label in [
        ("shelf_absent", {"shelf_hi": 10, "shelf_lo": 9}, "BC"),
        ("wider_opening", {"hi": 13}, "BD"),
    ]
}


def answer(state: dict[str, int]) -> str:
    p, q, r, s, lo, hi, shelf_lo, shelf_hi = (state[key] for key in NAMES)
    d = q - p - s + r
    if d <= 0:
        return ""
    xn = r - p
    yn = p * d + (q - p) * xn
    result = ""
    for letter, y in zip("ABCD", (2, 6, 14, 18), strict=True):
        scale = 7 * d + xn
        door = y * scale + 6 * (yn - y * d)
        shelf = y * scale + 4 * (yn - y * d)
        if (
            lo * scale < door < hi * scale
            and not shelf_lo * scale <= shelf <= shelf_hi * scale
        ):
            result += letter
    return result


def bearing(title: str, rear: int, front: int, fields: tuple[str, str], hue) -> Plate:
    room = Survey(title, (6.5, 10.0, 0.5, 9.5), theme="linen")
    room.axis("y", 2, 18, values_per_tick=2)
    a, b = (8, rear / 2), (9, front / 2)
    room.segment(a, b, hue, width=0.43, height=0.3)
    room.accent(a, STEEL, radius=0.28)
    room.accent(b, WOOD, radius=0.25)
    room.mark("eye", a, color=BRASS, label="EYE")
    room.mark("aperture", b, label="OPEN")
    room.read(fields[0], "eye", "y", rear, ticks=2)
    room.read(fields[1], "aperture", "y", front, ticks=2)
    room.text((8, 0.7), "8")
    room.text((9, 0.7), "9")
    return room.plate


def approach(state: dict[str, int]) -> Plate:
    room = Survey("Archive floor marks, shelf end and jamb", (0.1, 7.75, 0, 10))
    room.axis("y", 0, 20, values_per_tick=2)
    lo, hi = state["lo"] / 2, state["hi"] / 2
    m, n = state["shelf_lo"] / 2, state["shelf_hi"] / 2
    room.wall((7, 0), (7, lo), STEEL)
    room.wall((7, hi), (7, 10), STEEL)
    room.wall((5, m), (5, n), WOOD, height=0.9)
    for key, x, y in (
        ("lo", 7, lo),
        ("hi", 7, hi),
        ("shelf_lo", 5, m),
        ("shelf_hi", 5, n),
    ):
        room.mark(key, (x, y), color=TEAL, z=1.17)
        room.read(key, key, "y", state[key], ticks=2)
    for letter, y in zip("ABCD", (1, 3, 7, 9), strict=True):
        room.accent((1, y), RUST, radius=0.24)
        room.text((1.5, y), letter, size=0.38)
    for x in (1, 5, 7):
        room.text((x, 0.33), str(x))
    room.rect((3, 1), (1.17, 0.55), STONE, height=0.48)
    room.rect((3.2, 8.95), (1.24, 0.5), WOOD, height=0.54)
    return room.plate


def plates(state: dict[str, int]) -> list[Plate]:
    foil = Survey(
        "Reading alcove with amber desk loupe", (0.2, 6.8, 0, 5), theme="clay"
    )
    foil.rect((3.5, 2.5), (3.6, 1.2), WOOD, height=0.48)
    foil.segment((2.8, 2.4), (4.5, 2.55), RUST, width=0.41, height=0.8)
    foil.accent((4.5, 2.55), IVORY, radius=0.2)
    foil.mark("inspection_eye", (2.8, 2.4), color=BRASS, label="EYE", z=0.86)
    foil.mark("inspection_open", (4.5, 2.55), color=IVORY, label="OPEN", z=0.86)
    for x, y in ((2.85, 2.05), (4.25, 2.2), (4.55, 2.87)):
        foil.rect((x, y), (0.26, 0.17), STEEL, height=0.21, foot=0.71)
    return [
        approach(state),
        bearing(
            "Teal eye cup and open aperture", state["p"], state["q"], ("p", "q"), TEAL
        ),
        bearing(
            "Rust eye cup and open aperture", state["r"], state["s"], ("r", "s"), RUST
        ),
        foil.plate,
    ]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(NAMES, worlds, lambda variant: plates(worlds[variant]), answer)

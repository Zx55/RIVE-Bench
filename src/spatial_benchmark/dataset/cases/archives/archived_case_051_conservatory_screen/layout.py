"""Frozen survey geometry for sight lines past a folded greenhouse screen."""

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

CASE_ID = "conservatory_screen"
TITLE = "Sight lines past a folded greenhouse screen"
QUESTION = "Which marked eye positions can see the white tag past the door and the latched screen? The screen and jamb rise above the eyes and tag, which are all at one height. Choose all that apply."
OPTIONS = {"A": "Eye A", "B": "Eye B", "C": "Eye C", "D": "Eye D"}
QUERY = "room_conservatory_screen"
NAMES = ("latch_x", "latch_y", "door_lo", "door_hi", "tag")
BASE = {"latch_x": 10, "latch_y": 0, "door_lo": -6, "door_hi": 8, "tag": 0}
TWIN = BASE | {"door_lo": -8}
CONTROLS = {
    name: (BASE | changes, label)
    for name, changes, label in [
        ("wider_jamb", {"door_lo": -8}, "ABD"),
        ("other_latch", {"latch_x": 6, "latch_y": -2}, "D"),
        ("tag_offset", {"tag": 3}, "D"),
    ]
}


def answer(state: dict[str, int]) -> str:
    lx, ly, lower, upper, target = (state[key] for key in NAMES)
    output = ""
    for letter, y in zip("ABCD", (-9, -3, 3, 9), strict=True):
        door = 4 * y + target
        f1 = 6 * (y + target) - 36
        f2 = (12 - lx) * y + lx * target - 12 * ly
        if 5 * lower < door < 5 * upper and f1 * f2 > 0:
            output += letter
    return output


def marked_hall(state: dict[str, int]) -> Plate:
    floor = Survey(
        "Conservatory approach and finite door jamb",
        (-1, 4, -10, 10),
        theme="limestone",
    )
    floor.axis("y", -9, 9)
    for letter, y in zip("ABCD", (-9, -3, 3, 9), strict=True):
        floor.accent((0, y), RUST)
        floor.text((0.48, y), letter, size=0.34)
    a, b = state["door_lo"], state["door_hi"]
    floor.wall((2.4, -10), (2.4, a), STEEL)
    floor.wall((2.4, b), (2.4, 10), STEEL)
    for key, y in (("door_lo", a), ("door_hi", b)):
        floor.mark(key, (2.4, y), color=BRASS, z=1.08)
        floor.read(key, key, "y", y)
    floor.text((2.4, 0.2), "X=2.4", size=0.28, z=1.33)
    floor.text((0, -9.7), "X=0", size=0.30, z=0.7)
    return floor.plate


def screen(state: dict[str, int]) -> Plate:
    room = Survey(
        "Installed square latch and fixed pivot", (4.5, 11.0, -3.0, 4.0), theme="clay"
    )
    room.axis("x", 5, 10)
    room.axis("y", -2, 3)
    hinge = (6, 3)
    latch = state["latch_x"], state["latch_y"]
    for pad in ((10, 0), (6, -2)):
        room.rect(pad, (0.34, 0.34), STONE, height=0.18)
    room.segment(hinge, latch, STEEL, width=0.39, height=0.46)
    for j in range(1, 10):
        k = j / 10
        center = tuple(a + k * (b - a) for a, b in zip(hinge, latch, strict=True))
        room.rect(center, (0.105, 0.105), TEAL, height=0.21, foot=0.46)
    room.mark("latched", latch, color=BRASS, size=0.13, z=0.58)
    room.mark("pivot", hinge, color=TEAL, z=0.58)
    room.read("latch_x", "latched", "x", state["latch_x"])
    room.read("latch_y", "latched", "y", state["latch_y"])
    room.text((6.13, 3.64), "PIVOT X=6", size=0.24, z=0.78)
    room.text((9.91, -0.53), "LATCH X=" + str(state["latch_x"]), size=0.24, z=0.78)
    return room.plate


def plates(state: dict[str, int]) -> list[Plate]:
    far = Survey(
        "White tag in the indexed display bay", (9, 13.5, -3.6, 4), theme="slate"
    )
    far.axis("y", -3, 3)
    dy = state["tag"]
    far.rect((12.6, dy), (1.0, 0.8), WOOD, height=0.61)
    far.mark("tag", (12, dy), color=IVORY, z=0.52)
    far.text((11.49, -2.68), "X=12", size=0.42, z=0.75)
    far.segment((12, dy - 0.03), (12, -3.4), IVORY, width=0.042, height=0.43)
    far.read("tag", "tag", "y", dy)
    foil = Survey(
        "Unmounted screen on the round-shoe rack", (4, 11, -3, 4), theme="clay"
    )
    foil.rect((7.5, 0.0), (5.3, 2.1), WOOD, height=0.46)
    foil.segment((5.3, 0.7), (9.3, -0.65), STEEL, width=0.39, height=0.82)
    foil.accent((9.3, -0.65), RUST, radius=0.23)
    return [marked_hall(state), screen(state), far.plate, foil.plate]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(NAMES, worlds, lambda variant: plates(worlds[variant]), answer)

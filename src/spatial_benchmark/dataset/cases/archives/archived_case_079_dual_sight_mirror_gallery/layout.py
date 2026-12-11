"""Dressed orthographic source surveys for the frozen spatial case."""

from spatial_benchmark.dataset.authoring.room_survey import (
    BRASS,
    IVORY,
    RUST,
    STEEL,
    TEAL,
    WOOD,
    Survey,
)
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout
from spatial_benchmark.dataset.authoring.workshop_fixture.marking import COLORS

CASE_ID = "dual_sight_mirror_gallery"
QUERY = "room_dual_sight_mirror_gallery"
TITLE = "Two reflected sightlines to a gallery label"
QUESTION = "Which stations can see the blue label directly through the divider? Both sight guides were aimed at its reflection in their installed mirrors. All sightlines are level. Choose all that apply."
OPTIONS = {c: f"Station {c}" for c in "ABCD"}


NAMES = ("aim_y", "aim_x", "gap0", "gap1", "gap2", "gap3", *"ABCD")
BASE = dict(zip(NAMES, (4, 8, 0, 4, 10, 17, -12, 0, 8, 20), strict=True))
TWIN = BASE | {"aim_x": 16}
CONTROLS = {"moved_north_guide": (TWIN, "B")}


def answer(state: dict[str, int]) -> str:
    tx, ty = state["aim_x"], state["aim_y"]
    result = ""
    for c in "ABCD":
        q = (tx - 3) * state[c] + 6 * ty
        if any(
            state["gap" + a] * tx < q < state["gap" + b] * tx
            for a, b in zip("02", "13", strict=True)
        ):
            result += c
    return result


def west(state: dict[str, int]) -> Plate:
    y = state["aim_y"]
    obs = Survey(
        "West silver face and its sight guide", (2, 12, 0, 8), theme="limestone"
    )
    obs.axis("x", 2, 12)
    obs.axis("y", 0, 8)
    obs.wall((3.83, y - 0.75), (3.83, y + 0.75), WOOD, thickness=0.28, height=0.6)
    obs.segment((4, y - 0.75), (4, y + 0.75), STEEL, width=0.1, height=0.84)
    obs.segment((6, y), (4, y), TEAL, width=0.09, height=0.31)
    obs.mark(
        "west_aim",
        (6, y),
        color=BRASS,
        label="LOW SIGHT GUIDE",
        z=0.6,
        label_offset=(0.35, 0.35),
    )
    obs.read("aim_y", "west_aim", "y", y)
    obs.text((7.4, y + 1.23), "LOOK TOWARD WEST MIRROR")
    return obs.plate


def north(state: dict[str, int]) -> Plate:
    x = state["aim_x"]
    obs = Survey(
        "North silver face and its perpendicular guide", (3, 19, 7, 14), theme="slate"
    )
    obs.axis("x", 3, 19)
    obs.axis("y", 7, 14)
    obs.wall((5, 12.17), (18, 12.17), WOOD, thickness=0.24, height=0.65)
    obs.segment((5, 12), (18, 12), STEEL, width=0.12, height=0.89)
    obs.segment((x, 10), (x, 12), TEAL, width=0.09, height=0.33)
    obs.mark("north_aim", (x, 10), color=BRASS, z=0.60)
    obs.read("aim_x", "north_aim", "x", x)
    obs.text((8.2, 8.15), "LOW SIGHT GUIDE / LOOK NORTH")
    return obs.plate


def divider(state: dict[str, int]) -> Plate:
    obs = Survey(
        "Installed divider and the four direct viewing stations",
        (-2, 7, -8, 13),
        theme="clay",
    )
    obs.axis("x", -2, 7)
    obs.axis("y", -16, 26, values_per_tick=2)
    for lo, hi in (
        (-8, state["gap0"] / 2),
        (state["gap1"] / 2, state["gap2"] / 2),
        (state["gap3"] / 2, 13),
    ):
        obs.wall((3, lo), (3, hi), WOOD, thickness=0.11, height=0.66)
    for i in range(4):
        field = f"gap{i}"
        obs.mark(field, (3, state[field] / 2), color=IVORY, z=0.95)
        obs.read(field, field, "y", state[field], ticks=2)
    for c, col in zip("ABCD", COLORS, strict=True):
        obs.mark(c, (0, state[c] / 2), color=col, label=c, z=0.56)
        obs.read(c, c, "y", state[c], ticks=2)
    obs.text((5.6, 11.9), "DIVIDER X=3")
    return obs.plate


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(
        NAMES,
        worlds,
        lambda v: [west(worlds[v]), north(worlds[v]), divider(worlds[v]), spare()],
        answer,
    )


def spare() -> Plate:
    obs = Survey(
        "Uninstalled optical sight bar on a nearby tray", (-4, 9, -4, 5), theme="linen"
    )
    obs.wall((1.2, -2.15), (1.2, 1.15), WOOD, height=0.61)
    obs.segment((1, -2.15), (1, 1.15), STEEL, width=0.13, height=0.81)
    obs.segment((1, 0.3), (5.6, 0.3), RUST, width=0.19, height=0.31)
    obs.mark("rust_tag", (5.6, 0.3), color=RUST, label="RUST KEY", z=0.65)
    obs.text((2.2, -3.1), "SPARE BAR / SHIFTED SEAT")
    return obs.plate

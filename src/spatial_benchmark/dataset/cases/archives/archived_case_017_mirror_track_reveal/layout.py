"""Registered survey of a finite mirror, tags and one foreground occluder."""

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

CASE_ID = "mirror_track_reveal"
TITLE = "Mirror reveal along the viewing track"
QUESTION = (
    "On which of the marked walks does the green tag stay visible in the mirror "
    "the entire way? Follow the marked rail and keep your eyes level with the tag. "
    "Choose all that apply."
)
OPTIONS = {c: f"Walk {c}" for c in "ABCD"}
QUERY = "room_mirror_track_reveal"
NAMES = (
    "rail_x",
    "mirror_x",
    "tag_x",
    "tag_y",
    "mirror0",
    "mirror1",
    "block_x",
    "block0",
    "block1",
    *(f"{c}{i}" for c in "ABCD" for i in range(2)),
)
BASE = dict(
    zip(
        NAMES, (0, 8, 5, -2, -4, 4, 4, 0, 3, -8, -2, -4, 10, 4, 16, 16, 24), strict=True
    )
)
TWIN = BASE | {"block0": 8, "block1": 12}
CONTROLS = {
    "moved_sleeve": (TWIN, "AB"),
    "unobstructed_mirror": (BASE | {"block0": 20, "block1": 24}, "ABC"),
    "larger_mirror": (BASE | {"mirror1": 8}, "AD"),
}


def answer(state: dict[str, int]) -> str:
    virtual_x = 2 * state["mirror_x"] - state["tag_x"]
    rail_x = state["rail_x"]
    span = virtual_x - rail_x

    def hit(field: str, y: int) -> int:
        x = state[field]
        return y * (virtual_x - x) + state["tag_y"] * (x - rail_x)

    result = ""
    for c in "ABCD":
        lo, hi = state[c + "0"], state[c + "1"]
        if (
            state["mirror0"] * span < hit("mirror_x", lo)
            and hit("mirror_x", hi) < state["mirror1"] * span
            and (
                hit("block_x", hi) < state["block0"] * span
                or state["block1"] * span < hit("block_x", lo)
            )
        ):
            result += c
    return result


def walks(state: dict[str, int]) -> Plate:
    obs = Survey(
        "Four taped runs on the installed floor rail", (-1, 11, -5, 13), theme="clay"
    )
    obs.axis("y", -10, 26, values_per_tick=2)
    obs.axis("x", -1, 10)
    x = state["rail_x"]
    obs.wall((x, -4.8), (x, 12.5), STEEL, height=0.18)
    obs.mark("rail_x", (x, -4.8), color=BRASS, z=0.57)
    obs.read("rail_x", "rail_x", "x", x)
    obs.text((x + 0.34, 7.85), f"RAIL X={x}", size=0.29)
    obs.text((7.25, -4.24), "WALK LIMITS TRANSFER TO RAIL", size=0.28)
    for i, (c, color) in enumerate(zip("ABCD", COLORS, strict=True)):
        u, v = (state[c + k] / 2 for k in "01")
        pos = 2 + 2.4 * i
        obs.segment((pos, u), (pos, v), color, width=0.115, height=0.34)
        for k, y in zip("01", (u, v), strict=True):
            field = c + k
            obs.mark(field, (pos, y), color=color, z=0.55)
            obs.read(field, field, "y", state[field], ticks=2)
        obs.text((pos + 0.50, (u + v) / 2), c, size=0.38, z=0.57)
    return obs.plate


def mirror(state: dict[str, int]) -> Plate:
    obs = Survey(
        "Silver face and green tag mounting", (0, 11, -3, 5), theme="limestone"
    )
    obs.axis("x", 0, 11)
    obs.axis("y", -6, 10, values_per_tick=2)
    x = state["mirror_x"]
    lo, hi = (state[k] / 2 for k in ("mirror0", "mirror1"))
    obs.wall((x + 0.32, lo), (x + 0.32, hi), WOOD, thickness=0.48, height=0.55)
    obs.segment((x, lo), (x, hi), (161, 203, 216), width=0.15, height=0.82)
    obs.mark("mirror_x", (x, (lo + hi) / 2), color=BRASS, z=0.90)
    obs.read("mirror_x", "mirror_x", "x", x)
    for k, y in zip(("mirror0", "mirror1"), (lo, hi), strict=True):
        obs.mark(k, (x, y), color=IVORY, z=0.90)
        obs.read(k, k, "y", state[k], ticks=2)
    obs.text((x + 1.05, 3.17), "TIMBER BACK", z=0.47)
    obs.text((x - 0.95, 2.40), f"SILVER FACE X={x}", z=0.47)
    obs.arrow((x - 0.32, 1.08), (x - 1.44, 1.08), TEAL)
    x, y = state["tag_x"], state["tag_y"] / 2
    obs.rect((x - 0.34, y), (0.71, 0.74), STEEL, height=0.30)
    obs.mark("tag", (x, y), color=(82, 224, 104), label=f"GREEN TAG X={x}", z=0.76)
    obs.read("tag_x", "tag", "x", x)
    obs.read("tag_y", "tag", "y", state["tag_y"], ticks=2)
    return obs.plate


def sleeve(state: dict[str, int]) -> Plate:
    obs = Survey(
        "Installed foreground sleeve at the mirror approach",
        (-1, 9, -2, 7),
        theme="slate",
    )
    obs.axis("x", -1, 9)
    obs.axis("y", -4, 14, values_per_tick=2)
    x = state["block_x"]
    lo, hi = (state[k] / 2 for k in ("block0", "block1"))
    obs.wall((x, lo), (x, hi), RUST, thickness=0.13, height=0.76)
    obs.mark("block_x", (x, (lo + hi) / 2), color=BRASS, z=1.04)
    obs.read("block_x", "block_x", "x", x)
    for k, y in zip(("block0", "block1"), (lo, hi), strict=True):
        obs.mark(k, (x, y), color=IVORY, z=1.04)
        obs.read(k, k, "y", state[k], ticks=2)
    obs.text((x + 1.8, (lo + hi) / 2), f"OPAQUE SLEEVE X={x}", z=0.46)
    obs.text((0, -1.10), "RAIL SIDE", z=0.46)
    obs.text((8, -1.10), "MIRROR SIDE", z=0.46)
    return obs.plate


def spare() -> Plate:
    obs = Survey(
        "Spare short reflecting strip from the adjacent exhibit",
        (-2, 7, -4, 5),
        theme="linen",
    )
    obs.wall((2, -2), (2, 1.4), WOOD, thickness=0.39, height=0.53)
    obs.segment((1.76, -2), (1.76, 1.4), (159, 196, 212), width=0.17, height=0.84)
    obs.mark("red_tag", (4.12, 0), color=RUST, label="RED TAG", z=0.72)
    obs.text((0, -3.3), "SPARE / RUST EXHIBIT")
    return obs.plate


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(
        NAMES,
        worlds,
        lambda v: [walks(worlds[v]), mirror(worlds[v]), sleeve(worlds[v]), spare()],
        answer,
    )

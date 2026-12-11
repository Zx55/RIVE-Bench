"""Frozen survey geometry for cross-level sight through hanging sashes."""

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

CASE_ID = "pendant_sashes"
TITLE = "Cross-level sight through hanging sashes"
QUESTION = "From which marked eye positions can you see the brass pendant through the installed sash? All eyes lie in the same start plane, and the pendant hangs on the corridor centreline. Choose all that apply."
OPTIONS = {"A": "Eye A", "B": "Eye B", "C": "Eye C", "D": "Eye D"}
QUERY = "room_pendant_sashes"
NAMES = ("tag", "a0", "a1", "b0", "b1", "c0", "c1", "d0", "d1")
BASE = {
    "tag": 9,
    "a0": 4,
    "a1": 6,
    "b0": 4,
    "b1": 5,
    "c0": 9,
    "c1": 10,
    "d0": 8,
    "d1": 11,
}
TWIN = BASE | {"tag": 5}
CONTROLS = {
    name: (BASE | changes, label)
    for name, changes, label in [
        ("raised_lip", {"a0": 5}, "D"),
        ("other_panel", {"b1": 8}, "ABD"),
    ]
}


def answer(state: dict[str, int]) -> str:
    ys = (-9, -3, 3, 9)
    zs = (1, 4, 7, 10)
    sides = ((-6, -3), (-3, 0), (0, 3), (3, 6))
    out = ""
    for k, y, z, (low, high) in zip("abcd", ys, zs, sides, strict=True):
        if (
            2 * low < y < 2 * high
            and 2 * state[k + "0"] < z + state["tag"] < 2 * state[k + "1"]
        ):
            out += k.upper()
    return out


def eyed_racks() -> Plate:
    obs = Survey(
        "Four eye mounts on the observatory approach", (-10, 10, 0, 11), theme="slate"
    )
    obs.axis("x", -9, 9)
    obs.axis("y", 0, 10)
    for letter, y, z in zip("ABCD", (-9, -3, 3, 9), (1, 4, 7, 10), strict=True):
        obs.rect((y, z / 2), (0.52, z), STEEL, height=0.18)
        obs.mark("eye" + letter, (y, z), color=IVORY, label=letter, size=0.17, z=0.48)
    obs.text((0, 0.46), "APPROACH X=0", size=0.3, z=0.78)
    return obs.plate


def pendant(state: dict[str, int]) -> Plate:
    obs = Survey(
        "Side corridor with the pendant's drop measured against the floor",
        (0, 13.0, 0, 11.5),
        theme="linen",
    )
    obs.axis("x", 0, 12)
    obs.axis("y", 0, 11)
    z = state["tag"]
    obs.wall((0.2, 11), (12.8, 11), WOOD, height=0.34)
    obs.wall((6, 0.2), (6, 9.4), STEEL, height=0.32)
    obs.segment((12, z), (12, 11), STEEL, width=0.051)
    obs.accent((12, z), RUST, radius=0.24)
    obs.mark("pendant", (12, z), color=BRASS)
    obs.read("tag", "pendant", "y", z)
    obs.text((6.0, 2.1), "SASH X=6", size=0.27, z=0.81)
    obs.text((12, 1.04), "X=12", size=0.31, z=0.78)
    return obs.plate


def sash(state: dict[str, int]) -> Plate:
    obs = Survey(
        "Back of the keyed finite louver at the corridor midpoint",
        (-7, 7, 0, 11.75),
        theme="clay",
    )
    obs.axis("y", 0, 11)
    obs.axis("x", -6, 6)
    for left, r, k in zip((-6, -3, 0, 3), (-3, 0, 3, 6), "dcba", strict=True):
        lo, hi = state[k + "0"], state[k + "1"]
        if lo > 0:
            obs.rect(((left + r) / 2, lo / 2), (r - left, lo), TEAL, height=0.31)
        if hi < 11.35:
            obs.rect(
                ((left + r) / 2, (hi + 11.35) / 2),
                (r - left, 11.35 - hi),
                TEAL,
                height=0.31,
            )
        for suffix, h in (("0", lo), ("1", hi)):
            key = k + suffix
            # The cassette width identifies its column; do not label with the answer letter.
            obs.mark(key, ((left + r) / 2, h), color=BRASS, z=0.6)
            obs.read(key, key, "y", h)
        obs.wall((left, 0), (left, 11.35), STEEL, height=0.43)
    obs.wall((6, 0), (6, 11.35), STEEL, height=0.43)
    obs.rect((-5.4, 0.83), (0.62, 0.63), RUST, foot=0.55, height=0.23)
    obs.text((0.08, 0.40), "BACK VIEW", size=0.33, z=0.83)
    return obs.plate


def plates(state: dict[str, int]) -> list[Plate]:
    spare = Survey(
        "Reversible test sash with two hinged closer leaves",
        (-7, 7, 0, 11.75),
        theme="slate",
    )
    for x, z in ((-4.5, 8), (-1.5, 7.4), (1.5, 3.4), (4.5, 9.4)):
        spare.rect((x, z), (2.88, 2.1), TEAL, height=0.31)
        spare.segment(
            (x - 0.95, z - 0.64), (x + 0.95, z + 0.64), STEEL, width=0.09, height=0.6
        )
        spare.accent((x + 0.56, z), RUST)
    spare.rect((5, -0.24), (3.6, 0.36), WOOD, height=0.51)
    for x in (-5.8, 5.8):
        spare.rect((x, 5.4), (0.47, 10.8), WOOD, height=0.4)
    return [eyed_racks(), pendant(state), sash(state), spare.plate]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(NAMES, worlds, lambda variant: plates(worlds[variant]), answer)

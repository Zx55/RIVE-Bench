"""Frozen survey geometry for waterline across a sloping wash tank."""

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

CASE_ID = "sloping_wash_tank"
TITLE = "Waterline across a sloping wash tank"
QUESTION = "When the tank fills to the connected overflow lip, which mats have both a submerged part and a dry part? The tank bottom is flat but tilted, and all mats lie flush against it. Choose all that apply."
OPTIONS = {"A": "Mat A", "B": "Mat B", "C": "Mat C", "D": "Mat D"}
QUERY = "room_sloping_wash_tank"
NAMES = (
    "xrise",
    "yrise",
    "lip",
    "ax0",
    "ax1",
    "ay0",
    "ay1",
    "bx0",
    "bx1",
    "by0",
    "by1",
    "cx0",
    "cx1",
    "cy0",
    "cy1",
    "dx0",
    "dx1",
    "dy0",
    "dy1",
)
BASE = {
    "xrise": 4,
    "yrise": 8,
    "lip": 6,
    "ax0": 1,
    "ax1": 3,
    "ay0": 4,
    "ay1": 5,
    "bx0": 1,
    "bx1": 3,
    "by0": 1,
    "by1": 3,
    "cx0": 4,
    "cx1": 6,
    "cy0": 5,
    "cy1": 7,
    "dx0": 5,
    "dx1": 7,
    "dy0": 2,
    "dy1": 3,
}
TWIN = BASE | {"lip": 8}
CONTROLS = {
    name: (BASE | changes, label)
    for name, changes, label in [
        ("steeper_x", {"xrise": 8}, "A"),
        ("steeper_y", {"yrise": 12}, "D"),
    ]
}


def answer(s: dict[str, int]) -> str:
    sx, sy, z = (s[key] for key in NAMES[:3])
    return "".join(
        k.upper()
        for k in "abcd"
        if sx * s[k + "x0"] + sy * s[k + "y0"]
        < 8 * z
        < sx * s[k + "x1"] + sy * s[k + "y1"]
    )


def slope(s: dict[str, int], side: str) -> Plate:
    obs = Survey(
        "Tank floor contact along the " + side.upper() + " inspection port",
        (-0.61, 9, -0.52, 9),
        theme="slate" if side == "x" else "clay",
    )
    obs.axis("x", 0, 8)
    obs.axis("y", 0, 8)
    rise = s[side + "rise"]
    obs.segment((0, 0), (8, rise), TEAL, width=0.25, height=0.49)
    obs.rect((8, rise / 2), (0.76, rise), STEEL, height=0.37)
    for cx, cy in ((-0.26, 0.55), (0.0, 0.96), (0.26, 0.55)):
        obs.accent((cx, cy), BRASS, radius=0.082)
    obs.mark("corner", (0, 0), color=BRASS, z=0.65)
    obs.mark("post", (8, rise), color=IVORY, z=0.65)
    obs.read(side + "rise", "post", "y", rise)
    obs.text((4, 8.6), side.upper() + "/Z PROFILE", size=0.36, z=0.82)
    obs.text((0.31, 7.75), "Z", size=0.33, z=0.82)
    return obs.plate


def lip(s: dict[str, int]) -> Plate:
    obs = Survey(
        "Live overflow channel connected to the three-bolt tank",
        (-1, 9, -0.6, 9.6),
        theme="linen",
    )
    obs.axis("y", 0, 8)
    obs.rect((2.29, 3.62), (3.68, 6.79), TEAL, height=0.42)
    obs.rect((4.27, s["lip"] - 0.21), (0.66, 0.45), STEEL, height=0.46)
    obs.segment((4.26, s["lip"]), (7.7, s["lip"]), TEAL, width=0.19, height=0.65)
    obs.mark("overflow", (4.27, s["lip"]), color=BRASS, z=0.71)
    obs.read("lip", "overflow", "y", s["lip"])
    for cx, cy in ((0.54, 0.52), (0.82, 0.82), (1.1, 0.52)):
        obs.accent((cx, cy), BRASS, radius=0.082)
    obs.rect((6.85, 2.0), (2.9, 1.91), WOOD, height=0.51)
    obs.segment((5.95, 2.31), (7.75, 2.31), STEEL, width=0.27, height=0.84)
    return obs.plate


def mats(s: dict[str, int]) -> Plate:
    obs = Survey(
        "Mats on the dry bottom of the keyed wet-room tank",
        (-0.64, 8.64, -0.73, 8.6),
        theme="slate",
    )
    obs.axis("x", 0, 8)
    obs.axis("y", 0, 8)
    for k, color in zip("abcd", (RUST, TEAL, WOOD, STEEL), strict=True):
        x, p, y, q = (s[k + suffix] for suffix in ("x0", "x1", "y0", "y1"))
        obs.rect(((x + p) / 2, (y + q) / 2), (p - x, q - y), color, height=0.095)
        obs.text(((x + p) / 2, (y + q) / 2), k.upper(), size=0.46, z=0.49)
        for n, point in zip("01", ((x, y), (p, q)), strict=True):
            mark = k + n
            # Avoid a cylindrical lip by painting the corner directly on the floor.
            obs.mark(mark, point, color=IVORY, z=0.43, size=0.105)
            for axis in "xy":
                field = k + axis + n
                obs.read(field, mark, axis, s[field])
    obs.text((4.48, 0.19), "X", size=0.33, z=0.84)
    obs.text((0.19, 4.48), "Y", size=0.33, z=0.84)
    obs.wall((0, 0), (8, 0), TEAL, height=0.43)
    obs.wall((0, 8), (8, 8), TEAL, height=0.43)
    return obs.plate


def plates(s: dict[str, int]) -> list[Plate]:
    foil = Survey(
        "Adjacent ribbed rectangular cleaning tank",
        (-0.61, 9, -0.62, 8.8),
        theme="limestone",
    )
    foil.rect((4, 4), (7.38, 7.37), STEEL, height=0.38)
    foil.rect((4, 4), (6.67, 6.61), STONE, height=0.10, foot=0.62)
    for i in range(7):
        foil.segment(
            (1.13, 1.43 + i * 0.77),
            (6.85, 1.43 + i * 0.77),
            TEAL,
            width=0.09,
            height=0.76,
        )
    foil.accent((1.13, 1.09), BRASS)
    foil.accent((1.13, 6.91), BRASS)
    return [slope(s, "x"), slope(s, "y"), lip(s), mats(s), foil.plate]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(NAMES, worlds, lambda variant: plates(worlds[variant]), answer)

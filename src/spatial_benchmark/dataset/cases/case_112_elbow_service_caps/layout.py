"""Frozen survey geometry for a service cap beyond two keyed openings."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.room_survey import (
    BRASS,
    RUST,
    STEEL,
    WOOD,
    Survey,
)
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout

CASE_ID = "elbow_service_caps"
TITLE = "A service cap beyond two keyed openings"
QUESTION = "Which cap can you reach with a thin straight rod starting at the marked port and aimed through both slots? The rod stays at the height of the slots. Choose one."
OPTIONS = {"A": "Cap A", "B": "Cap B", "C": "Cap C", "D": "Cap D"}
QUERY = "room_elbow_service_caps"
NEUTRAL_INSERT = (225, 227, 226)
NEUTRAL_STEEL = (105, 113, 115)
NAMES = ("near0", "near1", "far0", "far1", "capa", "capb", "capc", "capd")
BASE = {
    "near0": 0,
    "near1": 3,
    "far0": -2,
    "far1": 3,
    "capa": -6,
    "capb": -2,
    "capc": 2,
    "capd": 6,
}
TWIN = BASE | {"far0": 2, "far1": 5}
CONTROLS = {
    name: (BASE | changes, label)
    for name, changes, label in [
        ("near_off_axis", {"near0": -1, "near1": 0}, "B"),
        ("cap_swap", {"capc": 6, "capd": 2}, "D"),
    ]
}


def answer(s: dict[str, int]) -> str:
    out = ""
    for k in "abcd":
        y = s["cap" + k]
        if (
            3 * s["near0"] < y < 3 * s["near1"]
            and 3 * s["far0"] < 2 * y < 3 * s["far1"]
        ):
            out += k.upper()
    return out


def jamb(s: dict[str, int], far: bool) -> Plate:
    name = "far" if far else "near"
    plane = 8 if far else 4
    obs = Survey(
        "Far keyed service sleeve and matching frame"
        if far
        else "First keyed sleeve and origin port",
        (6.4, 9.8, -5.4, 6.4) if far else (-0.82, 5.4, -5.4, 6.4),
        theme="slate" if far else "linen",
    )
    obs.axis("y", -5, 6)
    obs.wall((plane, -5.4), (plane, s[name + "0"]), STEEL, thickness=0.34, height=0.64)
    obs.wall((plane, s[name + "1"]), (plane, 6.4), STEEL, thickness=0.34, height=0.64)
    for k in "01":
        y = s[name + k]
        obs.plate.disk(obs.xy(plane, y), 0.20, BRASS, z=0.90)
        obs.mark(name + k, (plane, y), color=NEUTRAL_INSERT, z=0.945)
        obs.read(name + k, name + k, "y", y)
    for off in (-0.31, 0, 0.31):
        obs.rect((plane - 0.25, 5.35 + off), (0.42, 0.13), RUST, height=0.08, foot=0.96)
    obs.text((plane + 0.65, 5.92), "X=" + str(plane), size=0.29, z=1.07)
    if not far:
        obs.accent((0, 0), NEUTRAL_STEEL, radius=0.25)
        obs.mark("port", (0, 0), color=NEUTRAL_INSERT, label="PORT X=0", z=0.51)
    return obs.plate


def caps(s: dict[str, int]) -> Plate:
    obs = Survey(
        "True service caps behind the sleeve assembly",
        (10.65, 13.1, -7, 7),
        theme="clay",
    )
    obs.axis("y", -6, 6)
    obs.wall((12.2, -6.5), (12.2, 6.5), WOOD, height=0.41)
    for k in "abcd":
        y = s["cap" + k]
        obs.accent((12, y), BRASS if k == "b" else NEUTRAL_STEEL, radius=0.28)
        obs.mark(k, (12, y), color=NEUTRAL_INSERT, z=0.81)
        gx, gy = obs.xy(12, y)
        obs.plate.label((gx + 0.48, gy), k.upper(), size=0.42, z=0.89)
        obs.read("cap" + k, k, "y", y)
    obs.text((11.46, 3.92), "X=12", size=0.40, z=0.88)
    return obs.plate


def plates(s: dict[str, int]) -> list[Plate]:
    foil = Survey(
        "Two-slot gasket in the servicing rack", (-3, 6, -4, 5), theme="linen"
    )
    foil.rect((0.5, 0), (3.14, 5.52), WOOD, height=0.47)
    for y in (-2.52, 0, 2.32):
        foil.rect((0.92, y), (0.51, 1.16), STEEL, height=0.11, foot=0.72)
    foil.accent((4.08, 2.33), RUST, radius=0.24)
    return [jamb(s, False), jamb(s, True), caps(s), foil.plate]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(NAMES, worlds, lambda variant: plates(worlds[variant]), answer)

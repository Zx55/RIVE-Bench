"""Measured geometry and physical observations for Gap between two moving shades."""

from spatial_benchmark.dataset.authoring.room_survey import Survey
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout

from spatial_benchmark.dataset.authoring.room_survey import BRASS, STEEL, TEAL, WOOD
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import PAINT
from spatial_benchmark.dataset.authoring.mechanical_register import (
    RegisterReading,
    register,
    gear_face,
)

CASE_ID = "double_canopy_gap"
PERMUTATION = "ABDC"
FIXTURE_LABELS = dict(zip("ABCD", ("I", "II", "III", "IV"), strict=True))
OPTIONS = {
    option: f"Label {FIXTURE_LABELS[key]}"
    for option, key in zip("ABCD", "ABDC", strict=True)
}

State = dict[str, int]
BASE = dict(
    shift=0,
    leftOffset=12,
    rightOffset=-12,
    arm=20,
    frameLo=-32,
    frameHi=32,
    pA=-16,
    pB=2,
    pC=34,
    pD=18,
    radius=1,
)
TWIN = BASE | {"shift": 16}
CONTROL_WORLDS = {
    "omit_view_1": TWIN,
    "omit_view_2": BASE | {"arm": 11},
    "omit_view_3": BASE | {"pB": -13},
}


def solve(p: State) -> str:
    out = []
    for c in "ABCD":
        label_lo = p["p" + c] - p["radius"]
        label_hi = p["p" + c] + p["radius"]
        lo = p["leftOffset"] + p["shift"] - p["arm"]
        hi = p["rightOffset"] + p["shift"] + p["arm"]
        if p["frameLo"] < label_lo < label_hi < p["frameHi"] and (
            label_hi < lo or hi < label_lo or hi < lo
        ):
            out.append(c)
    return "".join(out)


def coupled(p: State) -> Plate:
    view = Survey(
        "Seated shade follower coupling", (-2.4, 6.1, -2.1, 3.35), theme="clay"
    )
    view.axis("x", -8, 24, values_per_tick=4)
    view.rect((2.01, 0), (7.35, 0.97), STEEL, height=0.22)
    shift = p["shift"] / 4
    view.rect((shift, 0.03), (0.46, 0.75), TEAL, height=0.29)
    view.mark("shift", (shift, 0.03), label="SEATED COUPLER", z=0.62)
    view.text((1.58, 2.32), "ADD RECEIVER OFFSET TO BOTH SOCKET POSITIONS", size=0.28)
    view.read("shift", "shift", "x", p["shift"], ticks=4)
    return view.plate


def linkage(p: State) -> Plate:
    def cam(plate: Plate, state: State, center: tuple[float, float]) -> None:
        cx, cy = center
        gear_face(plate, (cx, cy), 0.84, 12)
        plate.strip((cx - 0.2, cy), (cx + 2.09, cy), TEAL, width=0.17, z=0.71)
        plate.strip((cx, cy - 0.14), (cx, cy + 1.17), BRASS, width=0.17, z=0.75)
        plate.rect((cx + 1.51, cy), (0.49, 0.29), BRASS, depth=0.13, z=0.83)
        plate.rect((cx, cy + 0.94), (0.38, 0.29), TEAL, depth=0.13, z=0.83)
        plate.label((cx - 3.02, cy + 0.43), "90° TURN", size=0.27)
        plate.label((cx + 4.46, cy + 0.45), "LEFT: X FOLLOWER", size=0.25)
        plate.label((cx + 4.46, cy - 0.27), "RIGHT: Y FOLLOWER", size=0.25)

    rows = (
        RegisterReading("leftOffset", "LEFT LEAF SOCKET", "jaw"),
        RegisterReading("rightOffset", "RIGHT LEAF SOCKET", "jaw"),
        RegisterReading("arm", "CRANK RADIUS", "collar"),
    )
    bounds = {r.key: (-15, 24) for r in rows}
    return register(
        "Quarter-turn crank and shade stops",
        rows,
        p,
        bounds,
        note="QUARTER-UNIT TICKS / LEFT INNER EDGE: SOCKET MINUS X THROW / RIGHT: SOCKET PLUS Y THROW",
        illustration=cam,
    )


def labels(p: State) -> Plate:
    view = Survey(
        "Fixed roof rails above the floor labels", (-9.4, 9.7, -2.3, 2.7), theme="linen"
    )
    view.axis("x", -36, 36, values_per_tick=4)
    for key in ("frameLo", "frameHi"):
        x = p[key] / 4
        view.rect((x, 0.2), (0.21, 2.2), STEEL, height=0.37)
        view.mark(key, (x, 0.23), color=BRASS, z=0.64)
        view.read(key, key, "x", p[key], ticks=4)
    y = 0.32
    for c, tint in zip("ABCD", PAINT, strict=False):
        key = "p" + c
        x = p[key] / 4
        view.accent((x, y), tint, radius=p["radius"] / 4)
        view.mark(
            key,
            (x, y),
            label=FIXTURE_LABELS[c],
            z=0.43,
            label_offset=(0.13, 0.33),
            size=0.07,
        )
        view.read(key, key, "x", p[key], ticks=4)
    r = p["radius"] / 4
    view.rect((0, -1.02), (2 * r, 0.40), WOOD, height=0.15)
    view.mark("radius", (r, -1.02), label="LABEL RADIUS / FROM 0", z=0.54)
    view.read("radius", "radius", "x", p["radius"], ticks=4)
    return view.plate


def parked_canopy() -> Plate:
    view = Survey(
        "Offset canopy follower spares", (-6.0, 6.6, -3.2, 3.6), theme="slate"
    )
    view.axis("x", -5, 6)
    view.rect((0, 0), (8.8, 4.18), WOOD, height=0.35)
    view.rect((0.34, 0), (6.34, 0.38), STEEL, height=0.24, foot=0.62)
    view.rect((-0.04, 0), (0.41, 3.42), STEEL, height=0.22, foot=0.61)
    view.rect((3.28, -0.07), (0.7, 0.72), TEAL, height=0.24, foot=0.86)
    view.rect((-0.07, 1.19), (0.75, 0.64), BRASS, height=0.24, foot=0.86)
    view.rect((4.74, 1.96), (0.71, 1.04), TEAL, height=0.36)
    view.rect((4.74, 2.56), (0.35, 0.22), STEEL, height=0.26)
    view.text((2.18, -2.51), "FOLLOWERS / SHAFT COUPLER", size=0.31)
    return view.plate


def plates(p: State) -> list[Plate]:
    return [coupled(p), linkage(p), labels(p), parked_canopy()]


def answer(state: State) -> str:
    return "".join(sorted(PERMUTATION["ABCD".index(c)] for c in solve(state)))


CONTROLS = {name: (state, answer(state)) for name, state in CONTROL_WORLDS.items()}


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(tuple(BASE), worlds, lambda variant: plates(worlds[variant]), answer)

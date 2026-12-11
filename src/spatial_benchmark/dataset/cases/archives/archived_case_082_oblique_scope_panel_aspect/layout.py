"""Indexed working geometry and its independent photographed datums."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout
from spatial_benchmark.dataset.authoring.survey_exhibit.survey_features import Axis
from spatial_benchmark.dataset.authoring.workshop_fixture.marking import (
    AMBER,
    BLACK,
    BLUE,
    COLORS,
    IRON,
    grid,
    mark,
    offcut,
    tag,
)

CASE_ID = "oblique_scope_panel_aspect"
TITLE = "Oblique scope panel aspect"
QUERY = CASE_ID
QUESTION = (
    "Seen through the mounted scope, which vertical panels look wider than they are tall? Use its level parallel sightlines."
    + " Select all that apply. One or more may be correct."
)
OPTIONS = {letter: f"Panel {letter}" for letter in "ABCD"}

FIELDS = ("vx", "vy", *(a + p for a in "ABCD" for p in ("x", "y", "h")))
BASE = dict(zip(FIELDS, (3, 4, 10, 0, 7, 0, 10, 7, 9, -1, 7, 7, 7, 3), strict=True))
TWIN = BASE | {"vx": 4, "vy": 3}
CONTROLS = {
    "scope_reseated": (TWIN, "B"),
    "alternate_c_foot": (BASE | {"Cx": 6}, "A"),
    "higher_a_panel": (BASE | {"Ah": 9}, "C"),
}


def answer(state: dict[str, int]) -> str:
    vx, vy = state["vx"], state["vy"]
    return "".join(
        a
        for a in "ABCD"
        if (vy * state[a + "x"] - vx * state[a + "y"]) ** 2
        > (vx**2 + vy**2) * state[a + "h"] ** 2
    )


def scope(state: dict[str, int]) -> Plate:
    plate = Plate(
        "Level scope with fixed direction marked by its alignment feet", 17, 12
    )
    tag(plate, (0, 5.15), "MOUNTED PARALLEL SCOPE", size=0.51)
    axes = grid(plate, "scope", (-3.65, -3.45), 8, 8, 0.92)
    s = axes[0].point(0, axes[1].start)
    t = axes[0].point(state["vx"], axes[1].point(state["vy"])[1])
    plate.strip(s, t, IRON, width=0.68, z=0.33)
    mark(
        plate,
        "far",
        axes,
        (state["vx"], state["vy"]),
        AMBER,
        keys=("vx", "vy"),
        radius=0.19,
    )
    plate.disk(s, 0.28, BLUE, z=0.51)
    tag(plate, (5.15, -1.58), "AXIS FEET", size=0.33)
    return plate


def plan(state: dict[str, int]) -> Plate:
    plate = Plate("Indexed plan of the four panel feet", 20, 16)
    tag(plate, (0, 7.08), "PANEL FEET IN PLAN", size=0.54)
    for i, a in enumerate("ABCD"):
        x = -8.3 + 9.6 * (i % 2)
        y = 0.22 - 6.52 * (i // 2)
        g = grid(plate, a, (x, y), 11, 11, 0.49)
        xx, yy = state[a + "x"], state[a + "y"]
        oy = max(0, -yy)
        for u in range(oy + 1):
            plate.disk((x - 0.15, y + u * 0.49), 0.035, BLACK, z=0.33)
        start = (x, y + oy * 0.49)
        end = (x + xx * 0.49, y + (yy + oy) * 0.49)
        plate.disk(start, 0.14, BLUE, z=0.49)
        plate.strip(start, end, COLORS[i], width=0.15, z=0.38)
        plate.stud(a + "end", end, AMBER, radius=0.128, z=0.49)
        g[0].read(plate, a + "x", xx, end[1], AMBER, marker=a + "end")
        signed = Axis(a + "sy", "y", start[1], x - 0.69, 0.49, 10)
        signed.draw(plate, z=0.33)
        if yy < 0:
            plate.strip(
                (x - 0.87, end[1]), (x - 0.60, end[1]), BLACK, width=0.055, z=0.35
            )
        signed.read(plate, a + "y", yy, end[0], AMBER, marker=a + "end")
        tag(plate, (x + 4.1, y + 0.97), a, size=0.44)
    return plate


def heights(state: dict[str, int]) -> Plate:
    plate = Plate("Complete vertical faces matched by keyed feet", 17, 11)
    tag(plate, (0, 4.45), "FULL PANEL HEIGHT", size=0.55)
    for i, a in enumerate("ABCD"):
        x = -5.9 + 3.91 * i
        axis = Axis(a + "height", "y", -3.25, x - 0.62, 0.78, 9)
        axis.draw(plate, z=0.33)
        h = state[a + "h"]
        plate.rect(
            (x + 0.58, axis.start + 0.39 * h),
            (1.44, 0.78 * h),
            COLORS[i],
            depth=0.19,
            z=0.32,
        )
        axis.read(plate, a + "h", h, x + 0.58, AMBER, z=0.45)
        tag(plate, (x + 0.58, -4.03), a, size=0.43)
    return plate


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(
        FIELDS,
        worlds,
        lambda v: [
            scope(worlds[v]),
            plan(worlds[v]),
            heights(worlds[v]),
            offcut(
                "Unmounted spare plaque with the wrong footprint", "shaft", color=BLUE
            ),
        ],
        answer,
    )

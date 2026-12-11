"""Authored geometry for apparent edge slope."""

from spatial_benchmark.dataset.authoring.optics_survey import (
    BRASS,
    LIGHT,
    OpticalSurvey,
    spare_plate,
)
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout
from spatial_benchmark.dataset.authoring.workshop_fixture.marking import COLORS

CASE_ID = "apparent_edge_slope"
TITLE = "Apparent edge slope"
QUERY = "optics_apparent_edge_slope"
QUESTION = "Which colored edges look steeper than 45° in the image from the marked parallel viewing direction? Image up is the marked y direction. Select all that apply."
OPTIONS = {c: "Edge" + " " + c for c in "ABCD"}
BASE = {
    "view_x": 3,
    "view_z": 4,
    "Ax": 6,
    "Ay": 4,
    "Az": 0,
    "Bx": 0,
    "By": 6,
    "Bz": 8,
    "Cx": 5,
    "Cy": 1,
    "Cz": 0,
    "Dx": 8,
    "Dy": 4,
    "Dz": -5,
}
TWIN = BASE | {"view_x": 4, "view_z": 3}
CONTROLS = {"answer_changing_fixture": (TWIN, "A")}


def answer(s: dict[str, int]) -> str:
    return "".join(
        c
        for c in "ABCD"
        if 5 * abs(s[c + "y"])
        > abs(s["view_z"] * s[c + "x"] - s["view_x"] * s[c + "z"])
    )


def plates(s: dict[str, int]) -> list[Plate]:
    view = OpticalSurvey("VIEW DIRECTION / X-Z SECTION", (-2, 10, -2, 8), theme="slate")
    view.witness("start", (0, 0), color=BRASS, label="SIGHT ZERO")
    x, z = s["view_x"], s["view_z"]
    view.rail((0, 0), (x, z), LIGHT, width=0.2)
    view.witness(
        "aim",
        (x, z),
        x="view_x",
        y="view_z",
        color=LIGHT,
        label="PARALLEL SIGHT DIRECTION",
    )
    view.text((6.5, 5.75), "IMAGING PLATE", size=0.25)
    view.text((6.5, 5), "Y = IMAGE UP", size=0.32)
    view.text((3, -0.9), "X ACROSS / Z HEIGHT")
    xz = []
    for names in ("AB", "CD"):
        chart = OpticalSurvey(
            f"EDGE END OFFSETS {names} / X-Z", (-2, 21, -7, 10), theme="clay"
        )
        for c, pos in zip(names, (1, 11), strict=True):
            color = COLORS["ABCD".index(c)]
            q = s[c + "x"] + pos, s[c + "z"]
            chart.witness(c + "orig", (pos, 0), color=BRASS, label=c + " ZERO")
            chart.rail((pos, 0), q, color, width=0.2)
            chart.witness(c, q, x=c + "x", y=c + "z", color=color)
            chart.plate.measurements[c + "x"]["start"] -= pos
        xz.append(chart.plate)
    # Separate axial distances are read from physical y rulers.
    yy = OpticalSurvey("EDGE SPANS / IMAGE-UP Y", (-1, 14, 0, 8), theme="slate")
    for i, (c, color) in enumerate(zip("ABCD", COLORS, strict=True)):
        y = 1 + i * 2
        yy.rail((0, y), (s[c + "y"], y), color, width=0.24)
        yy.witness(c, (s[c + "y"], y), x=c + "y", color=color, label=c)
    return [
        view.plate,
        *xz,
        yy.plate,
        spare_plate("SPARE CAMERA BRACKET", "PORTRAIT MOUNT / UNKEYED"),
    ]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(tuple(BASE), worlds, lambda variant: plates(worlds[variant]), answer)

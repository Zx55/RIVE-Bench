"""Find the hidden 3D tag and trace it through a finite opening."""

from fractions import Fraction as F

from spatial_benchmark.dataset.authoring.optics_survey import (
    BRASS,
    IVORY,
    RUST,
    STEEL,
    OpticalSurvey,
    spare_plate,
)
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout

CASE_ID = "height_limited_tag_sightings"
TITLE = "Height-Limited Tag Sightings"
BASE = dict(
    e1y=-2,
    g1y=-1,
    e1z=4,
    g1z=6,
    e2y=6,
    g2y=4,
    e2z=8,
    g2z=10,
    ylo=0,
    yhi=3,
    zlo=8,
    zhi=11,
    ya=-4,
    za=8,
    yb=-1,
    zb=8,
    yc=2,
    zc=12,
    yd=5,
    zd=8,
)
TWIN = BASE | dict(e2y=7, g2y=3, e2z=4, g2z=8)
CONTROLS = {"omit_second_sighting": (TWIN, "BCD")}


def midpoint_hit(s: dict[str, int], c: str) -> tuple[F, F]:
    first = s["g1y"] - s["e1y"]
    second = F(s["g2y"] - s["e2y"], 2)
    x = F(s["e2y"] - s["e1y"], first - second)
    y = s["e1y"] + first * x
    z = s["e1z"] + (s["g1z"] - s["e1z"]) * x
    assert z == s["e2z"] + F(s["g2z"] - s["e2z"], 2) * x
    ey, ez = s["y" + c], s["z" + c]
    return ey + F(2, x) * (y - ey), ez + F(2, x) * (z - ez)


def answer(s: dict[str, int]) -> str:
    return "".join(
        c.upper()
        for c in "abcd"
        if (
            (hit := midpoint_hit(s, c))
            and s["ylo"] < hit[0] < s["yhi"]
            and s["zlo"] < hit[1] < s["zhi"]
        )
    )


def guide(s: dict[str, int], i: int) -> Plate:
    p = OpticalSurvey(
        f"SIGHTING GUIDE {i} / TWO CALIBRATED SCREENS", (-4, 13, 0, 10), theme="slate"
    )
    for j, (kind, color) in enumerate((("e", BRASS), ("g", IVORY))):
        row_y = 6.46 + 1.55 * j
        row_z = 1.7 + 1.55 * j
        for field, row in (("y", row_y), ("z", row_z)):
            name = f"{kind}{i}{field}"
            x = s[name]
            p.rect((4.46, row), (15.5, 0.82), STEEL, height=0.24)
            p.rail((-2.7, row), (11.5, row), RUST, width=0.085)
            p.rect((x, row), (0.59, 0.74), color, height=0.32, foot=0.43)
            p.witness(name, (x, row), x=name, z=1.18)
        depth = 0 if kind == "e" else i
        p.text((10.1, row_y + 0.63), f"Y / X={depth}", size=0.26)
        p.text((10.1, row_z + 0.63), f"Z ticks / X={depth}", size=0.26)
    p.text((4.2, 0.44), "Height scale: two Z ticks per unit", size=0.29, z=0.48)
    return p.plate


def portal(s: dict[str, int]) -> Plate:
    p = OpticalSurvey(
        "INSTALLED OPENING / X=2", (-3, 7, 2, 8), y_ticks=2, theme="limestone"
    )
    y0, y1, z0, z1 = s["ylo"], s["yhi"], s["zlo"] / 2, s["zhi"] / 2
    p.rect((-1.45, 5), (2 * (y0 + 1.45), 5.5), STEEL, height=0.43)
    p.rect(((7 + y1) / 2, 5), (7 - y1, 5.5), STEEL, height=0.43)
    p.rect(((y0 + y1) / 2, (2 + z0) / 2), (y1 - y0, z0 - 2), STEEL, height=0.43)
    p.rect(((y0 + y1) / 2, (8 + z1) / 2), (y1 - y0, 8 - z1), STEEL, height=0.43)
    for field, xy, axis in (
        ("ylo", (y0, s["zlo"]), "x"),
        ("yhi", (y1, s["zhi"]), "x"),
        ("zlo", (y1, s["zlo"]), "y"),
        ("zhi", (y0, s["zhi"]), "y"),
    ):
        p.witness(field, xy, **{axis: field}, z=1.18)
    p.text(((y0 + y1) / 2, z1 + 0.63), "Registered lintel", size=0.22)
    return p.plate


def station_pegs(s: dict[str, int]) -> Plate:
    p = OpticalSurvey(
        "STATION EYE PEGS / ALL X=0", (-6, 7, 2, 8), y_ticks=2, theme="linen"
    )
    for c in "abcd":
        y, z = s["y" + c], s["z" + c]
        p.rect((y, (2 + z / 2) / 2), (0.55, z / 2 - 2), STEEL, height=0.28)
        p.witness("eye_" + c, (y, z), x="y" + c, y="z" + c, z=1.18)
        p.text((y, z / 2 + 0.50), c.upper(), size=0.32)
    return p.plate


def plates(s: dict[str, int]) -> list[Plate]:
    return [
        guide(s, 1),
        guide(s, 2),
        portal(s),
        station_pegs(s),
        spare_plate("MAINTENANCE PORT", "Solid dust plug", fixture="housing"),
    ]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(tuple(BASE), worlds, lambda v: plates(worlds[v]), answer)

"""Indexed working geometry and separate photographed registration views."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout
from spatial_benchmark.dataset.authoring.survey_exhibit.survey_features import Axis
from spatial_benchmark.dataset.authoring.workshop_fixture.marking import (
    AMBER,
    IRON,
    RED,
    TEAL,
    arrow,
    grid,
    offcut,
    tag,
)

CASE_ID = "perspective_display_strips"
TITLE = "Perspective display strips"
QUERY = CASE_ID
QUESTION = (
    "From the marked eye, in which pairs does the red strip have a wider horizontal image span than the turquoise strip? Keep the marked forward aim fixed and consider each strip separately."
    + " Select all that apply. One or more may be correct."
)
OPTIONS = {letter: f"Pair {letter}" for letter in "ABCD"}

FIELDS = (
    "eye",
    *(a + str(i) + axis for a in "ABCD" for i in range(4) for axis in "xd"),
)
BASE = dict(
    zip(
        FIELDS,
        (
            0,
            7,
            4,
            2,
            5,
            5,
            9,
            -1,
            3,
            -4,
            5,
            3,
            9,
            -4,
            4,
            1,
            3,
            8,
            5,
            -4,
            8,
            5,
            5,
            7,
            4,
            8,
            3,
            -3,
            8,
            -2,
            3,
            8,
            4,
        ),
        strict=True,
    )
)
TWIN = BASE | {"eye": 3}
CONTROLS = {
    "camera_reseated": (TWIN, "BC"),
    "changed_a_depth": (BASE | {"A0d": 7}, "CD"),
    "shorter_d_red": (BASE | {"D0x": 5}, "AC"),
}


def answer(s: dict[str, int]) -> str:
    e = s["eye"]
    selected = []
    for a in "ABCD":
        x, d, u, v, y, n, w, k = [s[a + str(i) + f] for i in range(4) for f in "xd"]
        red = abs((x - e) * v - (u - e) * d)
        green = abs((y - e) * k - (w - e) * n)
        if red * n * k > green * d * v:
            selected.append(a)
    return "".join(selected)


def scope(s: dict[str, int]) -> Plate:
    plate = Plate("Working camera in the width and depth datum", 18, 11)
    tag(plate, (0, 4.37), "WORKING EYE REGISTER", size=0.54)
    cal = Axis("camera", "x", -5.60, -1.8, 0.96, 12)
    x = cal.point(s["eye"] + 4)[0]
    cal.draw(plate, z=0.42)
    plate.rect((x, -0.23), (0.94, 1.18), IRON, depth=0.23, z=0.36)
    plate.stud("eye", (x, -0.24), AMBER, radius=0.18, z=0.53)
    # The signed width readout starts at the physical zero rather than the left survey boundary.
    zero = -5.60 + 4 * 0.96
    signed = Axis("signed", "x", zero, -2.48, 0.96, 8)
    signed.draw(plate, z=0.44)
    signed.read(plate, "eye", s["eye"], -0.25, AMBER, marker="eye")
    arrow(plate, (x, 0.45), (x, 2.42), TEAL, z=0.42)
    tag(plate, (x, 2.86), "FORWARD", size=0.34)
    tag(plate, (zero, -3.30), "WIDTH ZERO", size=0.33)
    tag(plate, (x + 1.82, -0.20), "MARKED EYE", size=0.31)
    return plate


def beds(s: dict[str, int], start: int) -> Plate:
    plate = Plate(
        "First test bed pair" if start == 0 else "Second test bed pair", 20, 14
    )
    tag(plate, (0, 5.92), "PAIRED STRIPS / FLOOR SURVEY", size=0.51)
    for col, a in enumerate("ABCD"[start : start + 2]):
        ox = -8.75 + 9.53 * col
        oy = -3.84
        p = 0.67
        axes = grid(plate, a, (ox, oy), 12, 10, p)
        for i in range(0, 4, 2):
            c = RED if i == 0 else TEAL
            points = []
            for j in (i, i + 1):
                k = a + str(j)
                x = s[k + "x"]
                depth = s[k + "d"]
                point = (ox + (4 + x) * p, oy + depth * p)
                points.append(point)
                plate.stud(k, point, c, radius=0.122, z=0.429)
                signed = Axis(k + "sx", "x", ox + 4 * p, oy - 0.95, p, 8)
                signed_drawn = a + "sx0" in plate.clues
                axis = Axis(a + "sx", "x", signed.start, signed.fixed, p, 8)
                if not signed_drawn:
                    axis.draw(plate, z=0.42)
                axis.read(plate, k + "x", x, point[1], c, marker=k)
                axes[1].read(plate, k + "d", depth, point[0], c, marker=k)
            plate.strip(*points, c, width=0.20, z=0.35)
        tag(plate, (ox + 4 * p, oy - 1.59), "WIDTH ZERO", size=0.25)
        tag(plate, (ox + 5.80, oy + 7.52), a, size=0.46)
    return plate


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(
        FIELDS,
        worlds,
        lambda v: [
            scope(worlds[v]),
            beds(worlds[v], 0),
            beds(worlds[v], 2),
            offcut(
                "Unmounted scale cover with an incompatible keyed foot",
                "shaft",
                color=TEAL,
            ),
        ],
        answer,
    )

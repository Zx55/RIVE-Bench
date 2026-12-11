"""Changing asymmetric moving envelope at two fixed notch sections."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    CREAM,
    Plate,
    layout,
)
from spatial_benchmark.dataset.authoring.workshop_fixture.marking import (
    ALLOY,
    BLACK,
    BLUE,
    IRON,
    RED,
    arrow,
    grid,
    offcut,
    rail,
    tag,
)

CASE_ID = "shelf_locking_rails"
TITLE = "Locking rail notches"
QUERY = "asymmetric_two_section_peg_notch_clearance"
QUESTION = (
    "Which mountings leave a gap on both sides of the guided peg at both marked "
    "notches? The peg stays upright. Select all that apply. One or more may be correct."
)
OPTIONS = {k: f"Mounting {k}" for k in "ABCD"}
NAMES = (
    "l1",
    "r1",
    "l2",
    "r2",
    "c1",
    "c2",
    *(f"{k}{suffix}" for k in "ABCD" for suffix in ("l1", "r1", "l2", "r2")),
)
BASE = dict(
    zip(
        NAMES,
        (2, 2, 3, 1, 4, 3, 1, 7, -1, 6, 3, 9, -1, 6, -1, 4, -1, 6, 1, 7, 2, 6),
        strict=True,
    )
)
TWIN = BASE | {"Dl2": -1}

CONTROLS = {
    "wider_d": (TWIN, "AD"),
    "slimmer_upper": (BASE | {"l1": 0}, "AB"),
    "other_first_guide_center": (BASE | {"c1": 6}, "B"),
    "more_open_first_b": (BASE | {"Bl1": 1}, "AB"),
}


def answer(s: dict[str, int]) -> str:
    return "".join(
        k
        for k in "ABCD"
        if all(
            s[k + "l" + t] < s["c" + t] - s["l" + t]
            and s["c" + t] + s["r" + t] < s[k + "r" + t]
            for t in "12"
        )
    )


def body(s: dict[str, int]) -> Plate:
    plate = Plate("Actual peg profile with two notch heights", 16, 10)
    pitch = 0.95
    for j, t in enumerate("12"):
        y = 2.3 - 4.0 * j
        left, right = s["l" + t], s["r" + t]
        plate.rect(
            ((right - left) * pitch / 2, y),
            ((right + left) * pitch, 1.23),
            BLUE if j == 0 else RED,
            depth=0.55,
            z=0.24,
        )
        plate.strip((0, y - 0.84), (0, y + 0.84), CREAM, width=0.09, z=0.538)
        rail(
            plate,
            "p" + t,
            y - 1.25,
            (("l" + t, left, BLUE), ("r" + t, right, RED)),
            label="SECTION " + t,
            start=-2.5,
            count=6,
        )
    return plate


def guide(s: dict[str, int]) -> Plate:
    plate = Plate("Side registration of the two marked guide centers", 16, 10)
    axes = grid(plate, "guide", (-5.1, -2.0), 10, 5, 0.78, back=ALLOY)
    points = [(-5.1 + 0.78 * s["c1"], 1.12), (-5.1 + 0.78 * s["c2"], -1.22)]
    plate.strip((points[0][0], 3.13), points[0], BLACK, width=0.34, z=0.26)
    plate.strip(points[0], points[1], BLACK, width=0.34, z=0.26)
    plate.strip(points[1], (points[1][0], -2.60), BLACK, width=0.34, z=0.26)
    for j, (x, y) in enumerate(points, 1):
        name = f"c{j}"
        axes[0].read(plate, name, s[name], y, RED if j == 2 else BLUE, z=0.43)
        arrow(plate, (x + 1.72, y), (x + 0.30, y), RED if j == 2 else BLUE)
        tag(plate, (x + 2.83, y), f"NOTCH {j}", size=0.48)
    return plate


def gaps(s: dict[str, int], t: str) -> Plate:
    plate = Plate(f"Actual opposed mounting stops, notch {t}", 17, 10)
    ox = -4.61
    pitch = 0.98
    tag(plate, (0.0, 4.43), f"NOTCH {t}", size=0.47)
    for j, k in enumerate("ABCD"):
        y = 3.10 - 2.08 * j
        left, right = s[k + "l" + t], s[k + "r" + t]
        outer_l = ox - 2.1
        outer_r = ox + 9.8
        xl, xr = ox + pitch * left, ox + pitch * right
        for a, b in ((outer_l, xl), (xr, outer_r)):
            plate.rect(((a + b) / 2, y + 0.53), (b - a, 0.48), IRON, depth=0.42, z=0.24)
        rail(
            plate,
            k,
            y,
            ((k + "l" + t, left, BLUE), (k + "r" + t, right, RED)),
            label="",
            start=ox,
            pitch=pitch,
            count=9,
            left=2,
        )
        tag(plate, (-7.33, y), k, size=0.56)
    return plate


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(
        NAMES,
        worlds,
        lambda v: [
            body(worlds[v]),
            guide(worlds[v]),
            gaps(worlds[v], "1"),
            gaps(worlds[v], "2"),
            offcut("Perpendicular short extrusion with a fixed ragged foot", "notch"),
        ],
        answer,
    )

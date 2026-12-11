"""Recess depths after joining the two keyed mating faces."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    BRASS,
    CREAM,
    Plate,
    layout,
)
from spatial_benchmark.dataset.authoring.workshop_fixture.marking import (
    ALLOY,
    BLACK,
    BLUE,
    COLORS,
    IRON,
    RED,
    WOOD,
    arrow,
    rail,
    tag,
)

CASE_ID = "complementary_face_blocks"
TITLE = "Complementary face blocks"
QUERY = "signed_recess_depth_after_opposed_face_mating"
QUESTION = (
    "Bring the marked faces together flush, keeping both arrows pointing up. "
    "Which probes can seat from the outside to their collars without touching "
    "a tongue? Select all that apply. One or more may be correct."
)
OPTIONS = {k: f"Probe {k}" for k in "ABCD"}
NAMES = (
    *(k + "well" for k in "ABCD"),
    *(k + "tongue" for k in "ABCD"),
    "flip",
    *(k + "probe" for k in "ABCD"),
)
BASE = dict(zip(NAMES, (5, 5, 6, 6, 4, 2, 3, 1, 1, 4, 2, 2, 5), strict=True))
TWIN = BASE | {"Cprobe": 6, "Dprobe": 2}
CONTROLS = {
    "thicker_near": (BASE | {"Awell": 7}, "AC"),
    "same_side_order": (BASE | {"flip": 0}, "BC"),
}


def answer(s: dict[str, int]) -> str:
    order = "BADC" if s["flip"] else "ABCD"
    return "".join(
        k
        for k, t in zip("ABCD", order, strict=True)
        if s[k + "probe"] < s[k + "well"] - s[t + "tongue"]
    )


def cut_face(s: dict[str, int], tongue: bool) -> Plate:
    part = "tongue" if tongue else "well"
    plate = Plate(
        f"Front of the {'inserting' if tongue else 'recessed'} corner block", 18, 11
    )
    backing = WOOD if tongue else ALLOY
    plate.rect((-3.49, 0.64), (8.72, 7.52), backing, depth=0.18, z=0.24)
    face_height = 1.01
    depth_pitch = 0.11
    if tongue:
        plate.rect((-3.49, 0.64), (8.35, 7.31), IRON, depth=0.72, z=0.65)
    for i, k in enumerate("ABCD"):
        ix, iy = i % 2, i // 2
        x = -5.70 + 4.42 * ix
        y = 2.46 - 3.64 * iy
        color = COLORS[i] if not tongue else BRASS
        depth = s[k + part] * depth_pitch
        if tongue:
            plate.rect(
                (x, y), (1.13, 1.44), color, depth=depth, z=face_height + depth / 2
            )
        else:
            lower = face_height - depth
            plate.rect((x, y), (1.62, 1.81), BLACK, depth=0.06, z=lower - 0.03)
            plate.disk((x, y), 0.20, IRON, z=lower + 0.01)
            for side in (-1, 1):
                plate.rect(
                    (x + side * 1.43, y),
                    (1.24, 3.21),
                    IRON,
                    depth=0.64,
                    z=face_height - 0.32,
                )
                plate.rect(
                    (x, y + side * 1.25),
                    (1.62, 0.70),
                    IRON,
                    depth=0.64,
                    z=face_height - 0.32,
                )
            plate.rect((x + 0.94, y + 0.34), (0.19, 0.40), color, depth=0.07, z=1.048)
        tag(plate, (x, y - 1.20), str(i + 1) if tongue else k, size=0.44, z=1.037)
        rail(
            plate,
            k,
            2.63 - 1.75 * i,
            ((k + part, s[k + part], color),),
            label=str(i + 1) if tongue else k,
            start=1.83,
            pitch=0.82,
            count=7,
        )
    arrow(plate, (-3.38, -2.54), (-3.38, 3.67), CREAM, width=0.09, z=1.04)
    tag(
        plate,
        (-3.35, 4.72),
        "FAR MATING FACE" if tongue else "NEAR MATING FACE",
        size=0.48,
    )
    return plate


def orientation(s: dict[str, int]) -> Plate:
    plate = Plate("Jig with the two upright mating arrows aimed at the joint", 17, 10)
    plate.rect((-3.85, 0.98), (3.78, 5.0), ALLOY, depth=0.62, z=0.23)
    plate.rect((3.83, 0.98), (3.78, 5.0), WOOD, depth=0.62, z=0.23)
    for x, finish in ((-3.83, BLUE), (3.83, RED)):
        y = 1.45
        arrow(plate, (x, -0.82), (x, 2.57), finish, width=0.14, z=0.58)
        tag(plate, (x, y + 1.62), "UP", size=0.46, z=0.58)
    xsign = 1 if s["flip"] else -1
    arrow(plate, (-1.71, 1.20), (-0.27, 1.20), BLUE)
    arrow(plate, (1.68 * xsign, 0.81), (0.27 * xsign, 0.81), RED)
    plate.strip((0, -1.60), (0, 3.49), BLACK, width=0.075, z=0.306)
    tag(plate, (0.0, 4.00), "FLUSH GUIDED JOINT", size=0.46)
    rail(
        plate,
        "flip",
        -3.32,
        (("flip", s["flip"], RED),),
        label="",
        start=-2.2,
        pitch=4.41,
        count=1,
    )
    tag(plate, (-2.29, -4.04), "SAME FACING", size=0.37)
    tag(plate, (2.30, -4.04), "FACES OPPOSING", size=0.37)
    return plate


def probes(s: dict[str, int]) -> Plate:
    plate = Plate("Probe lengths from insertion shoulder to free tip", 17, 10)
    for i, k in enumerate("ABCD"):
        color = COLORS[i]
        y = 3.37 - 2.13 * i
        end = -3.76 + 0.86 * s[k + "probe"]
        plate.rect((-3.92, y + 0.55), (0.40, 0.76), IRON, depth=0.40, z=0.26)
        plate.strip((-3.76, y + 0.58), (end, y + 0.58), color, width=0.26, z=0.35)
        plate.disk((end, y + 0.58), 0.116, color, z=0.37)
        rail(
            plate,
            k,
            y,
            ((k + "probe", s[k + "probe"], color),),
            label=k,
            start=-3.76,
            pitch=0.86,
            count=7,
        )
    return plate


def sample() -> Plate:
    plate = Plate("Separate blind tooling block with circular captive bosses", 16, 10)
    plate.rect((-0.32, 0.15), (8.77, 5.6), BLACK, depth=0.60, z=0.28)
    for x, y in ((-2.59, -1.35), (-2.59, 1.57), (2.23, -1.35), (2.23, 1.57)):
        plate.disk((x, y), 0.62, IRON, z=0.63)
        plate.disk((x, y), 0.285, BRASS, z=0.69)
        plate.disk((x, y), 0.13, BLACK, z=0.72)
    for x in (-4.47, 3.84):
        plate.strip((x, -2.31), (x, 2.71), CREAM, width=0.05, z=0.605)
    return plate


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(
        NAMES,
        worlds,
        lambda v: [
            cut_face(worlds[v], False),
            cut_face(worlds[v], True),
            orientation(worlds[v]),
            probes(worlds[v]),
            sample(),
        ],
        answer,
    )

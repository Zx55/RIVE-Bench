"""Keyed covers swing into the same fixed perforated viewing mask."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    BRASS,
    CREAM,
    Plate,
    layout,
)
from spatial_benchmark.dataset.authoring.survey_exhibit.survey_features import Axis
from spatial_benchmark.dataset.authoring.workshop_fixture.marking import (
    ALLOY,
    AMBER,
    BLACK,
    BLUE,
    COLORS,
    IRON,
    arrow,
    rail,
    tag,
)

CASE_ID = "two_hinged_covers"
TITLE = "Two-faced hinged aperture covers"
QUERY = "perpendicular_sight_through_independently_folded_covers"
QUESTION = (
    "Fit the loose covers, shown in their open orientations, to the installed "
    "hinges of the same color and fold them shut. Looking straight at the closed "
    "frame, which marked openings give a view of the bench? Select all that apply."
)
OPTIONS = {k: f"Opening {k}" for k in "ABCD"}
NAMES = (
    *(f"{kind}{k}{axis}" for kind in "bo" for k in range(4) for axis in "xy"),
    "blue",
    "ochre",
    *(k + a for k in "ABCD" for a in "xy"),
)
BASE = dict(
    zip(
        NAMES,
        (1, 0, 4, 2, 1, 3, 2, 1, 3, 4, 0, 2, 3, 1, 1, 3, 0, 1, 3, 0, 1, 1, 0, 2, 2, 1),
        strict=True,
    )
)
TWIN = BASE | {"blue": 1, "ochre": 0}
CONTROLS = {
    "moved_blue_hole": (BASE | {"b0x": 2}, "C"),
    "moved_ochre_hole": (BASE | {"o1x": 1}, "A"),
    "swapped_hinge_pair": (TWIN, "B"),
    "moved_fixed_opening": (BASE | {"Cx": 1}, "A"),
}


def answer(s: dict[str, int]) -> str:
    layers = []
    for kind, axis in (("b", s["blue"]), ("o", s["ochre"])):
        local = [(s[f"{kind}{k}x"], s[f"{kind}{k}y"]) for k in range(4)]
        layers.append({(4 - x, y) if axis == 0 else (x, 4 - y) for x, y in local})
    return "".join(
        k for k in "ABCD" if (s[k + "x"], s[k + "y"]) in layers[0] & layers[1]
    )


def perforated_grid(
    plate: Plate,
    name: str,
    origin: tuple[float, float],
    pitch: float,
    color: tuple[int, int, int],
    holes: dict[str, tuple[int, int]],
) -> None:
    """Machine square windows through the panel while marking their aligned rims."""
    ox, oy = origin
    ax = Axis(name + "x", "x", ox, oy - 0.76, pitch, 4)
    ay = Axis(name + "y", "y", oy, ox - 0.76, pitch, 4)
    ax.draw(plate)
    ay.draw(plate)
    cutouts = set(holes.values())
    for x in range(5):
        for y in range(5):
            cx = ax.point(x)[0]
            cy = ay.point(y)[1]
            if (x, y) not in cutouts:
                plate.rect(
                    (cx, cy), (pitch - 0.009, pitch - 0.009), color, depth=0.21, z=0.20
                )
                continue
            lip = 0.32
            side = (pitch - 2 * lip) / 2
            move = lip + side / 2
            for sign in (-1, 1):
                plate.rect(
                    (cx + sign * move, cy), (side, pitch), color, depth=0.21, z=0.20
                )
                plate.rect(
                    (cx, cy + sign * move), (2 * lip, side), color, depth=0.21, z=0.20
                )
    for key, (x, y) in holes.items():
        cx, cy = (ax.point(x)[0], ay.point(y)[1])
        ax.read(plate, key + "x", x, cy + 0.49, CREAM, z=0.39, radius=0.083)
        ay.read(plate, key + "y", y, cx + 0.49, CREAM, z=0.39, radius=0.083)


def panel(s: dict[str, int], kind: str) -> Plate:
    blue = kind == "b"
    tone = BLUE if blue else AMBER
    plate = Plate(
        f"Open {'blue' if blue else 'ochre'} cover viewed from outside", 17, 11
    )
    x0, y0 = -3.0, -3.46
    step = 1.41
    holes = {f"{kind}{k}": (s[f"{kind}{k}x"], s[f"{kind}{k}y"]) for k in range(4)}
    perforated_grid(plate, kind, (x0, y0), step, tone, holes)
    # Both loose leaves have the same unkeyed fittings on their top and right edges.
    for pos in range(4):
        along = step * (pos + 0.5)
        edge = step * 4.5 + 0.14
        for xy, size in (
            ((x0 + edge, y0 + along), (0.38, 0.66)),
            ((x0 + along, y0 + edge), (0.66, 0.38)),
        ):
            plate.rect(xy, size, ALLOY, depth=0.42, z=0.20)
            plate.disk(xy, 0.09, BLACK, z=0.43)
    caption = "LOOSE BLUE COVER" if blue else "LOOSE OCHRE COVER"
    tag(plate, (-0.22, 4.13), caption, size=0.46)
    arrow(plate, (-5.10, -1.02), (-5.10, 1.92), tone)
    tag(plate, (-5.10, 2.34), "UP", size=0.43)
    return plate


def frame(s: dict[str, int]) -> Plate:
    plate = Plate("The installed frame and its two color-keyed hinges", 18, 11)
    tag(plate, (-2.99, 4.12), "INSTALLED FRAME", size=0.45)
    for x, y, w, h in (
        (-6.40, 0.18, 0.34, 7.15),
        (0.42, 0.18, 0.34, 7.15),
        (-2.99, -3.23, 7.15, 0.33),
        (-2.99, 3.58, 7.15, 0.33),
    ):
        plate.rect((x, y), (w, h), IRON, depth=0.47, z=0.20)
    for i, (part, color) in enumerate((("blue", BLUE), ("ochre", AMBER))):
        axis = s[part]
        for j in range(4):
            pos = (-6.40, -1.94 + 1.41 * j) if axis == 0 else (-5.11 + 1.41 * j, -3.23)
            plate.rect(
                pos,
                (0.39, 0.66) if axis == 0 else (0.66, 0.39),
                color,
                depth=0.19,
                z=0.53,
            )
            plate.disk(pos, 0.11, BRASS, z=0.66)
        y = 1.28 - 2.01 * i
        rail(
            plate,
            part,
            y,
            ((part, axis, color),),
            label="",
            start=2.36,
            pitch=2.72,
            count=1,
        )
        tag(plate, (3.78, y + 0.65), part.upper() + " HINGE", size=0.46)
        tag(plate, (2.37, y - 0.74), "LEFT", size=0.37)
        tag(plate, (5.07, y - 0.74), "BOTTOM", size=0.37)
    return plate


def openings(s: dict[str, int]) -> Plate:
    plate = Plate(
        "Outside view of four lettered square holes in the fixed frame", 16, 10
    )
    x0, y0 = -2.9, -3.17
    step = 1.43
    holes = {k: (s[k + "x"], s[k + "y"]) for k in "ABCD"}
    perforated_grid(plate, "mask", (x0, y0), step, ALLOY, holes)
    for j, (key, (x, y)) in enumerate(holes.items()):
        px, py = (x0 + x * step, y0 + y * step)
        plate.rect((px + 0.57, py - 0.44), (0.25, 0.24), COLORS[j], depth=0.035, z=0.37)
        tag(plate, (px + 0.60, py + 0.38), key, size=0.46, z=0.48)
    tag(plate, (0.02, 3.80), "FIXED OPENING FRAME", size=0.49)
    return plate


def cassette() -> Plate:
    plate = Plate("Wall-mounted slide cassette with diagonal pins", 17, 9)
    tag(plate, (-0.16, 3.51), "SERVICE SPARE / SLIDE CASSETTE", size=0.45)
    plate.rect((-0.16, 0.1), (10.5, 5.88), IRON, depth=0.29, z=0.17)
    plate.rect((-0.16, 0.1), (8.3, 4.13), BLUE, depth=0.51, z=0.30)
    for x, y in ((-3.05, -1.25), (-1.13, 1.03), (1.22, -1.04), (2.65, 1.18)):
        plate.rect((x, y), (0.76, 0.68), BLACK, depth=0.15, z=0.59)
    for pt in ((-4.87, 1.98), (4.29, -1.82)):
        plate.disk(pt, 0.42, AMBER, z=0.63)
        plate.disk(pt, 0.20, BLACK, z=0.67)
    return plate


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(
        NAMES,
        worlds,
        lambda v: [
            panel(worlds[v], "b"),
            panel(worlds[v], "o"),
            frame(worlds[v]),
            openings(worlds[v]),
            cassette(),
        ],
        answer,
    )

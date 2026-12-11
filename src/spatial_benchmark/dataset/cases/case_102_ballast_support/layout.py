"""Three observed ballast solids and an indexed bent translation guide."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    PAINT,
    Plate,
    layout,
)
from spatial_benchmark.dataset.authoring.survey_exhibit.survey_features import Axis

CASE_ID = "ballast_support"
TITLE = "Ballast quay supports"
QUESTION = (
    "Which support regions contain the balancing point of the three blocks throughout "
    "the marked transfer? The orange block follows the guide while the others stay "
    "fixed. The blocks are solid boxes of the same material. Select all that apply. "
    "One or more choices may be correct."
)
OPTIONS = {letter: f"Region {letter}" for letter in "ABCD"}
QUERY = "weighted_center_containment_throughout_indexed_transfer"
EDGE = ("x0", "x1", "y0", "y1")
NAMES = (
    *(f"block{i}{k}" for i in range(3) for k in EDGE),
    *(f"height{i}" for i in range(3)),
    *(f"region{letter}{k}" for letter in "ABCD" for k in EDGE),
    *(f"guide{i}{k}" for i in range(4) for k in "xy"),
)
BASE = dict(
    zip(
        NAMES,
        (
            2,
            6,
            0,
            4,
            15,
            17,
            15,
            21,
            -2,
            2,
            13,
            15,
            1,
            1,
            3,
            2,
            8,
            6,
            14,
            0,
            12,
            0,
            12,
            2,
            6,
            8,
            14,
            2,
            8,
            14,
            18,
            0,
            14,
            4,
            14,
            4,
            8,
            0,
            8,
        ),
        strict=True,
    )
)
TWIN = BASE | {"guide1x": 0, "guide2x": 0, "guide1y": 12, "guide2y": 10}


def corners(state: dict[str, int], prefix: str) -> tuple[int, int, int, int]:
    return tuple(state[prefix + k] for k in EDGE)


def mass(state: dict[str, int], i: int) -> int:
    x0, x1, y0, y1 = corners(state, f"block{i}")
    return (x1 - x0) * (y1 - y0) * state[f"height{i}"]


def answer(state: dict[str, int]) -> str:
    weights = tuple(mass(state, i) for i in range(3))
    denominator = 2 * sum(weights)
    parts = tuple(corners(state, f"block{i}") for i in range(2))
    xs = sum(
        (data[0] + data[1]) * m for data, m in zip(parts, weights[:2], strict=True)
    )
    ys = sum(
        (data[2] + data[3]) * m for data, m in zip(parts, weights[:2], strict=True)
    )
    samples = [
        (
            xs + 2 * state[f"guide{i}x"] * weights[2],
            ys + 2 * state[f"guide{i}y"] * weights[2],
        )
        for i in range(4)
    ]
    passing = []
    for letter in "ABCD":
        lo, hi, back, front = (
            v * denominator for v in corners(state, f"region{letter}")
        )

        def inside(point: tuple[int, int]) -> bool:
            x, y = point
            if letter == "B":
                return lo <= x and back <= y and x + y <= hi + back
            return lo <= x <= hi and back <= y <= front

        if all(map(inside, samples)):
            passing.append(letter)
    return "".join(passing)


CONTROLS = {}


def grid(plate: Plate, ax: Axis, ay: Axis) -> None:
    ax.draw(plate)
    ay.draw(plate)
    for i in range(0, ax.count + 1, 2):
        p, q = (ax.point(i, ay.start), ax.point(i, ay.start + ay.count * ay.pitch))
        plate.strip(p, q, (106, 113, 112), width=0.025, z=0.173)
    for i in range(0, ay.count + 1, 2):
        p, q = (ay.point(i, ax.start), ay.point(i, ax.start + ax.count * ax.pitch))
        plate.strip(p, q, (117, 119, 109), width=0.025, z=0.174)


def observation(
    plate: Plate,
    state: dict[str, int],
    name: str,
    ax: Axis,
    ay: Axis,
    color: tuple[int, int, int],
    *,
    triangle: bool = False,
) -> None:
    a, b, c, d = corners(state, name)
    x0, y0 = ax.point(a, ay.point(c)[1])
    x1, y1 = ax.point(b, ay.point(d)[1])
    if triangle:
        for p, q in (((x0, y0), (x0, y1)), ((x0, y1), (x1, y0)), ((x1, y0), (x0, y0))):
            plate.strip(p, q, color, width=0.105, z=0.238)
    else:
        plate.rect(
            ((x0 + x1) / 2, (y0 + y1) / 2),
            (x1 - x0, y1 - y0),
            color,
            depth=0.20,
            z=0.24,
        )
    for idx, (x, y) in enumerate(((a, c), (b, d))):
        if triangle and idx == 1:
            ax.read(plate, name + "x1", x, y0, color, z=0.39, radius=0.096)
            ay.read(plate, name + "y1", y, x0, color, z=0.39, radius=0.096)
            continue
        key = f"corner{name}{idx}"
        ax.read(
            plate,
            name + f"x{idx}",
            x,
            ay.point(y)[1],
            color,
            z=0.39,
            radius=0.087,
            marker=key,
        )
        ay.read(plate, name + f"y{idx}", y, ax.point(x)[0], color, marker=key)


def fixtures(state: dict[str, int]) -> Plate:
    plate = Plate("Ballast footprints on the transfer deck")
    a = Axis("deckX", "x", -4.96, -3.64, 0.32, 22)
    b = Axis("deckY", "y", -3.35, -6.26, 0.32, 22)
    grid(plate, a, b)
    for i in range(3):
        observation(plate, state, f"block{i}", a, b, PAINT[i])
    plate.label((4.22, 2.2), "BLOCK PLAN", size=0.38)
    return plate


def height_rack(state: dict[str, int]) -> Plate:
    plate = Plate("Indexed ballast heights")
    for i, x in enumerate((-4.9, 0, 4.9)):
        scale = Axis(f"height{i}", "y", -2.73, x - 0.86, 1.08, 6)
        scale.draw(plate, z=0.33)
        n = state[f"height{i}"]
        plate.rect((x, 0.14), (3.01, 6.71), (125, 140, 143), depth=0.18, z=0.158)
        top = scale.point(n)[1]
        plate.rect(
            (x + 0.28, (top - 2.73) / 2),
            (1.13, top + 2.73),
            PAINT[i],
            depth=0.22,
            z=0.266,
        )
        scale.read(plate, f"height{i}", n, x + 0.28, PAINT[i], z=0.41)
    return plate


def supports(state: dict[str, int], letters: str) -> Plate:
    plate = Plate(f"Shore support regions {letters}")
    for idx, letter in enumerate(letters):
        ox = -5.36 + 8.02 * idx
        scale = 0.337
        a = Axis(f"s{letter}x", "x", ox, -3.69, scale, 14)
        b = Axis(f"s{letter}y", "y", -3.35, ox - 0.48, scale, 22)
        grid(plate, a, b)
        observation(
            plate,
            state,
            f"region{letter}",
            a,
            b,
            PAINT["ABCD".index(letter)],
            triangle=letter == "B",
        )
        heading = (ox + 1.94, 3.64)
        plate.rect(heading, (2.60, 0.60), (227, 220, 196), depth=0.09, z=0.21)
        plate.label(heading, f"REGION {letter}", size=0.43)
    return plate


def guide(state: dict[str, int]) -> Plate:
    plate = Plate("Bent guide and its four mounting studs")
    a = Axis("guideX", "x", -3.63, -3.64, 0.41, 12)
    b = Axis("guideY", "y", -3.32, -4.53, 0.41, 17)
    grid(plate, a, b)
    poses = tuple((state[f"guide{i}x"], state[f"guide{i}y"]) for i in range(4))
    points = tuple(a.point(x, b.point(y)[1]) for x, y in poses)
    for i, (p, q) in enumerate(zip(points, points[1:], strict=False)):
        plate.strip(p, q, (161, 103, 65), width=0.22, z=0.229 + i * 0.001)
    for i, (x, y) in enumerate(poses):
        a.read(
            plate, f"guide{i}x", x, points[i][1], PAINT[2], z=0.34, marker=f"guide{i}"
        )
        b.read(plate, f"guide{i}y", y, points[i][0], PAINT[2], marker=f"guide{i}")
        plate.label((points[i][0] + 0.30, points[i][1] + 0.24), str(i + 1), size=0.32)
    plate.label((3.7, 2.1), "ORANGE GUIDE", size=0.35)
    return plate


def spare() -> Plate:
    plate = Plate("Retired hollow carrying crate")
    plate.rect((0, 0), (6.22, 3.54), (157, 106, 62), depth=0.21, z=0.235)
    plate.rect((0, 0), (5.34, 2.71), (55, 68, 70), depth=0.10, z=0.305)
    for x in (-2.89, 2.89):
        plate.rect((x, 0), (0.29, 3.61), (147, 100, 56), depth=0.43, z=0.33)
    for y in (-1.6, 1.6):
        plate.rect((0, y), (6.14, 0.31), (147, 100, 56), depth=0.43, z=0.331)
    plate.label((0, -3.32), "OLD HOLLOW TOOL CRATE", size=0.39)
    return plate


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}

    def plates(v: str) -> list[Plate]:
        state = worlds[v]
        return [
            fixtures(state),
            height_rack(state),
            supports(state, "AB"),
            supports(state, "CD"),
            guide(state),
            spare(),
        ]

    return layout(NAMES, worlds, plates, answer)

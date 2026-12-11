"""Two physically indexed walkway sections and a dark-sleeve false match."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    BRASS,
    CREAM,
    INK,
    PAINT,
    Plate,
    Point2,
    layout,
)

CASE_ID = "walkway_terminal"
TITLE = "Walkway terminal"
QUESTION = (
    "From the plain green stud, follow the wooden walkway through its brass-rimmed joint. "
    "Which letter marks the far end? Choose one."
)
OPTIONS = {letter: f"Pad {letter}" for letter in "ABCD"}
QUERY = "reachable_end_across_matching_collar_seam"
NAMES = ("start", "out0", "out1")
BASE = {"start": 0, "out0": 1, "out1": 0}
TWIN = BASE | {"out0": 2}
CONTROLS = {"other_joint": (BASE | {"start": 1}, "A")}
RIM_KEYS = (PAINT[1], PAINT[3])


def answer(state: dict[str, int]) -> str:
    return "ABCD"[state[f"out{state['start']}"]]


def walkway(plate: Plate, knots: tuple[Point2, ...], index: int) -> None:
    brown = (140, 91, 51)
    for j, (a, b) in enumerate(zip(knots, knots[1:], strict=False)):
        plate.strip(a, b, brown, width=0.42, z=0.183 + 0.003 * j + index * 0.003)
        for k in range(1, 5):
            t = k / 5
            point = tuple(p + t * (q - p) for p, q in zip(a, b, strict=True))
            plate.rect(
                point, (0.14, 0.23), (169, 115, 69), depth=0.07, z=0.208 + 0.001 * j
            )
    for point in knots[1:-1]:
        plate.disk(point, 0.237, brown, z=0.205 + index * 0.005)


def joint(plate: Plate, xy: Point2, i: int, name: str) -> None:
    plate.disk(xy, 0.31, BRASS, z=0.244)
    plate.stud(name, xy, RIM_KEYS[i], radius=0.172, z=0.279)
    for dx in (-0.26, 0.26):
        plate.rect((xy[0] + dx, xy[1]), (0.055, 0.114), INK, depth=0.039, z=0.269)


def beginning(state: dict[str, int]) -> Plate:
    plate = Plate("Wood approach directly beside the plain green stud")
    plate.rect((1.40, 0), (1.23, 7.05), (91, 108, 108), depth=0.18, z=0.13)
    starts = ((-6.14, 1.46), (-6.15, -2.88))
    ends = ((5.57, 0.87), (5.60, -2.33))
    for i, junction in enumerate(ends):
        left = starts[i]
        if i == 0:
            poses = (
                left,
                (-4.27, left[1]),
                (-4.27, 2.75),
                (2.14, 2.75),
                (2.14, junction[1]),
                junction,
            )
        else:
            poses = (
                left,
                (-3.00, left[1]),
                (-3.00, -1.89),
                (2.16, -1.89),
                (2.16, junction[1]),
                junction,
            )
        walkway(plate, poses, i)
        joint(plate, junction, i, f"ring{i}")
        shape = PAINT[0] if i == state["start"] else CREAM
        plate.stud(f"start{i}", left, shape, radius=0.24, z=0.26)
        dx = -0.55
        plate.stud(
            f"end{i}",
            (junction[0] + dx, junction[1]),
            (180, 125, 68),
            radius=0.083,
            z=0.26,
        )
    return plate


def beyond(state: dict[str, int]) -> Plate:
    plate = Plate("Matching seam turned to the other view")
    arrivals = ((-5.50, -0.37), (-5.55, -2.85))
    stations = tuple((5.53, y) for y in (-2.90, -0.87, 0.81, 2.48))
    for i, junction in enumerate(arrivals):
        target = stations[state[f"out{i}"]]
        lead = (-2.2 + 0.7 * i, junction[1])
        bend = (lead[0], target[1])
        walkway(plate, (junction, lead, bend, target), i)
        joint(plate, junction, i, f"ring{i}")
        plate.stud(
            f"end{i}",
            (target[0] - 0.58, target[1]),
            (180, 125, 68),
            radius=0.081,
            z=0.26,
        )
    for j, (x, y) in enumerate(stations):
        plate.disk((x, y), 0.38, CREAM, z=0.222)
        plate.stud(f"label{j}", (x - 0.18, y), INK, radius=0.112, z=0.273)
        plate.label((x + 0.14, y), "ABCD"[j], size=0.43)
    plate.strip((1.78, 2.48), (3.55, 2.48), (133, 97, 56), width=0.42, z=0.186)
    return plate


def foil() -> Plate:
    plate = Plate("An alternate collar on an unattached steel stair")
    plate.rect((0, 0), (10.2, 0.98), (137, 85, 49), depth=0.34, z=0.23)
    plate.rect((-2.7, 0), (1.45, 1.55), (132, 143, 149), depth=0.30, z=0.41)
    plate.disk((-2.7, 0), 0.58, (184, 185, 176), z=0.59)
    plate.disk((-2.7, 0), 0.37, PAINT[1], z=0.645)
    plate.strip((-2.99, -0.29), (-2.41, 0.29), INK, width=0.13, z=0.689)
    for x in (0.6, 1.6, 2.6, 3.6):
        plate.rect((x, 0), (0.58, 1.25), (149, 109, 76), depth=0.24, z=0.32)
    return plate


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}

    def plates(v: str) -> list[Plate]:
        state = worlds[v]
        return [beginning(state), beyond(state), foil()]

    return layout(NAMES, worlds, plates, answer)

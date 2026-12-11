"""Register the three nadir photos in one plan and bound all geometric inputs."""

from math import ceil, floor

from spatial_benchmark.dataset.authoring.spec import Record

from ..layout import EDGE_X, INDEX_Y

Band = tuple[float, float]
ERROR = 1.10
DX = 1000 * (EDGE_X[1] - EDGE_X[0])
DY = 1000 * (INDEX_Y[1] - INDEX_Y[0])


def bound(x: float) -> Band:
    return x - ERROR, x + ERROR


def add(x: Band, y: Band) -> Band:
    return x[0] + y[0], x[1] + y[1]


def sub(x: Band, y: Band) -> Band:
    return x[0] - y[1], x[1] - y[0]


def scale(x: Band, b: float) -> Band:
    if b < 0:
        raise ValueError("Paving reference scale must be positive.")
    return x[0] * b, x[1] * b


def avg(x: Band, y: Band) -> Band:
    return scale(add(x, y), 0.5)


def div(x: Band, y: Band) -> Band:
    if y[0] <= 0:
        raise ValueError(
            "Two visible tracing anchors do not define a positive image scale."
        )
    possibilities = [a / b for a in x for b in y]
    return min(possibilities), max(possibilities)


def out(x: Band) -> list[int]:
    return [floor(x[0]), ceil(x[1])]


def pin(marks: Record, role: str) -> list[list[int]]:
    left, right = marks["tiles"]
    px, py = map(bound, marks["pin"])
    lx, rx = bound(left[0]), bound(right[0])
    center_x = avg(lx, rx)
    tile_y = avg(bound(left[1]), bound(right[1]))
    pixels_per_mm = scale(sub(rx, lx), 1 / DX)
    near_y = 1000 * INDEX_Y[0 if role == "near" else 1]
    return [
        out(div(sub(px, center_x), pixels_per_mm)),
        out(add((near_y, near_y), div(sub(tile_y, py), pixels_per_mm))),
    ]


def plan(marks: Record) -> Record:
    sl, sr = marks["south_tiles"]
    nl, nr = marks["north_tiles"]
    x0, x1 = avg(bound(sl[0]), bound(nl[0])), avg(bound(sr[0]), bound(nr[0]))
    y0, y1 = avg(bound(nl[1]), bound(nr[1])), avg(bound(sl[1]), bound(sr[1]))
    sx, sy = scale(sub(x1, x0), 1 / DX), scale(sub(y1, y0), 1 / DY)
    cx, cy = avg(x0, x1), avg(y0, y1)

    def rectangle(edges: list[float]) -> list[list[int]]:
        west, east, south, north = edges
        return [
            out(div(sub(bound(west), cx), sx)),
            out(div(sub(bound(east), cx), sx)),
            out(div(sub(cy, bound(south)), sy)),
            out(div(sub(cy, bound(north)), sy)),
        ]

    return {
        letter: {
            "outer": rectangle(bed["outer"]),
            "notch": rectangle(bed["notch"])
            if bed["has_notch"]
            else [[0, 0] for _ in range(4)],
            "has_notch": bed["has_notch"],
        }
        for letter, bed in marks["beds"].items()
    }


def measure(marks: Record) -> Record:
    return {role: pin(marks[role], role) for role in ("near", "far")} | {
        "beds": plan(marks["plan"])
    }

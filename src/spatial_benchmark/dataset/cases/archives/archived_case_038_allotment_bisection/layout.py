"""Plan polygons and pin positions for an allotment area divider."""

from dataclasses import dataclass, replace

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

Point = tuple[float, float]
PINS_Y = (-6.0, 6.0)
EDGE_X = (-2.02, 2.02)
INDEX_Y = (-5.0, 5.0)
WORLDS = ("base", "without_near", "without_far", "without_plan")
VIEWS = ("tile", "near", "plan", "far", "oracle")
CASE_ID = "allotment_bisection"
TITLE = "Allotment area division"
QUESTION = "On the plan, which bed would a straight line between the two brass pins split most evenly by area?"
QUERY = "which_bed_has_smallest_normalized_area_imbalance"
OPTIONS = {"A": "Beans", "B": "Onions", "C": "Herbs", "D": "Peas"}
LABELS = {"base": "C", "without_near": "A", "without_far": "D", "without_plan": "D"}
CAPTURE_WORLDS = {"base": "base", "twin": "without_near"}
CAMERAS = {
    "tile": ((-0.15, -1.45, 4.10), 2.68, (1060, 233)),
    "near": ((0, -5.62, 8.0), 5.37, (1180, 477)),
    "plan": ((0, 0, 8.0), 10.84, (770, 1430)),
    "far": ((0, 5.62, 8.0), 5.37, (1180, 477)),
    "oracle": ((0, 0, 9.0), 13.13, (750, 1435)),
}


@dataclass(frozen=True)
class Bed:
    label: str
    tint: str
    points: tuple[Point, ...]


def rectangle(label: str, tint: str, x: float, y: float) -> Bed:
    return Bed(
        label,
        tint,
        (
            (x - 0.90, y - 0.70),
            (x + 0.90, y - 0.70),
            (x + 0.90, y + 0.70),
            (x - 0.90, y + 0.70),
        ),
    )


BASE = (
    rectangle("Beans", "blue", -0.148, -3.60),
    Bed(
        "Onions",
        "clay",
        (
            (-1.236, -1.97),
            (0.924, -1.97),
            (0.924, -1.15),
            (-0.226, -1.15),
            (-0.226, -0.43),
            (-1.236, -0.43),
        ),
    ),
    rectangle("Herbs", "green", 0.210, 1.20),
    rectangle("Peas", "rose", 0.068, 3.60),
)


def layout(world: str) -> tuple[tuple[float, float], tuple[Bed, ...]]:
    a, b, c, d = BASE
    if world == "without_near":
        return (-0.38, 0.78), BASE
    if world == "without_far":
        return (-0.78, 0.28), BASE
    if world == "without_plan":
        return (-0.78, 0.78), (
            a,
            b,
            replace(c, label="Peas"),
            replace(d, label="Herbs"),
        )
    return (-0.78, 0.78), BASE


def area(points: tuple[Point, ...]) -> float:
    if not points:
        return 0.0
    return (
        abs(
            sum(
                x0 * y1 - x1 * y0
                for (x0, y0), (x1, y1) in zip(
                    points, points[1:] + points[:1], strict=True
                )
            )
        )
        / 2
    )


def clip(points: tuple[Point, ...], pins: tuple[float, float]) -> tuple[Point, ...]:
    def distance(p: Point):
        return p[0] - (pins[0] + (p[1] + 6) * (pins[1] - pins[0]) / 12)

    result = []
    for a, b in zip(points, points[1:] + points[:1], strict=True):
        da, db = distance(a), distance(b)
        if da >= 0:
            result.append(a)
        if (da < 0 < db) or (db < 0 < da):
            t = da / (da - db)
            result.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
    return tuple(result)


def geometry() -> Record:
    worlds = {}
    for world in WORLDS:
        pins, beds = layout(world)
        named = {}
        for letter, name in OPTIONS.items():
            b = next(bed for bed in beds if bed.label == name)
            xs, ys = zip(*b.points, strict=True)
            footprint = [[round(x * 1000), round(y * 1000)] for x, y in b.points]
            outer = [round(v * 1000) for v in (min(xs), max(xs), min(ys), max(ys))]
            notch = (
                [footprint[3][0], outer[1], footprint[3][1], outer[3]]
                if len(footprint) == 6
                else None
            )
            named[letter] = {
                "tint": b.tint,
                "polygon": footprint,
                "outer": outer,
                "notch": notch,
            }
        worlds[world] = {
            "pins_mm": [round(value * 1000) for value in pins],
            "beds": named,
            "answer": LABELS[world],
        }
    return {
        "worlds": worlds,
        "pins_y_mm": [round(y * 1000) for y in PINS_Y],
        "paver_dx_mm": round((EDGE_X[1] - EDGE_X[0]) * 1000),
        "index_y_mm": [round(y * 1000) for y in INDEX_Y],
    }


def view(index: int, role: str) -> View:
    eye, _, _ = CAMERAS[role]
    return View(index, role, eye, (eye[0], eye[1], 0), 45, role)

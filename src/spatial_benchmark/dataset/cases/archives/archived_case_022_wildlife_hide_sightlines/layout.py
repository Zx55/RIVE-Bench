"""A wildlife observation hide with two off-axis maintenance frames."""

from dataclasses import dataclass, replace
from typing import Self, TypeAlias

from spatial_benchmark.dataset.authoring.spec import Record

Vec2: TypeAlias = tuple[float, float]
Vec3: TypeAlias = tuple[float, float, float]
Mouth: TypeAlias = tuple[float, float, float, float]
Face: TypeAlias = tuple[float, float, Mouth, Mouth]

YELLOW = (226, 176, 83)
TEAL = (92, 149, 148)
COLORS = {
    "A": (116, 147, 166),
    "B": (189, 111, 80),
    "C": (145, 158, 93),
    "D": (158, 136, 176),
}
AXES = {1: (0.8, -0.6), 2: (0.6, 0.8)}
FRAME_CENTERS = {1: (-3.304, 8.728), 2: (3.334, 9.112)}
FRAME_HALF_WIDTH = 1.62
LENS_TAGS = {"A": "fern", "B": "wren", "C": "reed", "D": "owl"}
FRONT: Face = (2.78, 3.18, (-2.63, 2.64, 1.45, 3.20), (-2.49, 2.50, 1.90, 3.04))
REAR: Face = (5.81, 6.22, (-1.80, 1.65, 1.47, 3.10), (-1.56, 0.97, 1.64, 2.90))
STATIONS: tuple[Vec3, ...] = (
    (-2.10, 0.20, 1.48),
    (-0.70, 0.90, 2.50),
    (0.65, -0.80, 1.99),
    (2.32, 1.25, 2.70),
)


@dataclass(frozen=True)
class World:
    name: str
    target: Vec3 = (0.0, 12.0, 2.30)
    chart_shift: float = 0.0
    stations: tuple[Vec3, ...] = STATIONS
    front: Face = FRONT
    rear: Face = REAR

    def frame(self: Self, number: int) -> tuple[Vec2, Vec2]:
        x, y = FRAME_CENTERS[number]
        dx, dy = AXES[number]
        return tuple(
            (
                x + self.chart_shift + sign * FRAME_HALF_WIDTH * dx,
                y + sign * FRAME_HALF_WIDTH * dy,
            )
            for sign in (-1, 1)
        )  # type: ignore[return-value]


BASE = World("base")
WORLDS = (
    BASE,
    replace(BASE, name="without-1", target=(-1.68, 13.26, 2.30)),
    replace(BASE, name="without-2", target=(-1.05, 10.60, 2.30)),
    replace(BASE, name="without-3", target=(-1.27, 12.0, 2.30), chart_shift=-1.27),
    replace(BASE, name="without-4", stations=(*STATIONS[:3], (2.32, -7.42, 2.70))),
    replace(BASE, name="without-5", stations=((-2.10, 0.20, 2.18), *STATIONS[1:])),
    replace(
        BASE,
        name="without-6",
        front=(
            *FRONT[:2],
            (*FRONT[2][:2], 1.41, FRONT[2][3]),
            (*FRONT[3][:2], 1.51, FRONT[3][3]),
        ),
    ),
    replace(
        BASE,
        name="without-7",
        rear=(
            *REAR[:2],
            (REAR[2][0], 1.82, *REAR[2][2:]),
            (REAR[3][0], 1.71, *REAR[3][2:]),
        ),
    ),
)


def ray_at_y(source: Vec3, target: Vec3, y: float) -> Vec2:
    a = (y - source[1]) / (target[1] - source[1])
    return tuple(source[i] + a * (target[i] - source[i]) for i in (0, 2))  # type: ignore[return-value]


def margins(world: World) -> dict[str, dict[str, float]]:
    output = {}
    for label, point in zip("ABCD", world.stations, strict=True):
        rows = {}
        for role, face in (("front", world.front), ("rear", world.rear)):
            y0, y1, near, far = face
            for end, y, mouth in (("near", y0, near), ("far", y1, far)):
                xmin, xmax, zmin, zmax = mouth
                x, z = ray_at_y(point, world.target, y)
                limits = {
                    "left": x - xmin,
                    "right": xmax - x,
                    "bottom": z - zmin,
                    "top": zmax - z,
                }
                rows.update({f"{role}.{end}.{k}": v for k, v in limits.items()})
        output[label] = rows
    return output


def answer(world: World) -> str:
    return "".join(
        label for label, rows in margins(world).items() if min(rows.values()) > 0
    )


def actual_survey_point(world: World, number: int) -> Vec2:
    first, last = world.frame(number)
    ax, ay = last[0] - first[0], last[1] - first[1]
    tx, ty, _ = world.target
    t = ((tx - first[0]) * ax + (ty - first[1]) * ay) / (ax * ax + ay * ay)
    return first[0] + t * ax, first[1] + t * ay


def sightline_frame_clearance(world: World) -> dict[str, float]:
    """Check full positive rays against the two side survey frames in plan."""
    result = {}
    for label in answer(world):
        start = world.stations["ABCD".index(label)]
        tx, ty, _ = world.target
        for number in (1, 2):
            a, b = world.frame(number)
            tangent = (b[0] - a[0], b[1] - a[1])
            normal = (-tangent[1], tangent[0])
            for offset in (-0.05, 0.05):
                c = (a[0] + offset * normal[0], a[1] + offset * normal[1])
                u = (tx - start[0], ty - start[1])
                den = u[0] * tangent[1] - u[1] * tangent[0]
                delta = (c[0] - start[0], c[1] - start[1])
                t = (delta[0] * tangent[1] - delta[1] * tangent[0]) / den
                s = (delta[0] * u[1] - delta[1] * u[0]) / den
                if 0 < t < 1 and -0.26 <= s <= 1.26:
                    raise ValueError(
                        f"A frame blocks positive station {label} in {world.name}."
                    )
                key = f"{label}{number}"
                clear = max(-s, s - 1, -t, t - 1) * 3.24
                result[key] = min(clear, result.get(key, float("inf")))
    return result


SIZE = (2400, 1440)
JOIN_Y = 7.36
BEAD_RADIUS = 0.052
FRAME_OUTER = 2.51
DECK_SPAN = 8.0
LEVEL_Z = 0.115
ROOF_X = (-2.10, 2.08)
ROOF_Y = (10.20, 14.20)
EXPECTED = {world.name: answer(world) for world in WORLDS}
STATES = {world.name: world for world in WORLDS}
AFFECTED_CAPTURES = {
    "without-2": (1, 2, 3),
    "without-3": (1, 2, 3, 4),
    "without-4": (4, 5),
    "without-5": (4, 5),
    "without-6": (4, 6),
    "without-7": (4, 7),
}
ROLE_NAMES = (
    "Amber inspection window",
    "Sage inspection window",
    "Service junction from above",
    "Visitor deck from above",
    "Sight post level survey",
    "First beveled baffle",
    "Second beveled baffle",
)
OPTIONS = {label: name.title() for label, name in LENS_TAGS.items()}
QUESTION = (
    "These seven parallel-projection survey photographs show one wildlife hide. "
    "Images 1 and 2 face its two side inspection windows squarely. Their amber and teal fasteners mark the same window endpoints seen from above in Image 3. "
    "The shared pair of pale circular rail ties aligns the two overhead views, Images 3 and 4. In Images 5–7 the same rails show the same separation and deck level. "
    "The lower edges of the pale strips in Images 1 and 2 are at the same height as the pale rail tie centers in Images 5–7.\n\n"
    "Image 4 shows the sight posts and both faces of each thick baffle. Each post's top mark is directly above the center of its brass ring. Image 5 shows these same rings square-on. "
    "Images 6 and 7 face the first and second baffles from the sight-post side. In each baffle, the sloped timber trim runs straight between the two visible outlines of its opening. "
    "The curtains used as photo backdrops are rolled up for the sight test.\n\n"
    "From which named posts does a straight line from the center of the brass ring reach the center of the orange bead without touching either baffle? Select all that apply."
)


def capture_state(variant: str, view: int) -> tuple[int, World]:
    if view <= 7:
        return view, STATES["base" if variant == "base" else "without-1"]
    if variant != "base":
        raise ValueError("The paired control has no nested variants.")
    state, role = divmod(view - 8, 7)
    return role + 1, STATES[f"without-{state + 2}"]


def scene_layout() -> Record:
    """The same geometry determines physical assembly and exact choice verdicts."""
    return {
        "kind": "wildlife_hide",
        "units": "meters",
        "frame_axes": {str(k): list(v) for k, v in AXES.items()},
        "frame_center": {str(k): list(v) for k, v in FRAME_CENTERS.items()},
        "frame_half_width": FRAME_HALF_WIDTH,
        "frame_outer": FRAME_OUTER,
        "deck_span": DECK_SPAN,
        "join_y": JOIN_Y,
        "bead_radius": BEAD_RADIUS,
        "roof_x": list(ROOF_X),
        "roof_y": list(ROOF_Y),
        "worlds": {
            world.name: {
                "target": list(world.target),
                "chart_shift": world.chart_shift,
                "stations": [list(row) for row in world.stations],
                "front": [*world.front[:2], list(world.front[2]), list(world.front[3])],
                "rear": [*world.rear[:2], list(world.rear[2]), list(world.rear[3])],
            }
            for world in WORLDS
        },
    }

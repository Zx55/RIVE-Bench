"""Course-height model, physical circulation waypoints and capture roles."""

from dataclasses import asdict, dataclass, replace

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

QUERY = "terrace_canopy_vertical_band"
QUESTION = (
    "Start at the foot of the complete flight with twin turquoise tiles at its top. "
    "Follow matching wall-tile patterns along the level passages, ascending three "
    "complete flights before taking a level exit to a terrace. The exits look alike "
    "from inside. The starting floor is level with the top of the exterior red "
    "stone strip, and each full stair rise equals one exterior brick course. The "
    "exterior views are straight-on.\n\n"
    "On the terrace reached, which marked windows have a projecting sill whose top "
    "is strictly above the terrace floor and below the underside of its canopy? "
    "Compare across the wall. Select all that apply. One or more may be correct."
)
OPTIONS = {letter: f"Window {letter}" for letter in "ABCD"}
Point = tuple[float, float, float]
RISE_MM = 180
RISE = RISE_MM / 1000
TREAD = 0.29
FACADE_Y = 27.4
TER_X = (4.2, -4.2)
START_X = -1.75
APPROACH_ORIGIN = (-16.0, -8.0, 0.0)
SOURCE = tuple(range(1, 7))
PRIVATE = tuple(range(7, 43))
MARKS = {
    "nose": (233, 157, 83),
    "teal": (35, 131, 147),
    "circle": (232, 177, 50),
    "edge": (171, 95, 132),
    "datum": (161, 53, 56),
    "mortar": (190, 184, 164),
    "deck": (50, 89, 136),
    "canopy": (60, 115, 92),
    "sill": (185, 111, 57),
}
ROLES = (
    "Approach flight",
    "Split gallery",
    "Selected return flight",
    "Terrace elevation",
    "A and C window elevation",
    "B and D window elevation",
)


@dataclass(frozen=True)
class World:
    approach: int = 10
    split: tuple[int, int] = (8, 14)
    branch: int = 1
    return_rises: int = 10
    terrace_bounds: tuple[tuple[int, int], tuple[int, int]] = ((28, 37), (34, 49))
    sills: tuple[int, int, int, int] = (24, 39, 45, 31)

    def path(self) -> tuple[int, int, int, int]:
        landing = self.approach + self.split[self.branch]
        return 0, self.approach, landing, landing + self.return_rises

    def exit_index(self) -> int:
        heights = [row[0] for row in self.terrace_bounds]
        if heights.count(self.path()[-1]) != 1:
            raise ValueError("The route must match a unique exterior threshold.")
        return heights.index(self.path()[-1])

    def answer(self) -> str:
        floor, canopy = self.terrace_bounds[self.exit_index()]
        return "".join(
            letter
            for letter, sill in zip(OPTIONS, self.sills, strict=True)
            if floor < sill < canopy
        )

    def render_origins(self) -> tuple[Point, Point, Point]:
        split_z = self.path()[1] * RISE
        return_z = self.path()[2] * RISE
        return (
            APPROACH_ORIGIN,
            (0.0, 0.0, split_z),
            ((-7.5, 7.5)[self.branch], 15.2, return_z),
        )

    def record(self) -> Record:
        return asdict(self) | {
            "split": list(self.split),
            "sills": list(self.sills),
            "terrace_bounds": [list(v) for v in self.terrace_bounds],
            "path_courses": list(self.path()),
            "exit_index": self.exit_index(),
            "answer": self.answer(),
            "room_origins": [list(v) for v in self.render_origins()],
            "level_passages": [[list(p) for p in run] for run in passages(self)],
        }


BASE = World()
WORLDS = {
    "base": BASE,
    "omit_1": replace(BASE, approach=4),
    "omit_2": replace(BASE, split=(14, 8)),
    "omit_3": replace(BASE, branch=0),
    "omit_4": replace(BASE, terrace_bounds=((28, 37), (34, 43))),
    "omit_5": replace(BASE, sills=(24, 39, 52, 31)),
    "omit_6": replace(BASE, sills=(24, 30, 45, 31)),
}


def shift(origin: Point, point: Point) -> Point:
    return (origin[0] + point[0], origin[1] + point[1], origin[2] + point[2])


def passages(world: World) -> tuple[tuple[Point, ...], ...]:
    approach, split, ret = world.render_origins()
    step_1_end = START_X + world.approach * TREAD
    step_3_end = START_X + world.return_rises * TREAD
    z1, z2, z3 = (height * RISE for height in world.path()[1:])
    ax, ay, _ = shift(approach, (step_1_end + 1.45, 0.8, 0.0))
    sign = (-1, 1)[world.branch]
    bx, by, _ = shift(
        split, (sign * (1.4 + world.split[world.branch] * TREAD + 1.45), 0.8, 0.0)
    )
    cx, cy, _ = shift(ret, (step_3_end + 1.45, 0.8, 0.0))
    rx, ry, _ = shift(ret, (START_X - 2.0, 0.8, 0.0))
    return (
        (
            (ax, ay, z1),
            (-9.6, ay, z1),
            (-9.6, -17.0, z1),
            (0.0, -17.0, z1),
            (0.0, 0.74, z1),
        ),
        (
            (bx, by, z2),
            (sign * 8.1, by, z2),
            (sign * 8.1, 4.3, z2),
            (ret[0] - 6.35, 4.3, z2),
            (ret[0] - 6.35, ry, z2),
            (rx, ry, z2),
        ),
        (
            (cx, cy, z3),
            (ret[0] + 6.7, cy, z3),
            (ret[0] + 6.7, FACADE_Y - 0.82, z3),
            (TER_X[world.exit_index()], FACADE_Y - 0.82, z3),
            (TER_X[world.exit_index()], FACADE_Y + 0.20, z3),
        ),
    )


def role_and_world(variant: str, identifier: int) -> tuple[int, str]:
    if identifier in SOURCE:
        return identifier, "base" if variant == "base" else "omit_3"
    omitted, index = divmod(identifier - 7, len(SOURCE))
    return index + 1, f"omit_{omitted + 1}"


def camera_pose(role: int, world: World) -> tuple[Point, Point, float, bool]:
    origin = world.render_origins()
    if role == 2:
        return (
            shift(origin[1], (0.0, -14.9, 5.34)),
            shift(origin[1], (0.0, 0.35, 2.29)),
            39.3,
            False,
        )
    if role in (1, 3):
        anchor = origin[0 if role == 1 else 2]
        return (
            shift(anchor, (0.02, -8.7, 3.70)),
            shift(anchor, (0.02, 0.55, 1.74)),
            36.0,
            False,
        )

    center = {4: 0.0, 5: 17.5, 6: -17.5}[role]
    return (center, FACADE_Y + 18, 4.50), (center, FACADE_Y, 4.50), 14.6, True


def window_x(index: int) -> float:
    return (20.6, -14.4, 14.4, -20.6)[index]


def view(identifier: int) -> View:
    role, name = role_and_world("base", identifier)
    eye, target, lens, ortho = camera_pose(role, WORLDS[name])
    title = ROLES[role - 1]
    if identifier in PRIVATE:
        title = f"{name} {title}"
    return View(identifier, title, eye, target, 50.0 if ortho else lens)


def geometry() -> Record:
    return {
        "rise_mm": RISE_MM,
        "masonry_course_mm": RISE_MM,
        "plinth_top_mm": 0,
        "worlds": {name: w.record() for name, w in WORLDS.items()},
    }

"""Private proposed geometry for the watering-wand inspection."""

from dataclasses import dataclass, replace
from math import hypot, sqrt

V2 = tuple[float, float]
V3 = tuple[float, float, float]

HEIGHT = 1.5
FOCAL = (8400, 3300)
OPT_SIZE = (1280, 1000)
TAG_RADIUS = 0.042
TETHER = 1.65
SOCKET_ROWS = (6.0, 6.0, 6.0, 3.0)
GRID_TICKS: tuple[tuple[V2, V2], ...] = (
    ((-2, -1), (-2, 8)),
    ((6.0, 0), (6.0, 4)),
    ((2, 4.0), (6, 4.0)),
)
CHART_RANGES = ((-2.30, -2.1, 6.65, 9.0), (5.9, -1.0, 9.75, 4.5), (1.7, 0.2, 6.35, 4.4))
RING_IDS = "ABCD"
EYE_EXTENTS = (0.55, 2.65)


@dataclass(frozen=True)
class Hood:
    center: V2
    witness: V2
    plane: float
    axis: int
    span: V2

    def forward(self) -> V2:
        dx, dy = self.witness[0] - self.center[0], self.witness[1] - self.center[1]
        length = hypot(dx, dy)
        return dx / length, dy / length

    def camera(self) -> V3:
        return (*self.center, HEIGHT)

    def moved(self, center: V2, plane: float | None = None) -> "Hood":
        offset = tuple(b - a for a, b in zip(self.center, center, strict=True))
        witness = tuple(a + b for a, b in zip(self.witness, offset, strict=True))
        return replace(
            self,
            center=center,
            witness=witness,
            plane=self.plane if plane is None else plane,
        )


@dataclass(frozen=True)
class World:
    tag: V3
    radius: float
    hoods: tuple[Hood, Hood]
    sockets: tuple[V3, V3, V3, V3]
    tether: float = TETHER


def dist(a: V3, b: V3) -> float:
    return sqrt(sum((x - y) ** 2 for x, y in zip(a, b, strict=True)))


def reflect(point: V3, hood: Hood) -> V3:
    return tuple(
        2 * hood.plane - x if i == hood.axis else x for i, x in enumerate(point)
    )


def difference(a: V3, b: V3) -> V3:
    return tuple(x - y for x, y in zip(a, b, strict=True))


def signed_camera(point: V3, hood: Hood) -> tuple[float, float, float]:
    x, y, z = difference(point, hood.camera())
    fx, fy = hood.forward()
    forward = x * fx + y * fy
    right = x * fy - y * fx
    return forward, right, z


def point_on_return(world: World, role: int, factor: float) -> V3:
    hood = world.hoods[role]
    eye = reflect(hood.camera(), hood)
    return tuple(c + (p - c) * factor for c, p in zip(eye, world.tag, strict=True))


def mirror_hit(target: V3, hood: Hood) -> V3:
    virtual = reflect(target, hood)
    origin = hood.camera()
    t = (hood.plane - origin[hood.axis]) / (virtual[hood.axis] - origin[hood.axis])
    assert 0 < t < 1
    return tuple(c + (b - c) * t for c, b in zip(origin, virtual, strict=True))


def matched_hood(world: World, role: int, tag: V3, ratio: float, plane: float) -> Hood:
    hood = world.hoods[role]
    original_vector = difference(reflect(world.tag, hood), hood.camera())
    shifted_virtual = tuple(
        2 * plane - x if i == hood.axis else x for i, x in enumerate(tag)
    )
    center = tuple(
        p - ratio * v
        for p, v in zip(shifted_virtual[:2], original_vector[:2], strict=True)
    )
    return hood.moved(center, plane)


def option_answers(world: World) -> str:
    return "".join(
        name
        for name, eye in zip(RING_IDS, world.sockets, strict=True)
        if dist(eye, world.tag) <= world.tether
    )


def build_worlds() -> dict[str, World]:
    hoods = (
        Hood((1.0, 1.0), (2.6, 7.4), 8.0, 1, (-0.35, 6.15)),
        Hood((7.0, 1.0), (9.45, 2.225), 9.0, 0, (-0.4, 4.1)),
    )
    sockets = (
        (2.04, SOCKET_ROWS[0], 2.42),
        (3.40, SOCKET_ROWS[1], 3.70),
        (4.12, SOCKET_ROWS[2], 2.12),
        (5.05, SOCKET_ROWS[3], 2.30),
    )
    base = World((4.0, 5.0, 1.9), TAG_RADIUS, hoods, sockets)

    west_scale = 1 + 1.3 / 7
    south_scale = 1.13
    west = point_on_return(base, 1, west_scale)
    south = point_on_return(base, 0, south_scale)
    alternate_sockets = (
        sockets[0],
        (3.76, SOCKET_ROWS[1], 2.13),
        (4.12, SOCKET_ROWS[2], 3.72),
        sockets[3],
    )

    return {
        "base": base,
        "omit1": replace(base, tag=west, radius=west_scale * TAG_RADIUS),
        "omit2": replace(base, tag=south, radius=south_scale * TAG_RADIUS),
        "omit3": replace(
            base,
            tag=west,
            radius=west_scale * TAG_RADIUS,
            hoods=(matched_hood(base, 0, west, west_scale, 8.0), hoods[1]),
        ),
        "omit4": replace(
            base,
            tag=south,
            radius=south_scale * TAG_RADIUS,
            hoods=(hoods[0], matched_hood(base, 1, south, south_scale, 9.45)),
        ),
        "omit5": replace(base, sockets=alternate_sockets),
    }


WORLDS = build_worlds()


SOURCE = (1, 2, 3, 4, 5)
PRIVATE = tuple(range(6, 33))
OPTICS_COVERS = {31: 1, 32: 2}
ROLES = (
    "Ivy mirror return",
    "Fern mirror return",
    "Ivy floor survey",
    "Fern floor survey",
    "Tether eye elevation",
)
QUERY = "independent_reflected_bearings_and_tether_reach"
OPTIONS = {label: f"Eye {label}" for label in RING_IDS}
QUESTION = (
    "Both hood views show the same violet bead. Only the selected hood's flat "
    "vertical mirror was uncovered for each shot. The level lens is 1.50 m directly "
    "above the amber foot mark and faces in the direction from the foot mark to the "
    "blue stud. The center cross is straight ahead. Each pale tick represents 5 cm "
    "of transverse or vertical offset per metre forward. The teal stripe is "
    "directly below the reflecting face.\n\n"
    "The grid squares are 1 m. In the straight-on eye-rack survey along Y, height "
    "zero is the survey floor and each eye's Y plaque gives its row on that same "
    "grid. The space to the bead is clear. Which eyes can reach its center with a "
    "tether as long as the distance between the turquoise stops? Select all that "
    "apply. One or more may be correct."
)
CHART_SIZE = (1300, 970)


def decode(variant: str, view_id: int) -> tuple[int, str, bool]:
    if view_id in SOURCE:
        return view_id, "omit5" if variant == "twin" else "base", False

    if view_id in OPTICS_COVERS:
        return OPTICS_COVERS[view_id], "base", True

    state, slot = divmod(view_id - 6, 5)
    return slot + 1, f"omit{state + 1}", False


def chart_frame(role: int) -> tuple[float, float, float]:
    min_x, min_y, max_x, max_y = CHART_RANGES[role - 3]
    width, height = CHART_SIZE
    pixel_scale = min((width - 44) / (max_x - min_x), (height - 44) / (max_y - min_y))
    return (min_x + max_x) / 2, (min_y + max_y) / 2, width / pixel_scale


def geometry() -> dict[str, object]:
    from dataclasses import asdict
    from json import dumps, loads

    return loads(
        dumps(
            {
                "worlds": {
                    key: asdict(world) | {"answer": option_answers(world)}
                    for key, world in WORLDS.items()
                },
                "tile_m": 1,
                "lens_height_m": HEIGHT,
                "reticle_offset_slope": 0.05,
                "evidence_roles": ROLES,
                "eye_y_m": SOCKET_ROWS,
                "optical_size": OPT_SIZE,
                "chart_size": CHART_SIZE,
                "floor_studs_m": GRID_TICKS,
            }
        )
    )

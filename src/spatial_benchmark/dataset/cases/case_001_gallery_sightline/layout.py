"""Gallery plan and finite answer-changing arrangements in half-metre tile coordinates."""

from dataclasses import asdict, dataclass, replace
from fractions import Fraction
from math import ceil

from spatial_benchmark.dataset.authoring.spec import Record

Point = tuple[float, float]
Point3 = tuple[float, float, float]
Color = tuple[int, int, int]
Interval = tuple[float, float]
NEAR_BANK = ((1.2, 3.5), (7.1, 10), (11, 16))
FAR_BANK = ((2.6, 7.8), (9.8, 11.5), (13.2, 14.8))
PADS = (1, 6, 11, 16)
PAD_COLORS = ((249, 144, 55), (58, 110, 196), (90, 161, 96), (155, 88, 169))
MOUNT_ROWS = (5, 13)
WALL_HEIGHT = 6.3
SIGHT_HEIGHT = 2.8
GALLERY = (-4, 0, 18, 18)
WALL = (174, 163, 144)
BLUE = (119, 141, 154)
PALE = (205, 188, 160)
GRATE = (83, 88, 82)
TRIM = (114, 111, 98)
P0 = (-4, 4)
P1_X = -6.75
P2_X = 24
P3_X = 22


@dataclass(frozen=True)
class Box:
    lo: Point3
    hi: Point3
    color: Color
    feature: str = ""


@dataclass(frozen=True)
class Camera:
    eye: Point3
    aim: Point3
    fov: float


@dataclass(frozen=True)
class World:
    west_end: int = -14
    east_start: int = -14
    east_end: int = 4
    clip_y: int = 5
    blue_pad: float = 6
    near_bank: tuple[Interval, ...] = NEAR_BANK
    far_bank: tuple[Interval, ...] = FAR_BANK
    shutter: bool = False


def gallery_wall(
    boxes: list[Box], x: float, openings: tuple[Interval, ...], color: Color
) -> None:
    y = 0.0
    for low, high in openings:
        boxes.append(Box((x - 0.15, y, 0), (x + 0.15, low, WALL_HEIGHT), color))
        boxes.append(Box((x - 0.15, low, 5.0), (x + 0.15, high, WALL_HEIGHT), color))
        for edge, direction in ((low, -1), (high, 1)):
            outside = edge + direction * 0.12
            lo, hi = sorted((edge, outside))
            boxes.append(Box((x - 0.16, lo, 0), (x + 0.16, hi, 5.02), TRIM))
        y = high
    boxes.append(Box((x - 0.15, y, 0), (x + 0.15, 18, WALL_HEIGHT), color))


def structural_grates(world: World) -> list[Box]:
    centers = {
        "p0": P0,
        "p1": (P1_X, world.west_end),
        "p2": (P2_X, world.east_start),
        "p3": (P3_X, world.east_end),
    }
    shapes = {
        "p0": ((-0.8, -0.56, 0.8, -0.2), (-0.3, -0.2, 0.04, 0.74)),
        "p1": ((-0.73, -0.64, 0.55, 0.59), (0.55, -0.64, 0.88, -0.12)),
        "p2": (
            (-0.85, -0.57, 0.83, -0.26),
            (-0.84, -0.08, 0.5, 0.22),
            (0.12, 0.22, 0.5, 0.55),
        ),
        "p3": ((-0.72, -0.67, 0.68, 0.49), (-0.72, 0.49, -0.34, 0.83)),
    }
    boxes: list[Box] = []
    for name, (x, y) in centers.items():
        for xmin, ymin, xmax, ymax in shapes[name]:
            boxes.append(
                Box(
                    (x + xmin, y + ymin, 0.02), (x + xmax, y + ymax, 0.035), GRATE, name
                )
            )
        xmin, ymin, xmax, ymax = shapes[name][0]
        for offset in (
            xmin + 0.08 + step * 0.13
            for step in range(ceil((xmax - xmin - 0.13) / 0.13))
        ):
            boxes.append(
                Box(
                    (x + offset, y + ymin + 0.05, 0.04),
                    (x + offset + 0.026, y + ymax - 0.05, 0.055),
                    (135, 134, 113),
                    name,
                )
            )
    return boxes


def corridor_boxes(world: World) -> list[Box]:
    west, east = world.west_end, world.east_start
    wing_top = world.east_end + 3.6
    wing_bottom = world.east_end - 2.5
    boxes = [
        Box((-14.65, west - 2.6, 0), (-14.43, 7.3, WALL_HEIGHT), WALL),
        Box((-14.65, 7.3, 0), (-4.10, 7.52, WALL_HEIGHT), WALL),
        Box((-4.27, west + 2.55, 0), (-4.05, 3.63, WALL_HEIGHT), WALL),
        Box((-4.27, 5.5, 0), (-4.05, 7.3, WALL_HEIGHT), WALL),
        Box((32.5, east - 2.6, 0), (32.72, wing_top, WALL_HEIGHT), WALL),
        Box((18.30, wing_top, 0), (32.72, wing_top + 0.22, WALL_HEIGHT), WALL),
        Box((18.30, wing_bottom - 0.22, 0), (21.5, wing_bottom, WALL_HEIGHT), WALL),
        Box((21.28, east + 2.53, 0), (21.5, wing_bottom, WALL_HEIGHT), WALL),
        Box((20.98, wing_bottom, 0), (21.18, world.east_end + 1.52, WALL_HEIGHT), WALL),
        Box((-4.27, west - 0.60, 0), (-4.05, west + 2.56, WALL_HEIGHT), WALL),
        Box((-4.27, west - 2.61, 0), (-4.05, west - 2.24, WALL_HEIGHT), WALL),
        Box((21.28, east - 0.60, 0), (21.5, east + 2.56, WALL_HEIGHT), WALL),
        Box((21.28, east - 2.61, 0), (21.5, east - 2.24, WALL_HEIGHT), WALL),
    ]
    if west == east:
        boxes += [
            Box((-14.6, west - 2.6, 0), (-3.98, west - 2.38, WALL_HEIGHT), WALL),
            Box((21.4, east - 2.6, 0), (32.6, east - 2.38, WALL_HEIGHT), WALL),
            Box((-4.2, west - 10.1, 0), (21.64, west - 9.88, WALL_HEIGHT), WALL),
            Box((-4.21, west - 9.89, 0), (-3.99, west - 2.55, WALL_HEIGHT), WALL),
            Box((21.42, east - 9.89, 0), (21.64, east - 2.55, WALL_HEIGHT), WALL),
            Box((-4.27, west + 2.5, 0), (21.5, west + 2.72, WALL_HEIGHT), WALL),
        ]
    else:
        boxes += [
            Box((-14.6, west - 2.6, 0), (-3.98, west - 2.38, WALL_HEIGHT), WALL),
            Box((-4.2, west - 10.1, 0), (10.4, west - 9.88, WALL_HEIGHT), WALL),
            Box((-4.21, west - 9.89, 0), (-3.99, west - 2.55, WALL_HEIGHT), WALL),
            Box((21.42, east - 9.89, 0), (21.64, east - 2.55, WALL_HEIGHT), WALL),
            Box((10.2, east - 10.1, 0), (21.64, east - 9.88, WALL_HEIGHT), WALL),
            Box((10.2, west - 10.0, 0), (10.42, east - 9.9, WALL_HEIGHT), WALL),
            Box((21.4, east - 2.6, 0), (32.6, east - 2.38, WALL_HEIGHT), WALL),
            Box((-4.27, west + 2.5, 0), (5.3, west + 2.72, WALL_HEIGHT), WALL),
            Box((5.08, west + 2.5, 0), (5.3, east + 2.72, WALL_HEIGHT), WALL),
            Box((5.08, east + 2.5, 0), (21.5, east + 2.72, WALL_HEIGHT), WALL),
        ]
    return boxes


def scene(world: World) -> list[Box]:
    boxes = [
        Box((-4.1, -0.24, 0), (18.30, 0, WALL_HEIGHT), WALL),
        Box((-4.1, 18, 0), (18.30, 18.24, WALL_HEIGHT), WALL),
        Box((-4.1, 0, 0), (-3.9, 3.63, WALL_HEIGHT), WALL),
        Box((-4.1, 5.5, 0), (-3.9, 18, WALL_HEIGHT), WALL),
        Box((-4.1, 3.63, 5), (-3.9, 5.5, WALL_HEIGHT), WALL),
        Box((18.12, 0, 0), (18.30, 18, WALL_HEIGHT), WALL),
    ]
    gallery_wall(boxes, 6, world.near_bank, BLUE)
    gallery_wall(boxes, 12, world.far_bank, PALE)
    boxes.extend(corridor_boxes(world))
    boxes.extend(structural_grates(world))
    for y, color, label in zip(
        (1, world.blue_pad, 11, 16), PAD_COLORS, "ABCD", strict=True
    ):
        boxes.append(
            Box((-0.19, y - 0.31, 0.02), (0.19, y + 0.31, 0.055), color, label)
        )
    for x, color in ((2, (138, 99, 76)), (9, (117, 124, 116)), (15, (90, 88, 85))):
        boxes.append(
            Box((x - 0.088, 0, 0.004), (x + 0.088, 18, 0.012), color, f"seam{x}")
        )
    boxes.append(
        Box((-3.9, 9.93, 0.001), (17.95, 10.07, 0.002), (134, 126, 95), "spine")
    )

    for y in MOUNT_ROWS:
        for side, x_lo, x_hi in (("front", 18.025, 18.12), ("back", 18.30, 18.40)):
            boxes.append(Box((x_lo, y - 0.9, 0), (x_hi, y + 0.9, 5.6), (130, 139, 133)))
            lo, hi = (x_lo - 0.025, x_lo) if side == "front" else (x_hi, x_hi + 0.025)
            boxes.append(
                Box((lo, y - 0.76, 3.8), (hi, y + 0.76, 5.38), (163, 191, 180))
            )
            # The thin disc is painted analytically on this square plane.
            boxes.append(
                Box(
                    (lo, y - 0.52, 2.28),
                    (hi, y + 0.52, 3.32),
                    (130, 139, 133),
                    f"{side}{y}",
                )
            )
    if world.shutter:
        boxes.append(
            Box((15.22, 3.81, 2.28), (15.28, 4.96, 4.35), (43, 53, 69), "shutter")
        )
    return boxes


def cameras(world: World) -> list[Camera]:
    return [
        Camera((5.56, 5.35, 4.9), (-1, 5.35, 0.62), 127),
        Camera((0.30, 7.15, 4.25), (7, 7.90, 1.50), 112),
        Camera((17.65, 10.65, 4.3), (11.95, 9.66, 1.45), 102),
        Camera((12.42, 6.0, 4.4), (18, 6.45, 1.47), 123),
        Camera((-13.2, -4.25, 4.9), (-6.0, -5.27, 1.00), 112),
        Camera(
            (8.625, world.west_end - 9.45, 5.25), (8.625, world.west_end, 1.62), 123
        ),
        Camera(
            (31.35, world.east_end - 9.0, 4.8), (23.0, world.east_end - 9.63, 1.12), 108
        ),
        Camera(
            (26.0, world.east_end + 3.23, 3.45),
            (18.23, world.east_end + 0.82, 1.15),
            95,
        ),
    ]


def crossing(x: Fraction, pad: float, target_y: int) -> Fraction:
    pad_y = Fraction(str(pad))
    return pad_y + x / 18 * (target_y - pad_y)


def bank_clear(
    center_x: int, pad_y: float, target_y: int, openings: tuple[Interval, ...]
) -> bool:
    landings = [
        crossing(Fraction(center_x) + face, pad_y, target_y)
        for face in (Fraction(-3, 20), Fraction(3, 20))
    ]
    low, high = sorted(landings)
    return any(
        Fraction(str(start)) < low <= high < Fraction(str(end))
        for start, end in openings
    )


def checked_set(world: World) -> str:
    return "".join(
        label
        for label, pad_y in zip("ABCD", (1, world.blue_pad, 11, 16), strict=True)
        if bank_clear(6, pad_y, world.clip_y, world.near_bank)
        and bank_clear(12, pad_y, world.clip_y, world.far_bank)
        and not (
            world.shutter
            and Fraction("3.81")
            < crossing(Fraction("15.25"), pad_y, world.clip_y)
            < Fraction("4.96")
        )
    )


BASE = World()
TWIN = World(east_end=12, clip_y=13)
VARIANT_WORLDS = {"base": BASE, "twin": TWIN}
TILE = 0.50


def as_metres(point: Point3) -> Point3:
    x, y, z = point
    return x * TILE, y * TILE, z * TILE


def variant_cameras(world: World) -> list[Camera]:
    views = cameras(world)
    if world == TWIN:
        views[6] = replace(
            views[6],
            eye=(31.35, -1.15, 5.15),
            aim=(23.0, -0.85, 1.12),
            fov=122,
        )
    return views


def geometry() -> Record:
    return {
        "tile_spacing": TILE,
        "sight_height_tiles": SIGHT_HEIGHT,
        "floor_extent_tiles": [[-14.7, -24.2], [32.8, 18.4]],
        "regions": [
            {"id": "viewing", "corners": [[-2, 0], [3, 9]]},
            {"id": "middle-gallery", "corners": [[3, 0], [6, 9]]},
            {"id": "display-gallery", "corners": [[6, 0], [9.15, 9]]},
            {"id": "west-return", "corners": [[-7.33, -8.3], [-2, 3.75]]},
            {"id": "north-return", "corners": [[-2, -12.05], [10.75, -5.75]]},
            {"id": "east-return", "corners": [[10.65, -8.3], [16.34, 7.8]]},
        ],
        "variants": {
            name: {
                "state": asdict(world),
                "boxes": [asdict(box) for box in scene(world)],
                "cameras": [asdict(camera) for camera in variant_cameras(world)],
                "answer": checked_set(world),
            }
            for name, world in VARIANT_WORLDS.items()
        },
        "background_exhibit_props": [
            {
                "name": "rolled panel case",
                "center": [1.4, 0.26, 0.26],
                "size": [0.46, 0.33, 0.52],
            },
            {
                "name": "gallery brochure ledge",
                "center": [3.96, 8.82, 0.34],
                "size": [0.65, 0.25, 0.68],
            },
            {
                "name": "crate stack",
                "center": [-6.63, -2.1, 0.33],
                "size": [0.62, 0.48, 0.66],
            },
            {
                "name": "wall-mounted tool cupboard",
                "center": [15.84, -2.4, 0.96],
                "size": [0.35, 0.75, 0.65],
            },
        ],
    }

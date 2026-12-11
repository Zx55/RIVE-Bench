"""Calibrated enclosure, stop positions, and source camera roles."""

from dataclasses import asdict, dataclass
from hashlib import sha256
from json import dumps, loads

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View


SIZE = (1120, 700)
Vec3 = tuple[float, float, float]
RGB = tuple[int, int, int]
CASES = (-1900, -540, 1900)
OFFSET = 540
PALETTE = {
    "A": (172, 66, 83),
    "B": (45, 117, 68),
    "C": (203, 115, 39),
    "D": (125, 81, 172),
}
MOUTHS = ((-2310, -1490), (-930, -150), (150, 930), (1490, 2310))
MOUTH_Y = (1110, 1790)
APERTURE_X = (-410, 410)
APERTURE_Z = (1270, 1855)
TAB_Y = (1410, 1480)
TAB_Z = (1450, 1630)
TAB_HALF = 90
TOKEN_RADIUS = 18
TAG = "turquoise tab"


@dataclass(frozen=True)
class Camera:
    eye: Vec3
    look: Vec3
    up: Vec3
    focal: float


@dataclass(frozen=True)
class Item:
    name: str
    lo: Vec3
    hi: Vec3
    color: RGB


@dataclass(frozen=True)
class World:
    stops: tuple[int, int, int]
    tab: int
    trays: tuple[str, str, str, str] = ("A", "D", "B", "C")


CAMERAS = (
    Camera((0, 900, 4300), (0, 900, 1950), (0, 1, 0), 484),
    Camera((2660, -2100, 1540), (0, 0, 1540), (0, 0, 1), 1980),
    Camera((-2660, -2100, 1540), (0, 0, 1540), (0, 0, 1), 1980),
    Camera((0, 5100, 1720), (0, 1380, 575), (0, 0, 1), 594),
)
BASE = World(CASES, CASES[1])
ALTERNATIVES = (
    World((-1900, OFFSET, 1900), OFFSET),
    World(CASES, -1900),
    World(CASES, 1900),
    World(CASES, CASES[1], ("A", "C", "B", "D")),
)


def box(name: str, bounds: tuple[Vec3, Vec3], color: RGB) -> Item:
    return Item(name, *bounds, color)


def metal_details(x: float, count: int, z: float) -> list[Item]:
    body = (190, 166, 111)
    dark = (75, 65, 53)
    details = [box("detent cap", ((x - 125, 900, z), (x + 125, 1170, z + 25)), body)]
    for index in range(count):
        dx = (index - (count - 1) / 2) * 65
        details.append(
            box(
                "cap notch",
                ((x + dx - 18, 943, z + 25), (x + dx + 18, 1125, z + 32)),
                dark,
            )
        )
    return details


def parts(world: World) -> list[Item]:
    baseboard = (103, 89, 71)
    frame = (106, 126, 127)
    steel = (123, 132, 129)
    panel = (130, 115, 93)
    seam = (63, 70, 68)
    items = [
        box("floor", ((-8900, -7400, -100), (8900, 8000, 0)), (123, 123, 113)),
        box("front wall", ((-6800, -161, 980), (-2570, -83, 2480)), panel),
        box("front wall", ((2570, -161, 980), (6800, -83, 2480)), panel),
        box(
            "back witness wall",
            ((-2650, 1590, 1100), (2650, 1610, 1890)),
            (126, 123, 109),
        ),
        box("back baffle", ((-2560, 1895, 815), (2560, 1930, 1960)), panel),
        box("lid", ((-2590, -110, 1960), (2590, 1950, 2010)), (104, 122, 122)),
        box("lid bead", ((-2540, 1250, 2010), (2540, 1267, 2024)), (164, 177, 166)),
        box("lid bead", ((-2540, 811, 2010), (2540, 825, 2024)), (164, 177, 166)),
        box("rail bed", ((-2330, 875, 2011), (2330, 1200, 2019)), (63, 80, 82)),
        box("ceiling beam", ((-2560, -133, 2010), (2560, -85, 2160)), steel),
        box("slot header", ((-570, -140, 1855), (570, -88, 1923)), steel),
        box("slot sill", ((-570, -140, 1198), (570, -88, 1270)), steel),
        box("left slot jamb", ((-479, -140, 1270), (-410, -88, 1855)), steel),
        box("right slot jamb", ((410, -140, 1270), (479, -88, 1855)), steel),
        box("left fascia", ((-2580, -87, 1000), (-410, 0, 1980)), panel),
        box("right fascia", ((410, -87, 1000), (2580, 0, 1980)), panel),
        box("slot lower panel", ((-410, -87, 999), (410, 0, 1270)), panel),
        box("slot upper panel", ((-410, -87, 1855), (410, 0, 1980)), panel),
        box("public lower front", ((-2560, -97, 30), (2560, 0, 1002)), baseboard),
        box("receiver shelf", ((-2550, 955, 291), (2550, 1900, 322)), steel),
        box("lower frame crossrail", ((-2550, 1860, 295), (2550, 1934, 358)), frame),
        box("floor baseboard", ((-2510, 1965, 1), (2510, 2000, 205)), baseboard),
        box("inner rail", ((-2450, 1510, 1690), (2450, 1565, 1810)), seam),
        box(
            "carriage",
            ((world.tab - 106, 1460, 1630), (world.tab + 106, 1550, 1745)),
            (76, 81, 74),
        ),
        box(
            TAG,
            (
                (world.tab - TAB_HALF, TAB_Y[0], TAB_Z[0]),
                (world.tab + TAB_HALF, TAB_Y[1], TAB_Z[1]),
            ),
            (21, 191, 180),
        ),
        box(
            "brass drop pin",
            ((world.tab - 23, 1430, 1407), (world.tab + 23, 1477, 1450)),
            (201, 169, 90),
        ),
    ]
    for x, count in zip(world.stops, (1, 2, 3), strict=True):
        items.extend(metal_details(x, count, 2020))
        items.append(
            box(
                "witness plate",
                ((x - 175, 1567, 1374), (x + 175, 1592, 1666)),
                (203, 192, 164),
            )
        )
        items.append(
            box(
                "witness groove",
                ((x - 115, 1562, 1460), (x + 115, 1568, 1644)),
                (105, 112, 104),
            )
        )
        for index in range(count):
            dx = (index - (count - 1) / 2) * 66
            items.append(
                box(
                    "witness notch",
                    ((x + dx - 19, 1555, 1387), (x + dx + 19, 1566, 1457)),
                    (60, 63, 52),
                )
            )
    for x, count in ((-2465, 1), (2465, 2)):
        items.append(
            box("standard", ((x - 43, 1875, 313), (x + 43, 1950, 2014)), frame)
        )
        for index in range(count):
            top = 2011 + index * 35
            lower = 692 - index * 58
            bright = (198, 153, 94) if count == 1 else (206, 215, 209)
            items.extend(
                (
                    box(
                        "top endpost keyed band",
                        (
                            (x - 58, 1411 + index * 180, top),
                            (x + 58, 1590 + index * 180, top + 18),
                        ),
                        bright,
                    ),
                    box(
                        "rear endpost keyed band",
                        ((x - 51, 1871, lower), (x + 51, 1955, lower + 26)),
                        bright,
                    ),
                )
            )
    for (lo, hi), color in zip(MOUTHS, world.trays, strict=True):
        ylo, yhi = MOUTH_Y
        tint = (63, 69, 66)
        items.extend(
            (
                box(
                    "tray floor",
                    ((lo - 34, ylo - 34, 327), (hi + 34, yhi + 34, 366)),
                    tint,
                ),
                box(
                    "tray left wall",
                    ((lo - 34, ylo - 34, 366), (lo, yhi + 34, 482)),
                    tint,
                ),
                box(
                    "tray right wall",
                    ((hi, ylo - 34, 366), (hi + 34, yhi + 34, 482)),
                    tint,
                ),
                box("tray far wall", ((lo, ylo - 34, 366), (hi, ylo, 482)), tint),
                box("tray near wall", ((lo, yhi, 366), (hi, yhi + 34, 482)), tint),
            )
        )
        items.append(
            box(
                "color-coded exterior face",
                ((lo, yhi + 33, 370), (hi, yhi + 37, 480)),
                PALETTE[color],
            )
        )
    items.extend(
        (
            box(
                "Front opaque drop-channel sleeve",
                ((-2540, 1385, 645), (2540, 1403, 1120)),
                (42, 47, 44),
            ),
            box(
                "Rear opaque drop-channel sleeve",
                ((-2540, 1497, 645), (2540, 1515, 1120)),
                (42, 47, 44),
            ),
            box(
                "Front lower optical shield",
                ((-2540, 5, 1031), (2540, 1385, 1054)),
                (42, 47, 44),
            ),
            box(
                "Rear lower optical shield",
                ((-2540, 1515, 1031), (2540, 1891, 1054)),
                (42, 47, 44),
            ),
        )
    )
    for x in (-2465, 2465):
        for y in MOUTH_Y:
            items.append(
                box(
                    "shelf chart fastener",
                    ((x - 27, y - 27, 478), (x + 27, y + 27, 482)),
                    (219, 216, 177),
                )
            )
            items.append(
                box(
                    "shelf chart fastener mount",
                    ((x - 32, y - 32, 321), (x + 32, y + 32, 478)),
                    steel,
                )
            )
    for x in (-2465, 2465):
        for y in (875, 1200):
            items.append(
                box(
                    "lid chart fastener",
                    ((x - 24, y - 24, 2020), (x + 24, y + 24, 2027)),
                    (219, 216, 177),
                )
            )
    for x in range(-6500, 6501, 650):
        items.append(box("floor seam", ((x, -6900, 0), (x + 7, 7700, 1)), (94, 98, 91)))
    for y in range(-6800, 7601, 650):
        items.append(box("floor seam", ((-8000, y, 0), (8000, y + 7, 1)), (94, 98, 91)))
    return items


SOURCE = (1, 2, 3, 4)
CAPTURES = {view: ("base", view) for view in SOURCE} | {
    4 * omitted + view: (f"omit_{omitted}", view)
    for omitted in SOURCE
    for view in SOURCE
}
COLORS = {"A": "Red", "B": "Green", "C": "Orange", "D": "Violet"}
NAMES = {
    1: "Rails and end marks",
    2: "One-cut aperture",
    3: "Three-cut aperture",
    4: "Rear tray mouths",
}


def metres(point: Vec3) -> Vec3:
    return tuple(v / 1000 for v in point)


def camera(identifier: int) -> View:
    state, role = CAPTURES[identifier]
    frame = CAMERAS[role - 1]
    return View(
        identifier,
        f"{NAMES[role]} · {state}",
        metres(frame.eye),
        metres(frame.look),
        frame.focal * 36 / SIZE[0],
    )


def state(variant: str, key: str) -> World:
    if variant == "twin":
        return ALTERNATIVES[0]
    if key == "base":
        return BASE
    return ALTERNATIVES[int(key.removeprefix("omit_")) - 1]


def verdict(world: World) -> str:
    feasible = [
        label
        for (lo, hi), label in zip(MOUTHS, world.trays, strict=True)
        if lo < world.tab - TOKEN_RADIUS and world.tab + TOKEN_RADIUS < hi
    ]
    if len(feasible) != 1:
        raise ValueError("The release point has no unique catching mouth.")
    return feasible[0]


def drop_box(world: World, extra: float = 0) -> tuple[Vec3, Vec3]:
    radius = TOKEN_RADIUS + extra
    return (world.tab - radius, 1450 - radius, 366), (
        world.tab + radius,
        1450 + radius,
        1406,
    )


def intersects(first: tuple[Vec3, Vec3], second: tuple[Vec3, Vec3]) -> bool:
    return all(a < d and c < b for a, b, c, d in zip(*first, *second, strict=True))


def geometry() -> Record:
    data = {
        "size": SIZE,
        "camera_frames": [asdict(c) for c in CAMERAS],
        "aperture": {"x": APERTURE_X, "y": (-140, 0), "z": APERTURE_Z},
        "tab": {"half_width": TAB_HALF, "y": TAB_Y, "z": TAB_Z},
        "token_radius": TOKEN_RADIUS,
        "mouth_x": MOUTHS,
        "mouth_y": MOUTH_Y,
        "states": {
            "base": {
                key: asdict(state("base", key))
                for key in ("base", *(f"omit_{view}" for view in SOURCE))
            },
            "twin": {"base": asdict(state("twin", "base"))},
        },
    }
    data["solid_layout_sha256"] = {
        variant: {
            key: sha256(
                dumps(
                    [asdict(part) for part in parts(state(variant, key))],
                    sort_keys=True,
                ).encode()
            ).hexdigest()
            for key in keys
        }
        for variant, keys in data["states"].items()
    }
    return loads(dumps(data))

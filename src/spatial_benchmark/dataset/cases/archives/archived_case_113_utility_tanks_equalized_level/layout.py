"""Rectangular vented tanks and one installed hose connecting their bases."""

from spatial_benchmark.dataset.authoring.service_scene import (
    PALETTE,
    Space,
    make_layout,
)
from spatial_benchmark.dataset.authoring.spec import Record

CASE_ID = "utility_tanks_equalized_level"
QUERY = "volume_conserving_fitted_hose_level"
TITLE = "Basement utility-tank equalization"
QUESTION = (
    "The open tanks have flat bottoms at the same elevation. Open the fitted hose "
    "connection, with no spills or other flow. Ignore water in the hose itself. "
    "Which band will mark the final water level in the tank with the gauge? Choose one."
)
OPTIONS = {k: f"Band {k}" for k in "ABCD"}
SOURCE = (1, 2, 4)
RELEASE = (1, 2, 3, 4)
TANKS = {
    "gauge": (0.0, 2.0, 2.0, 1400),
    "slim": (3.05, 1.0, 2.0, 100),
    "wide": (6.15, 3.0, 4.0, 150),
}
BANDS = ((700, 770), (300, 660), (800, 1180), (1230, 1580))
FIELDS = ("level", "received") + tuple(
    f"{p}{k}" for k in OPTIONS for p in ("above", "below")
)
BOTTOM = 0.22
TOP = 1.83
TANK_RIM = (93, 127, 117)
WATER = (65, 141, 169)
FRAME = (71, 191, 208)
HOT = (247, 109, 76)
METRIC = (247, 198, 66)
FLOOR = (169, 160, 139)


def state(chosen: int) -> dict[str, int]:
    side = list(TANKS.values())[chosen]
    _, u, v, h = side
    area = u * v
    level = int((4 * 1400 + area * h) / (4 + area))
    clearances = tuple(gap for lo, hi in BANDS for gap in (level - lo, hi - level))
    return dict(zip(FIELDS, (level, chosen, *clearances), strict=True))


WORLDS = {"base": state(1), "twin": state(2)}


def verdict(w: dict[str, int]) -> str:
    return "".join(k for k in OPTIONS if w["above" + k] > 0 and w["below" + k] > 0)


def pipe(
    s: Space, a: tuple[float, float, float], b: tuple[float, float, float]
) -> None:
    s.beam(a, b, 0.10, (76, 95, 89), "Fitted rubber hose")


def vessel_room(w: dict[str, int]) -> Space:
    s = Space(lighting=(0.56, 405))
    s.floor((3.4, 0.6), (13.1, 9.0), color=FLOOR)
    for x in range(-3, 10):
        s.box(
            (float(x), 0.6, 0.003),
            (0.014, 8.8, 0.003),
            (146, 137, 121),
            "Basement grout",
        )
    for y in range(-3, 6):
        s.box(
            (3.4, float(y), 0.003),
            (12.8, 0.014, 0.003),
            (146, 137, 121),
            "Basement grout",
        )
    gates, faces = [], []
    trial_x = list(TANKS.values())[w["received"]][0]
    for index, (name, (x, wide, deep, h)) in enumerate(TANKS.items()):
        lo, hi = x - wide / 2, x + wide / 2
        down, up = -deep / 2, deep / 2
        colon = PALETTE[index]
        s.box(
            (x, 0, BOTTOM - 0.10),
            (wide + 0.06, deep + 0.06, 0.20),
            TANK_RIM,
            "Common level tank base",
        )
        s.box(
            (x, 0, BOTTOM + h / 2000),
            (wide - 0.015, deep - 0.015, h / 1000),
            WATER,
            "Measured original water volume",
        )
        for u in (lo, hi):
            for v in (down, up):
                s.box(
                    (u, v, (TOP + BOTTOM) / 2),
                    (0.056, 0.056, TOP - BOTTOM),
                    TANK_RIM,
                    "Straight-sided upright frame",
                )
        for z in (BOTTOM, TOP):
            for u in (lo, hi):
                s.beam(
                    (u, down, z), (u, up, z), 0.046, TANK_RIM, "Straight frame depth"
                )
            for v in (down, up):
                s.beam((lo, v, z), (hi, v, z), 0.046, TANK_RIM, "Straight frame width")
        for axis, coords in (
            (
                (wide, 0.023, TOP - BOTTOM),
                ((x, down, (TOP + BOTTOM) / 2), (x, up, (TOP + BOTTOM) / 2)),
            ),
            (
                (0.023, deep, TOP - BOTTOM),
                ((lo, 0, (TOP + BOTTOM) / 2), (hi, 0, (TOP + BOTTOM) / 2)),
            ),
        ):
            for center in coords:
                s.solids.append(
                    {
                        "kind": "glass",
                        "point": center,
                        "size": axis,
                        "color": (136, 168, 159),
                    }
                )
        for suffix, (u, v) in zip(
            ("p", "x", "y"), ((lo, down), (hi, down), (lo, up)), strict=True
        ):
            name2 = name + suffix
            s.mark(name2, (u, v, TOP + 0.026), colon, 0.075)
            gates.append(name2)
        z = BOTTOM + h / 1000
        col = colon if index else HOT
        s.mark(name + "level", (x, down - 0.032, z), col, 0.064, face="front")
        faces.append(name + "level")
        s.label(name.upper(), (x, down - 0.057, 1.69), 0.15, face="front")
        s.cylinder((x, 2.35, 0.24), 0.114, 0.27, colon, "Tagged hose coupling")
        s.mark("port" + name, (x, 2.159, 0.275), colon, 0.056, face="back")
        s.box(
            (x, 2.646, 0.37), (0.08, 0.070, 0.26), colon, "Coupling index label plate"
        )
        s.mark("rear" + name, (x, 2.68, 0.465), colon, 0.058, face="back")
        # Bottom outlet branches connect the common line to each tank wall,
        # behind the external access shroud.
        pipe(s, (x, up + 0.014, BOTTOM + 0.035), (x, 2.20, BOTTOM + 0.035))
        if not index or x == trial_x:
            s.cylinder(
                (x, 2.53, 0.263), 0.103, 0.147, (73, 92, 83), "Seated hose ferrule ring"
            )
        else:
            s.box(
                (x, 2.45, 0.274),
                (0.217, 0.14, 0.19),
                (115, 126, 117),
                "Unused port cap",
            )
    for aa, bb in (
        ((0, 2.48, 0.245), (0, 3.12, 0.245)),
        ((0, 3.12, 0.245), (trial_x, 3.12, 0.245)),
        ((trial_x, 3.12, 0.245), (trial_x, 2.48, 0.245)),
    ):
        pipe(s, aa, bb)
    s.box(
        (trial_x, 3.145, 0.268), (0.13, 0.12, 0.12), (85, 97, 79), "Fitted joint collar"
    )
    s.mark("joint", (trial_x, 3.22, 0.268), HOT, 0.063, face="back")
    s.box(
        (3.29, 2.101, 0.292),
        (8.9, 0.09, 0.575),
        (126, 134, 114),
        "Fixed pipe-shaft front guard",
    )
    s.box(
        (3.12, 2.85, 0.62),
        (7.2, 1.32, 0.10),
        (133, 136, 117),
        "Removable service pipe shroud",
    )
    gauge_x = -1.31
    s.box(
        (gauge_x, -1.24, 1.035),
        (0.196, 0.08, 1.62),
        (180, 169, 144),
        "Visible sight-level gauge",
    )
    gy = -1.29
    for k, color, (lo, hi) in zip(OPTIONS, PALETTE[:4], BANDS, strict=True):
        s.box(
            (gauge_x, gy, BOTTOM + (lo + hi) / 2000),
            (0.17, 0.031, (hi - lo) / 1000),
            color,
            "Gauge band",
        )
        lower_x = gauge_x - 0.072
        upper_x = gauge_x + 0.072
        for suffix, x_point, height in (("lo", lower_x, lo), ("hi", upper_x, hi)):
            s.mark(
                k + suffix,
                (x_point, gy - 0.027, BOTTOM + height / 1000),
                color,
                0.044,
                face="front",
            )
        s.label(
            k,
            (gauge_x - 0.156, gy - 0.046, BOTTOM + (lo + hi) / 2000),
            0.113,
            face="front",
        )
        faces.extend((k + "lo", k + "hi"))
    for k, z in (("zero", BOTTOM), ("pitch", BOTTOM + 1.0)):
        s.mark(k, (gauge_x - 0.32, gy - 0.03, z), METRIC, 0.057, face="front")
        faces.append(k)
    s.box(
        (gauge_x - 0.32, gy, 1.02),
        (0.061, 0.04, 1.64),
        TANK_RIM,
        "Gauge calibration riser",
    )
    s.label("1 m", (gauge_x - 0.51, gy - 0.04, BOTTOM + 0.59), 0.111, face="front")
    for k, u, v in (
        ("ground0", 1.7, -2.68),
        ("groundX", 2.7, -2.68),
        ("groundY", 1.7, -1.68),
    ):
        s.mark(k, (u, v, 0.026), FRAME, 0.071)
        gates.append(k)
    for x, y in ((-1.9, 1.4), (0.91, -2.75), (8.5, -2.49), (7.8, 3.75), (5.43, -3.35)):
        s.clutter((x, y, 0.33), (123, 132, 108), (0.55, 0.55, 0.64))
    s.box(
        (8.48, 0.04, 0.91),
        (0.60, 1.50, 1.80),
        (112, 132, 115),
        "Disconnected utility cabinet",
    )
    s.shot((3.38, 0, 14), (3.38, 0, 0), 10.75, *gates, height_pixels=900)
    s.shot((3.23, -9.0, 1.02), (3.23, 0, 1.02), 10.85, *faces)
    s.shot((10, -1.75, 1.84), (8.53, 0.12, 0.79), 2.62)
    s.shot(
        (3.12, 6.0, 0.33),
        (3.12, 0, 0.33),
        8.45,
        "rearGauge",
        "rearSlim",
        "rearWide",
        "joint",
        height_pixels=390,
    )
    # The role labels in the optical dataset are physical keys, not answer hints.
    for name in ("gauge", "slim", "wide"):
        old = "rear" + name
        new = "rear" + name.title()
        s.marks[new] = s.marks.pop(old)
        for record in s.solids:
            if record.get("name") == old:
                record["name"] = new
    return s


def layout() -> Record:
    return make_layout(FIELDS, WORLDS, vessel_room, verdict)

"""Two equal-time drift observations registered to a straight quay."""

from spatial_benchmark.dataset.authoring.service_scene import (
    PALETTE,
    Space,
    make_layout,
)
from spatial_benchmark.dataset.authoring.spec import Record

CASE_ID = "rowing_basin_current_landing"
QUERY = "registered_current_ground_heading"
TITLE = "Practice kayak at the regatta basin"
QUESTION = (
    "The current runs steadily along the quay. The kayaker repeats the heading and "
    "water-relative pace shown in the still-water trial. Read the cork trial from Image 2 "
    "to Image 4 and the still-water trial from Image 5 to Image 6. The two intervals are "
    "equal. Starting at the raft, which marked landing does the kayak reach first? Choose one."
)
OPTIONS = {k: f"Landing {k}" for k in "ABCD"}
SOURCE = (1, 2, 4, 5, 6)
RELEASE = (1, 2, 3, 4, 5, 6)
BASE = [500, -125, 1000]
TWIN = [-250, -125, 1000]
FIELDS = ("intercept", "drift", "advance") + tuple(
    f"{side}{k}" for k in OPTIONS for side in ("near", "far")
)
QUAY = 8000
BANDS = (-3000, -1000, 1000, 3000)
LANDING_HALF = 900
WATER = (88, 144, 151)
CONCRETE = (163, 156, 134)
TIMBER = (151, 119, 86)
FRAME = (63, 180, 194)
ANCHOR = (245, 96, 77)
BOAT = (171, 132, 82)
PIN = (245, 200, 58)
CORK_START = (1.55, 1.32, 0.143)
BOAT_START = (0.9, -7.3, 0.145)


def state(drift: int, dy: int, dx: int) -> dict[str, int]:
    lateral = (drift + dy) * QUAY // dx
    return dict(
        zip(
            FIELDS,
            (
                lateral,
                drift,
                dx,
                *(u for b in BANDS for u in (b - LANDING_HALF, b + LANDING_HALF)),
            ),
            strict=True,
        )
    )


def verdict(w: dict[str, int]) -> str:
    return "".join(
        k
        for k in OPTIONS
        if w["advance"] > 0 and w["near" + k] < w["intercept"] < w["far" + k]
    )


def datum(
    s: Space, prefix: str, x: float, y: float, z: float = 0.14
) -> tuple[str, ...]:
    coords = (("0", 0.0, 0.0), ("x", 1.0, 0.0), ("y", 0.0, 1.0))
    names = []
    for suffix, dx, dy in coords:
        name = prefix + suffix
        s.cylinder((x + dx, y + dy, 0.065), 0.077, 0.13, CONCRETE, "Notched depth buoy")
        s.mark(name, (x + dx, y + dy, z), ANCHOR if suffix == "0" else FRAME, 0.066)
        names.append(name)
    return tuple(names)


def basin(w: dict[str, int]) -> Space:
    s = Space(lighting=(0.56, 370))
    s.floor((4, -1.15), (13.0, 19.1), color=CONCRETE)
    for center, size in (
        ((4.10, 0.0, 0.018), (8.30, 8.0, 0.025)),
        ((1.88, -7.35, 0.021), (5.20, 3.35, 0.028)),
    ):
        s.box(center, size, WATER, "Open water")
    s.box((8.49, 0, 0.095), (0.98, 8.28, 0.19), TIMBER, "Landing quay")
    for i in range(-14, 15):
        s.box(
            (8.545, i * 0.275, 0.193),
            (0.87, 0.011, 0.004),
            (101, 83, 61),
            "Board joint",
        )
    s.box((-0.22, 0, 0.13), (0.47, 1.2, 0.26), TIMBER, "Floating start raft")
    s.mark("raft", (0, 0, 0.267), PIN, 0.081)
    bkeys = []
    for k, y, c in zip(OPTIONS, BANDS, PALETTE[:4], strict=True):
        yy = y / 1000
        for suffix, v in (("near", yy - 0.9), ("far", yy + 0.9)):
            s.cylinder((8.0, v, 0.19), 0.068, 0.38, c, "Colored landing piling")
            key = suffix + k
            s.mark(key, (8.0, v, 0.385), c, 0.065)
            bkeys.append(key)
        s.label(k, (8.44, yy, 0.207), 0.295)
        for i in range(4):
            s.box(
                (8.284, yy - 0.65 + i * 0.42, 0.206),
                (0.22, 0.019, 0.014),
                c,
                "Painted landing guide",
            )
    overview = datum(s, "quay", 0.25, -1.67)
    drift_keys = datum(s, "drift", 0.63, 0.46)
    pace_keys = datum(s, "pace", 0.44, -8.14)
    s.cylinder(CORK_START, 0.104, 0.115, BOAT, "Drift Cork Body")
    s.mark("cork", (CORK_START[0], CORK_START[1], 0.206), PIN, 0.068)
    bx, by, bz = BOAT_START
    s.box((bx, by, bz), (0.72, 0.27, 0.11), (124, 154, 131), "Trial Kayak Hull")
    s.cylinder(
        (bx + 0.355, by, bz), 0.135, 0.11, (124, 154, 131), "Trial Kayak Rounded Bow"
    )
    s.cylinder(
        (bx - 0.355, by, bz), 0.135, 0.11, (124, 154, 131), "Trial Kayak Rounded Stern"
    )
    s.mark("kayak", (bx, by, 0.258), PIN, 0.061)
    s.box((bx, by, bz + 0.075), (0.32, 0.30, 0.045), STEEL, "Trial Kayak Seat")
    s.box(
        (4.85, -7.08, 0.24),
        (0.15, 3.08, 0.45),
        (129, 147, 125),
        "Locked test lane wall",
    )
    s.label("STILL WATER", (2.65, -9.10, 0.055), 0.215)
    s.box(
        (1.6, -5.40, 0.38),
        (2.3, 0.73, 0.65),
        (145, 127, 95),
        "Low boathouse storage shelf",
    )
    for x, y in ((1.47, -5.26), (4.2, -4.43), (9.2, 3.54), (0.2, 4.52), (6.24, -5.14)):
        s.clutter((x, y, 0.22), (129, 127, 104), (0.63, 0.56, 0.44))
    s.box(
        (5.60, -4.18, 0.145), (1.84, 0.32, 0.17), (142, 141, 106), "Stored flat canoe"
    )
    s.shot((4, 0, 15), (4, 0, 0), 10.90, *overview, "raft", *bkeys, height_pixels=940)
    s.shot((1.18, 1.28, 9), (1.18, 1.28, 0), 3.80, *drift_keys, "cork")
    s.shot((7.66, -6.15, 2.22), (5.67, -4.74, 0.3), 3.20)
    s.shot((1.18, 1.28, 9), (1.18, 1.28, 0), 3.80, *drift_keys, "cork")
    s.shot((1.67, -7.40, 9), (1.67, -7.40, 0), 4.30, *pace_keys, "kayak")
    s.shot((1.67, -7.40, 9), (1.67, -7.40, 0), 4.30, *pace_keys, "kayak")
    return s


STEEL = (76, 94, 89)


def layout() -> Record:
    return make_layout(
        FIELDS, {"base": state(*BASE), "twin": state(*TWIN)}, basin, verdict
    )

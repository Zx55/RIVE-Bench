"""Two round heads follow linked perpendicular slides in a shared plane."""

from spatial_benchmark.dataset.authoring.room_survey import (
    BRASS,
    IVORY,
    RUST,
    STEEL,
    TEAL,
    WOOD,
    Survey,
)
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout

CASE_ID = "coupled_crossing_slides"
TITLE = "Synchronized crossing slides"
QUERY = "coupled_slide_minimum_clearance"
QUESTION = (
    "Run each setup from the marked start to the stop of the master slide. "
    "The two heads are at the same height and move together at the same speed. "
    "In which setups do the heads stay apart throughout? Choose all that apply."
)
OPTIONS = {key: f"Setup {key}" for key in "ABCD"}
NAMES = (
    "sign",
    "travel",
    "master_radius",
    "follower_radius",
    *(key + coord for key in "abcd" for coord in "uv"),
)
BASE = dict(zip(NAMES, (-1, 8, 1, 1, 3, 3, 1, 5, 5, 9, 7, -6), strict=True))
TWIN = BASE | {"sign": 1}
CONTROLS = {
    "wider_heads": (BASE | {"follower_radius": 2}, "D"),
    "early_master_stop": (BASE | {"travel": 1}, "ABCD"),
    "change_follower_phase": (BASE | {"bv": 2}, "CD"),
}


def stays_apart(sign: int, travel: int, radius: int, u: int, v: int) -> bool:
    twice = min(2 * travel, max(0, u - sign * v))
    separation_square = (twice - 2 * u) ** 2 + (2 * v + sign * twice) ** 2
    return separation_square > 4 * radius * radius


def answer(state: dict[str, int]) -> str:
    total_radius = state["master_radius"] + state["follower_radius"]
    return "".join(
        key.upper()
        for key in "abcd"
        if stays_apart(
            state["sign"],
            state["travel"],
            total_radius,
            state[key + "u"],
            state[key + "v"],
        )
    )


def drive(state: dict[str, int]) -> Plate:
    obs = Survey(
        "Working belt and the visible keyed follower attachment",
        (-4.65, 4.65, -3.75, 4),
        theme="slate",
    )
    for x in (-2.1, 2.1):
        obs.segment((x, -2.34), (x, 2.34), (59, 58, 49), width=0.36, height=0.40)
        for y in (-2.34, 2.34):
            obs.plate.disk(obs.xy(x, y), 0.53, STEEL, z=0.38)
            obs.plate.disk(obs.xy(x, y), 0.38, WOOD, z=0.42)
    for y in (-2.67, 2.67):
        obs.segment((-2.1, y), (2.1, y), (59, 58, 49), width=0.36, height=0.40)
    obs.arrow((-1.25, 2.67), (0.94, 2.67), IVORY)
    obs.arrow((2.1, 1.88), (2.1, 0.9), IVORY)
    obs.arrow((-2.1, -1.90), (-2.1, -0.91), IVORY)
    obs.text((0, 3.4), "WORKING DRIVE", size=0.32)
    obs.mark("run_l", (-2.1, -0.20), color=IVORY, size=0.13, z=0.57)
    obs.mark("run_r", (2.1, -0.20), color=IVORY, size=0.13, z=0.57)

    clamp_x = -2.1 * state["sign"]
    follower_side = -state["sign"]
    obs.rect((clamp_x, -0.74), (0.71, 0.81), TEAL, height=0.33, foot=0.40)
    obs.segment(
        (clamp_x, -0.74),
        (clamp_x + 0.75 * follower_side, -0.74),
        TEAL,
        width=0.32,
        height=0.53,
    )
    obs.mark("attachment", (clamp_x, -0.74), color=TEAL, size=0.18, z=0.76)
    obs.text((clamp_x + 1.21 * follower_side, -1.52), "FOLLOWER", size=0.30)
    return obs.plate


def panel(state: dict[str, int], pair: str) -> Plate:
    obs = Survey(
        "Mounted master and follower heads at their starting indexes",
        (-1.70, 21.4, -15.6, 18.6),
        theme="linen",
    )
    obs.axis("y", -7, 10)
    radius = state["follower_radius"]
    for key, offset in zip(pair, (0, 11), strict=True):
        u, v = state[key + "u"], state[key + "v"]
        x = offset + u
        obs.rect((offset + 4, 1.5), (9.5, 32.6), (188, 184, 165), height=0.07)
        obs.segment(
            (offset, 0), (offset + 9.05, 0), (132, 112, 63), width=0.18, height=0.37
        )
        obs.segment((x, -14.5), (x, 17.6), STEEL, width=0.22, height=0.35)
        for tick in range(9):
            obs.segment(
                (offset + tick, -0.43),
                (offset + tick, -0.21),
                IVORY,
                width=0.045,
                height=0.39,
            )
        obs.plate.disk(
            obs.xy(offset, 0), state["master_radius"] * obs.scale, BRASS, z=0.43
        )
        obs.plate.disk(obs.xy(x, v), radius * obs.scale, TEAL, z=0.43)
        obs.mark(key + "start", (offset, 0), color=BRASS, size=0.105, z=0.51)
        obs.mark(key + "follower", (x, v), color=TEAL, size=0.14, z=0.51)
        obs.mark(key + "x0", (offset, -7), color=IVORY, size=0.112, z=0.42)
        obs.mark(key + "x8", (offset + 8, -7), color=RUST, size=0.115, z=0.42)
        obs.segment(
            (offset, -7), (offset + 8, -7), (98, 103, 84), width=0.055, height=0.37
        )
        for tick in range(1, 8):
            obs.segment(
                (offset + tick, -7.15),
                (offset + tick, -6.85),
                IVORY,
                width=0.039,
                height=0.42,
            )
        obs.plate.measuring(
            key + "u",
            key + "follower",
            key + "x0",
            key + "x8",
            axis="x",
            units=8,
            value=u,
        )
        obs.read(key + "v", key + "follower", "y", v)
        obs.text((offset + 4, 17.96), f"SETUP {key.upper()}", size=0.35, z=0.47)
    return obs.plate


def stop_and_radii(state: dict[str, int]) -> Plate:
    obs = Survey(
        "Master travel and the shared-height head sizes",
        (-1.8, 9.5, -1.8, 6.26),
        theme="clay",
    )
    obs.axis("x", 0, 8)
    travel = state["travel"]
    obs.segment((0, 0), (travel, 0), STEEL, width=0.27, height=0.35)
    for x, label in [(0, "START"), (travel, "STOP")]:
        obs.rect((x, 0.08), (0.44, 0.74), WOOD, height=0.16, foot=0.28)
        obs.mark(
            "travel" if x else "track_start",
            (x, 0.08),
            color=RUST if x else BRASS,
            size=0.135,
            z=0.47,
        )
        obs.text((x, 0.68), label, size=0.28)
    obs.read("travel", "travel", "x", travel)
    for key, y, pigment, label in (
        ("master_radius", 2.33, BRASS, "MASTER HEAD"),
        ("follower_radius", 4.72, TEAL, "FOLLOWER HEAD"),
    ):
        radius = state[key]
        obs.plate.disk(obs.xy(0, y), radius * obs.scale, pigment, z=0.39)
        obs.mark(key + "center", (0, y), color=pigment, size=0.098, z=0.50)
        obs.mark(key, (radius, y), color=IVORY, size=0.10, z=0.51)
        obs.segment((0, y), (radius, y), IVORY, width=0.065, height=0.49)
        obs.read(key, key, "x", radius)
        obs.text((radius + 1.87, y), label, size=0.33)
    return obs.plate


def spare() -> Plate:
    obs = Survey(
        "Uncoupled spare slide heads on their parking dock",
        (-3.6, 4.7, -2.8, 3.2),
        theme="limestone",
    )
    obs.rect((0, 0), (5.2, 2.7), WOOD, height=0.25, foot=0.29)
    for x, color in ((-1.38, BRASS), (1.38, TEAL)):
        obs.plate.disk(obs.xy(x, 0), 0.55, color, z=0.66)
        obs.rect((x, 0), (0.37, 0.75), STEEL, height=0.12, foot=0.66)
        obs.accent((x, -0.61), RUST)
    obs.text((0, 1.72), "PARKED SPARES", size=0.31)
    return obs.plate


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}

    def plates(variant: str) -> list[Plate]:
        state = worlds[variant]
        return [
            drive(state),
            panel(state, "ab"),
            panel(state, "cd"),
            stop_and_radii(state),
            spare(),
        ]

    return layout(NAMES, worlds, plates, answer)

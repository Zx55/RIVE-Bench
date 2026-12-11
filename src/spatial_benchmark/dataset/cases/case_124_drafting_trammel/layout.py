"""A keyed trammel constrains a tracing point to an entire elliptical quarter."""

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
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    PAINT,
    Plate,
    layout,
)

CASE_ID = "drafting_trammel"
TITLE = "Keyed drawing trammel"
QUERY = "keyed_ellipse_stripe_crossings"
QUESTION = (
    "Slide the mounted trammel through its full travel between the rails' end stops. "
    "Which marked line segments does the red stylus cross? Choose all that apply."
)
OPTIONS = {letter: f"Line segment {letter}" for letter in "ABCD"}
NAMES = (
    "span",
    "tip",
    "key",
    *(f"{k}{part}" for k in "abcd" for part in ("x", "lo", "hi")),
)
BASE = dict(
    zip(NAMES, (10, 4, 0, 4, 21, 26, 8, 12, 17, 20, 5, 12, 18, 18, 24), strict=True)
)
TWIN = BASE | {"key": 1}
CONTROLS = {"central_stylus": (BASE | {"tip": 5}, "")}


def crosses(a: int, b: int, x: int, lo: int, hi: int) -> bool:
    height_squared = b * b * (a * a - x * x)
    return x <= a and lo * lo * a * a <= height_squared <= hi * hi * a * a


def answer(state: dict[str, int]) -> str:
    a, b = 4 * (state["span"] - state["tip"]), 4 * state["tip"]
    if state["key"]:
        a, b = b, a
    return "".join(
        key.upper()
        for key in "abcd"
        if crosses(a, b, *(state[f"{key}{p}"] for p in ("x", "lo", "hi")))
    )


def track(state: dict[str, int]) -> Plate:
    """Show two retained rail seats and their physically distinct mating keys."""
    stage = Survey(
        "Drafting board with two captive keyed ways",
        (-1.5, 11, -1.5, 11),
        theme="slate",
    )
    length = state["span"]
    for direction in (0, 1):
        x, y = (1, 0) if direction == 0 else (0, 1)
        px, py = y, x
        for side in (-1, 1):
            offset = side * 0.28
            stage.segment(
                (offset * px, offset * py),
                (length * x + offset * px, length * y + offset * py),
                STEEL,
                width=0.19,
                height=0.36,
            )
        stage.segment(
            (length * x - 0.44 * px, length * y - 0.44 * py),
            (length * x + 0.44 * px, length * y + 0.44 * py),
            RUST,
            width=0.18,
            height=0.43,
        )

        coupling = (6.75 * x, 6.75 * y)
        square = direction == state["key"]
        if square:
            stage.rect(coupling, (0.97, 0.97), STEEL, height=0.20, foot=0.37)
        else:
            stage.plate.disk(stage.xy(*coupling), 0.49, STEEL, z=0.45)
        stage.mark(
            "square" if square else "round",
            coupling,
            color=TEAL if square else BRASS,
            size=0.147,
            z=0.59,
        )

    stage.mark("corner", (0, 0), color=IVORY, size=0.12, z=0.52)
    stage.text((4.6, -0.76), "CROSS RAIL", size=0.29)
    stage.text((1.43, 8.85), "UP RAIL", size=0.29)
    return stage.plate


def bar(state: dict[str, int]) -> Plate:
    stage = Survey(
        "Tool bar underside, keyed shoes and tracing stylus",
        (-1.2, 11.1, -2.2, 2.0),
        theme="clay",
    )
    stage.axis("x", 0, 10)
    length, tip = state["span"], state["tip"]
    stage.rect((length / 2, 0), (length + 0.62, 0.68), WOOD, height=0.28, foot=0.31)
    stage.rect((0, 0), (1.01, 1.04), STEEL, height=0.28, foot=0.53)
    stage.plate.disk(stage.xy(length, 0), 0.53, STEEL, z=0.66)
    stage.mark(
        "tool_square",
        (0, 0),
        color=TEAL,
        size=0.148,
        z=0.80,
        label="Square shoe",
        label_offset=(0.34, 0.94),
    )
    stage.mark(
        "span",
        (length, 0),
        color=BRASS,
        size=0.148,
        z=0.80,
        label="Round shoe",
        label_offset=(-0.38, 0.94),
    )
    stage.mark(
        "tip",
        (tip, 0),
        color=RUST,
        size=0.182,
        z=0.70,
        label="Red stylus",
        label_offset=(0.04, 0.64),
    )
    stage.read("span", "span", "x", length)
    stage.read("tip", "tip", "x", tip)
    return stage.plate


def witness_paper(state: dict[str, int]) -> Plate:
    stage = Survey(
        "Ruled drafting paper with untouched marked segments",
        (-0.9, 7.45, -0.9, 7.95),
        theme="linen",
    )
    stage.axis("x", 0, 28, values_per_tick=4)
    stage.axis("y", 0, 28, values_per_tick=4)
    stage.rect((3.55, 3.62), (7.17, 7.31), (202, 194, 168), height=0.032)
    for pos in range(8):
        stage.segment((pos, 0), (pos, 7), (157, 154, 137), width=0.017, height=0.28)
        stage.segment((0, pos), (7, pos), (157, 154, 137), width=0.017, height=0.28)

    for key, color in zip("abcd", PAINT):
        x, low, high = (state[key + part] / 4 for part in ("x", "lo", "hi"))
        stage.segment((x, low), (x, high), color, width=0.102, height=0.31)
        stage.mark(key + "lo", (x, low), color=color, size=0.085, z=0.35)
        stage.mark(
            key + "hi", (x, high), color=color, size=0.085, z=0.35, label=key.upper()
        )
        for part, mark, axis in (
            ("x", key + "lo", "x"),
            ("lo", key + "lo", "y"),
            ("hi", key + "hi", "y"),
        ):
            stage.read(key + part, mark, axis, state[key + part], ticks=4)

    stage.text((4.15, 0.40), "CORNER REGISTERED TO BOTH RAILS", size=0.25)
    return stage.plate


def spare() -> Plate:
    stage = Survey(
        "Maintenance bench with an unrelated central stylus",
        (-3.8, 3.8, -2.2, 2.0),
        theme="limestone",
    )
    stage.rect((0, 0), (5.8, 0.73), WOOD, height=0.36, foot=0.28)
    for x in (-2.42, 2.42):
        stage.rect((x, 0), (0.80, 0.85), RUST, height=0.22, foot=0.57)
        stage.plate.disk(stage.xy(x, 0), 0.18, STEEL, z=0.82)
    stage.plate.disk(stage.xy(0, 0), 0.29, BRASS, z=0.71)
    stage.plate.disk(stage.xy(0, 0), 0.11, RUST, z=0.76)
    stage.text((0, 1.1), "MAINTENANCE", size=0.31)
    return stage.plate


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}

    def plates(variant: str) -> list[Plate]:
        state = worlds[variant]
        return [track(state), bar(state), witness_paper(state), spare()]

    return layout(NAMES, worlds, plates, answer)

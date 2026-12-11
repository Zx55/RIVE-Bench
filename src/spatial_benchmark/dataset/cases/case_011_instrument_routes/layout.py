"""Shared world states, alternate dock assignments and original camera poses."""

from dataclasses import dataclass, replace
from pathlib import Path
from typing import Self

from spatial_benchmark.dataset.artifacts import read_json
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

SIZE = (1120, 710)
VIEWS = tuple(range(1, 7))
CONTROL_NAMES = (
    "omit_intake",
    "omit_first_lock",
    "omit_second_lock",
    "omit_fork",
    "omit_one_bar",
    "omit_three_bar",
    "yaw_one_bar",
    "yaw_three_bar",
    "transverse_three_bar",
)
SOURCES = (
    ("Intake open cases", (-10.0, -7.0), (0.08, -0.06, 6.1), 48),
    ("Loading lock rails", (-5.0, -7.0), (0.07, 0.06, 6.6), 49),
    ("Transfer lock rails", (0.0, -7.0), (-0.08, 0.09, 6.6), 49),
    ("Delivery track fork", (0.0, -2.5), (0, 0.12, 9.5), 41),
    ("One bar dock", (-2.18, 0.56), (0.015, -0.060, 6.3), 63),
    ("Three bar dock", (2.18, 0.56), (-0.017, -0.062, 6.3), 63),
)
CENTER = {
    "dock_y": 0.92,
    "pad_height": 1.069,
    "screw_height": 1.141,
    "tip_height": 1.307,
}
THRESHOLDS = ((-2.18, -0.47, 1), (2.18, -0.47, 3))
TRACKS = tuple(
    tuple(
        (side * x, y)
        for x, y in (
            (0.82, -4.7),
            (0.82, -3.65),
            (1.07, -3.02),
            (1.82, -2.3),
            (2.18, -1.56),
            (2.18, 0.75),
        )
    )
    for side in (-1, 1)
)
RIM_SCREWS = ((-490, -270), (490, -270), (490, 270), (-490, 270))
RIM_OUTLINE = (
    (-625, -355),
    (470, -355),
    (596, -233),
    (596, 260),
    (496, 355),
    (-625, 355),
)
FACES = ("orange", "teal"), ("navy", "yellow"), ("ivory", "plum")
OPTIONS = "ABCD"
LAYOUT = read_json(Path(__file__).with_name("geometry.json"))
PAD = tuple(map(tuple, LAYOUT["pads"]))


@dataclass(frozen=True)
class State:
    pad_order: tuple[int, ...]
    first: tuple[int, ...]
    second: tuple[int, ...]
    fork: tuple[int, ...]
    yaw: tuple[int, ...]
    probes: tuple[tuple[int, ...], ...]

    def trace(self: Self) -> tuple[tuple[int, ...], ...]:
        stages = [self.pad_order]
        for map_at in (self.first, self.second, self.fork):
            stages.append(tuple(stages[-1][i] for i in map_at))
        return tuple(stages)

    def local(self: Self, option: int) -> tuple[int, int]:
        sign = self.yaw[option // 2]
        x, y = self.probes[option]
        return sign * x, sign * y

    def margins(self: Self) -> tuple[int, ...]:
        values = []
        for i in range(len(OPTIONS)):
            u, v = self.local(i)
            left, right, low, high = PAD[self.trace()[-1][i // 2]]
            values.append(min(u - left, right - u, v - low, high - v))
        return tuple(values)

    def answer(self: Self) -> str:
        return "".join(
            option
            for option, value in zip(OPTIONS, self.margins(), strict=True)
            if value > 0
        )

    @classmethod
    def load(cls: type[Self], row: Record) -> Self:
        return cls(
            *(
                tuple(row[key])
                for key in ("pad_order", "first", "second", "fork", "yaw")
            ),
            tuple(map(tuple, row["probes"])),
        )


BASE = State.load(LAYOUT["worlds"]["0"])
TWIN = State.load(LAYOUT["transverse_witness"])


def schedule(variant: str) -> dict[str, State]:
    main = BASE if variant == "base" else TWIN
    altered = {
        CONTROL_NAMES[i - 1]: State.load(LAYOUT["worlds"][str(i)]) for i in range(1, 7)
    }
    altered["yaw_one_bar"] = State.load(LAYOUT["yaw_witnesses"]["5"])
    altered["yaw_three_bar"] = State.load(LAYOUT["yaw_witnesses"]["6"])
    altered["transverse_three_bar"] = TWIN
    if variant == "twin":
        adjusted = {
            name: replace(
                state,
                probes=(
                    state.probes[0],
                    state.probes[1],
                    TWIN.probes[2],
                    state.probes[3],
                ),
            )
            for name, state in altered.items()
        }
        adjusted["transverse_three_bar"] = BASE
        return {"main": TWIN, **adjusted}
    return {"main": main, **altered}


def capture_spec(identifier: int) -> tuple[str, int]:
    if identifier in VIEWS:
        return "main", identifier
    place = identifier - 7
    return CONTROL_NAMES[place // 6], VIEWS[place % 6]


def state(variant: str, identifier: int) -> State:
    return schedule(variant)[capture_spec(identifier)[0]]


def view(identifier: int) -> View:
    control, number = capture_spec(identifier)
    title, (x, y), (dx, dy, z), lens = SOURCES[number - 1]
    return View(
        identifier,
        f"{control} / {title}",
        (x + dx, y + dy, z),
        (x, y, 0.76 if number != 4 else 0),
        lens,
    )


def geometry() -> Record:
    return {
        **LAYOUT,
        "rim_screws_mm": [list(point) for point in RIM_SCREWS],
        "rim_outline_mm": [list(point) for point in RIM_OUTLINE],
        "tracks_m": [[list(point) for point in track] for track in TRACKS],
        "thresholds": [list(item) for item in THRESHOLDS],
        "heights_m": CENTER,
        "render_size": list(SIZE),
    }

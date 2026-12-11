"""Measured geometry and physical observations for Film gate episodes."""

from spatial_benchmark.dataset.authoring.room_survey import Survey
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout
from spatial_benchmark.dataset.authoring.mechanical_register import foil

from spatial_benchmark.dataset.authoring.room_survey import (
    BRASS,
    IVORY,
    RUST,
    STEEL,
    TEAL,
)

CASE_ID = "film_gate_episodes"
PERMUTATION = "DBCA"
FIXTURE_LABELS = dict(zip("ABCD", ("I", "II", "III", "IV"), strict=True))
OPTIONS = {
    option: f"Station {FIXTURE_LABELS[key]}"
    for option, key in zip("ABCD", "DBCA", strict=True)
}

State = dict[str, int]

WINDOWS = {
    "A": ((2, 5, 7, 11), (1, 4, 8, 10)),
    "B": ((2, 5, 14, 18), (0, 4, 15, 18)),
    "C": ((0, 6, 7, 8), (2, 6, 10, 11)),
    "D": ((2, 4, 19, 19), (6, 10, 19, 19)),
}
BASE = {"stop": 12}
for c, groups in WINDOWS.items():
    for prefix, ends in zip("sg", groups, strict=True):
        for segment, value in zip(("1l", "1r", "2l", "2r"), ends, strict=True):
            BASE[prefix + segment + c] = value
TWIN = BASE | {"stop": 20}
CONTROL_WORLDS = {
    "omit_view_1": BASE | {"s2lC": 10, "s2rC": 11},
    "omit_view_2": BASE | {"g2lC": 7, "g2rC": 8},
    "omit_view_3": TWIN,
}


def solve(state: State) -> str:
    def counted(c: str) -> int:
        return sum(
            max(0, state["s" + a + "l" + c], state["g" + b + "l" + c])
            < min(state["stop"], state["s" + a + "r" + c], state["g" + b + "r" + c])
            for a in ("1", "2")
            for b in ("1", "2")
        )

    return "".join(c for c in "ABCD" if counted(c) == 2)


def gate_view(state: State, prefix: str) -> Plate:
    is_guard = prefix == "s"
    theme = "slate" if is_guard else "clay"
    view = Survey(
        "Carriage wall aperture racks" if is_guard else "Recorder enable cam rack",
        (-1.25, 10.8, -1.2, 7.0),
        theme=theme,
    )
    view.axis("x", -2, 21, values_per_tick=2)
    color = RUST if is_guard else TEAL
    for i, c in enumerate("ABCD"):
        y = 5.7 - i * 1.65
        view.rect((4.9, y), (10.8, 0.63), STEEL, height=0.23)
        view.text((-0.91, y), FIXTURE_LABELS[c], size=0.4)
        for j in ("1", "2"):
            low, high = prefix + j + "l" + c, prefix + j + "r" + c
            a, b = state[low] / 2, state[high] / 2
            view.rect(
                ((a + b) / 2, y),
                (max(b - a, 0.085), 0.33),
                color,
                height=0.19,
                foot=0.46,
            )
            for tag, x, yy in ((low, a, y - 0.22), (high, b, y + 0.22)):
                view.mark(tag, (x, yy), color=IVORY, z=0.71, size=0.088)
                view.read(tag, tag, "x", state[tag], ticks=2)
    view.text((4.7, 6.56), "OPEN SLITS" if is_guard else "ENABLED SPANS", size=0.43)
    return view.plate


def stop_view(state: State) -> Plate:
    view = Survey(
        "Hard stop on the active carriage rail", (-1.2, 10.8, -2.0, 2.2), theme="linen"
    )
    view.axis("x", -2, 21, values_per_tick=2)
    x = state["stop"] / 2
    view.rect((4.9, 0), (10.9, 0.52), STEEL, height=0.25)
    view.rect((x, 0), (0.46, 1.23), RUST, height=0.58, foot=0.42)
    view.mark("stop", (x, 0), color=BRASS, z=1.02, label="FITTED STOP")
    view.read("stop", "stop", "x", state["stop"], ticks=2)
    view.text((2.5, 1.45), "RECEIVER ENGAGED / FORWARD TRAVEL")
    return view.plate


def plates(state: State) -> list[Plate]:
    return [
        gate_view(state, "s"),
        gate_view(state, "g"),
        stop_view(state),
        foil(
            "Maintenance rail with no active carriage",
            identity="DETACHED CARRIAGE / ROUND RECEIVER",
            shape="circle",
            span=8.7,
            offsets=(-2.7, 3.95),
            theme=1,
        ),
    ]


def answer(state: State) -> str:
    return "".join(sorted(PERMUTATION["ABCD".index(c)] for c in solve(state)))


CONTROLS = {name: (state, answer(state)) for name, state in CONTROL_WORLDS.items()}


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(tuple(BASE), worlds, lambda variant: plates(worlds[variant]), answer)

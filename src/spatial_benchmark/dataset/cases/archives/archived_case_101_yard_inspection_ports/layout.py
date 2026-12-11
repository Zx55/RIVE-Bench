"""Measured geometry and physical observations for Yard inspection ports."""

from spatial_benchmark.dataset.authoring.room_survey import Survey
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout
from spatial_benchmark.dataset.authoring.mechanical_register import foil

from spatial_benchmark.dataset.authoring.room_survey import RUST, STEEL, TEAL, WOOD
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import PAINT

CASE_ID = "yard_inspection_ports"
PERMUTATION = "ABCD"
OPTIONS = {"A": "Target A", "B": "Target B", "C": "Target C", "D": "Target D"}

State = dict[str, int]
BASE = dict(
    eye=0,
    dDoor=2,
    dGrille=4,
    dTarget=6,
    pA=-12,
    pB=-6,
    pC=6,
    pD=12,
    leftDoor=-3,
    rightDoor=5,
    leftGrille=-9,
    rightGrille=5,
)
TWIN = BASE | {"leftDoor": -6, "rightDoor": 6}
CONTROL_WORLDS = {
    "omit_view_1": BASE | {"pA": -8},
    "omit_view_2": TWIN,
    "omit_view_3": BASE | {"rightGrille": 9},
}


def solve(state: State) -> str:
    def clears(c: str) -> bool:
        endpoint = state["p" + c]
        depth = state["dTarget"]
        return all(
            state["left" + portal] * depth
            < state["eye"] * depth + state["d" + portal] * (endpoint - state["eye"])
            < state["right" + portal] * depth
            for portal in ("Door", "Grille")
        )

    return "".join(c for c in "ABCD" if clears(c))


def layout_view(state: State) -> Plate:
    view = Survey("Inspection yard survey", (-7.8, 7.8, -1, 4.4), theme="limestone")
    view.axis("x", -14, 14, values_per_tick=2)
    view.axis("y", -2, 8, values_per_tick=2)
    view.wall((-7.1, -0.65), (-7.1, 3.8), WOOD)
    view.wall((7.1, -0.65), (7.1, 3.8), WOOD)
    view.rect((0, 0), (0.9, 0.55), STEEL, height=0.15)
    view.mark("eye", (state["eye"] / 2, 0), label="STAND", z=0.49)
    view.read("eye", "eye", "x", state["eye"], ticks=2)
    for key, title in (
        ("dDoor", "DOOR"),
        ("dGrille", "GRILLE"),
        ("dTarget", "TARGET RAIL"),
    ):
        y = state[key] / 2
        view.segment((-6.8, y), (6.8, y), STEEL, width=0.17, height=0.34)
        view.mark(key, (-6.6, y), label=title, label_offset=(0.55, 0.19))
        view.read(key, key, "y", state[key], ticks=2)
    for c, tint in zip("ABCD", PAINT, strict=False):
        tag = "p" + c
        x, y = state[tag] / 2, state["dTarget"] / 2
        view.rect((x, y), (0.55, 0.5), tint, height=0.14)
        view.mark(tag, (x, y), label=c, z=0.4)
        view.read(tag, tag, "x", state[tag], ticks=2)
    view.text((3.2, -0.55), "SILL REFERENCES / COMMON YARD ZERO", size=0.23)
    return view.plate


def aperture(state: State, part: str) -> Plate:
    view = Survey(
        f"Installed {part.lower()} sill",
        (-7.8, 7.8, -2.7, 2.0),
        theme="clay" if part == "Door" else "slate",
    )
    view.axis("x", -14, 14, values_per_tick=2)
    left_tag, right_tag = "left" + part, "right" + part
    left, right = state[left_tag] / 2, state[right_tag] / 2
    color = RUST if part == "Door" else TEAL
    for edge, outer, tag in ((left, -7.1, left_tag), (right, 7.1, right_tag)):
        view.rect(((edge + outer) / 2, 0), (abs(edge - outer), 1.5), color, height=0.56)
        view.mark(tag, (edge, 0), z=0.83)
        view.read(tag, tag, "x", state[tag], ticks=2)
    view.text((0, 1.43), f"FIXED {part.upper()} / OPEN SILL")
    for pos in (-6.8, 6.8):
        view.rect((pos, -1.61), (0.52, 0.44), STEEL, height=0.31)
    return view.plate


def plates(state: State) -> list[Plate]:
    return [
        layout_view(state),
        aperture(state, "Door"),
        aperture(state, "Grille"),
        foil(
            "Replacement grille on rack",
            identity="PARKING RACK / ROUND SHOE",
            shape="circle",
            span=8.2,
            offsets=(-3.48, 3.72),
            theme=1,
        ),
    ]


def answer(state: State) -> str:
    return "".join(sorted(PERMUTATION["ABCD".index(c)] for c in solve(state)))


CONTROLS = {name: (state, answer(state)) for name, state in CONTROL_WORLDS.items()}


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(tuple(BASE), worlds, lambda variant: plates(worlds[variant]), answer)

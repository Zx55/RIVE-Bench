"""The bent profile centerline and the four separate insertion trials."""

from itertools import pairwise

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

CASE_ID = "three_axis_insertion"
TITLE = "Inserting the welded three-axis tube"
QUERY = "frame_collision_in_vertical_insertion"
QUESTION = (
    "Which checking heads would the keyed tube touch while following the fitted guide to the lower stop? "
    "Fit each frame separately. Select all that apply."
)
OPTIONS = {letter: f"Frame {letter}" for letter in "ABCD"}
NAMES = (
    "Front weld survey",
    "Crosswise weld survey",
    "Jig key and frame positions",
    "Frame elevations and guide stops",
    "Spare bent cartridge",
    "Fitted guide path",
)
SOURCE = (1, 2, 3, 4, 6)
CONTROL_ROLES = {
    11: (1, "omit_front"),
    12: (2, "omit_side"),
    13: (3, "omit_plan"),
    14: (4, "omit_heights"),
    15: (6, "twin"),
}
GRID_MM = 100
PIPE_HALF = 16
PROBE_HALF = 23


def guide_points(drop: int, knee: int, slide: int) -> tuple[tuple[int, int, int], ...]:
    return ((0, 0, 0), (0, 0, -knee), (slide, 0, -knee), (slide, 0, -drop))


def piece_margin(
    start: list[int],
    end: list[int],
    probe: list[int],
    pose_before: tuple[int, int, int],
    pose_after: tuple[int, int, int],
) -> int:
    separation = PIPE_HALF + PROBE_HALF
    margins = []
    for a, b, point, u, v in zip(
        start, end, probe, pose_before, pose_after, strict=True
    ):
        lower = min(a, b) + min(u, v)
        upper = max(a, b) + max(u, v)
        margins.extend((upper - point + separation, point - lower + separation))
    return min(margins)


def state(variant: str) -> Record:
    corner = 200 if variant == "omit_side" else 300
    points = [
        [0, 0, 400],
        [300, 0, 400],
        [300, 0, 300],
        [300, corner, 300],
        [300, corner, 200],
        [0 if variant == "omit_front" else 600, corner, 200],
    ]
    probes = [[70, 0, 210], [210, 200, 200], [400, 120, 200], [690, 300, 20]]
    if variant == "omit_plan":
        probes[-1][1] = 200
    if variant == "omit_heights":
        probes[2][2] = 300
    drop, knee = 200, 100
    slide = -200 if variant == "twin" else 200
    phases = list(pairwise(guide_points(drop, knee, slide)))
    by_phase = [
        [
            max(piece_margin(a, b, probe, u, v) for a, b in pairwise(points))
            for u, v in phases
        ]
        for probe in probes
    ]
    margins = [max(row) for row in by_phase]
    answer = "".join(
        letter for letter, gap in zip("ABCD", margins, strict=True) if gap >= 0
    )
    return {
        "pipe": points,
        "probes": probes,
        "drop": drop,
        "knee": knee,
        "slide": slide,
        "answer": answer,
        "margins": margins,
        "phase_margins": by_phase,
    }


def geometry() -> Record:
    return {
        "states": {
            name: state(name)
            for name in (
                "base",
                "twin",
                "omit_front",
                "omit_side",
                "omit_plan",
                "omit_heights",
            )
        }
    }


def role_for(variant: str, number: int) -> tuple[int, str]:
    return CONTROL_ROLES.get(number, (number, variant))


def view(number: int) -> View:
    role, _ = role_for("base", number)
    return View(
        number,
        NAMES[role - 1] + (" control" if number in CONTROL_ROLES else ""),
        (0, 0, 13),
        (0, 0, 0),
        50,
    )

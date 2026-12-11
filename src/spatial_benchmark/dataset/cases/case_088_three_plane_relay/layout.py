"""Three signed mirror plane changes across a Cartesian optical relay."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

CASE_ID = "three_plane_relay"
TITLE = "Three-plane folded relay"
QUERY = "which_launch_studs_emit_through_the_three_finite_mirrors"
QUESTION = (
    "Launch a level beam in +X from each stud on the X = 0 rack. "
    "Which beams can reach the marked exit after reflecting in order from mirrors I, II and III? "
    "Each mirror follows the exact grid diagonal shown in its survey. "
    "The survey axes are shared, and mirrors I and III span the test tracks. "
    "Select all that apply. One or more may be correct."
)
OPTIONS = {key: f"Stud {key}" for key in "ABCD"}
CORE = (1, 2, 3, 4, 5, 6, 7)
VIEWS = (*CORE, 8)
K = 0.42
ROLES = {
    1: "Launch rack viewed square-on",
    2: "Mirror I XY survey",
    3: "Mirror II YZ survey",
    4: "Mirror II finite crossbar span",
    5: "Mirror III XZ survey",
    6: "Final exit profile",
    7: "Installed exit's axial survey",
    8: "Underside of the older spare",
}
CONTROLS = {
    "21": "stud",
    "32": "first",
    "43": "second",
    "54": "span",
    "65": "third",
    "76": "exit",
    "87": "twin",
}


def margin(w: Record, idx: int) -> float:
    yl, zl = w["launch"][idx]
    first, second, third = w["mirrors"]
    xp = first + yl
    yp = second + zl
    zp = third - xp
    short, long = w["middle_span"]
    y0, y1, z0, z1 = w["exit"]
    return min(
        xp,
        yp - yl,
        zp - zl,
        xp - short,
        long - xp,
        yp - y0,
        y1 - yp,
        zp - z0,
        z1 - zp,
        xp - w["exit_x"],
    )


def answer(w: Record) -> str:
    return "".join(k for i, k in enumerate("ABCD") if margin(w, i) > 0)


def geometry() -> Record:
    base = {
        "launch": [[-0.6, 0.50], [0.2, 0.5], [0.61, 0.90], [-0.15, 0.91]],
        "mirrors": [2, 4, 8],
        "middle_span": [1.20, 2.35],
        "exit": [4.05, 5.25, 5.10, 6.45],
        "exit_x": 2.02,
    }
    worlds = {
        "base": base,
        "twin": base | {"exit_x": 1.15},
        "stud": base
        | {"launch": [base["launch"][1], base["launch"][0], *base["launch"][2:]]},
        "first": base | {"mirrors": [2.4, 4, 8]},
        "second": base | {"mirrors": [2, 4.85, 8]},
        "span": base | {"middle_span": [1.2, 2.88]},
        "third": base | {"mirrors": [2, 4, 8.83]},
        "exit": base | {"exit": [4.70, 5.25, 5.10, 6.45]},
    }
    return {"worlds": worlds, "core": list(CORE), "controls": CONTROLS}


def view(index: int) -> View:
    return View(
        index,
        ROLES[index] if index < 10 else f"Alternate relay photo {index}",
        (1, 0, 15),
        (1, 0, 0),
        55,
        f"{index:02}",
    )

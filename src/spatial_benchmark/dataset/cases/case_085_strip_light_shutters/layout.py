"""An extended source, one calibration vane and two shadow shutters."""

from fractions import Fraction as Q
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

CASE_ID = "strip_light_shutters"
TITLE = "Offset shutters and the strip light"
QUERY = "which_marker_centers_receive_no_direct_light"
QUESTION = (
    "The lamp shines along the whole slit. The first test used one shutter. "
    "With both operating shutters in their marked positions, which marker centers "
    "receive no direct light from the slit? Select all that apply. One or more may be correct."
)
OPTIONS = {k: f"Marker {k}" for k in "ABCD"}
CORE = (1, 2, 3, 4, 5)
VIEWS = (*CORE, 6)
K = 0.62
CONTROLS = {
    "21": "reposition_calibrator",
    "32": "twin",
    "43": "narrow",
    "54": "wide",
    "65": "move_marker",
}
ROLES = {
    1: "Calibration shutter setup",
    2: "Single-vane wall exposure",
    3: "Turquoise operating shutter",
    4: "Rust operating shutter",
    5: "Registered detector chart",
    6: "Earlier spare shutter tray",
}


def cover_score(world: Record, marker: int) -> Q:
    x, y = (Q(str(n)) for n in world["markers"][marker])
    left, right = (Q(str(n)) for n in world["source"])
    a, b = [
        tuple(
            (Q(str(edge)) * x - Q(str(plane)) * y) / (x - Q(str(plane)))
            for edge in ends
        )
        for plane, ends in world["shutters"]
    ]
    return max(
        min(left - a[0], a[1] - right),
        min(left - b[0], b[1] - right),
        min(
            left - min(a[0], b[0]),
            max(a[1], b[1]) - right,
            min(a[1], b[1]) - max(a[0], b[0]),
        ),
    )


def answer(world: Record) -> str:
    return "".join(key for i, key in enumerate("ABCD") if cover_score(world, i) > 0)


def geometry() -> Record:
    base = {
        "source": [-1, 1.5],
        "calibration": [2, [-1.6, 1.2]],
        "wall": 5,
        "shutters": [[2.5, [-0.8, 0.10]], [4, [-0.07, 0.70]]],
        "markers": [[6, 0], [6, 0.6], [5, -0.4], [4.7, 0.32]],
    }
    worlds = {
        "base": base,
        "twin": base | {"source": [-1.70, 1.80]},
        "reposition_calibrator": base
        | {
            "source": [-0.60, 0.78],
            "calibration": [
                1.345029239766082,
                [-1.1111111111111112, 0.7719298245614035],
            ],
        },
        "narrow": base | {"shutters": [[2.5, [-0.30, 0.24]], base["shutters"][1]]},
        "wide": base | {"shutters": [base["shutters"][0], [4, [-0.1, 1.0]]]},
        "move_marker": base | {"markers": [[6, 0.9], *base["markers"][1:]]},
    }
    return {"worlds": worlds, "core": list(CORE), "controls": CONTROLS}


def view(index: int) -> View:
    return View(
        index,
        ROLES[index] if index < 10 else f"Control fixture {index}",
        (4, 0, 14),
        (4, 0, 0),
        55,
        f"{index:02}",
    )

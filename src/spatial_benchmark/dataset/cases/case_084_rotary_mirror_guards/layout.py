"""A fixed-axis mirror and two independently keyed guard stages."""

from fractions import Fraction as Q
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

CASE_ID = "rotary_mirror_guards"
TITLE = "Rotary mirror bench"
QUERY = "which_mirror_stops_clear_both_opaque_guards"
QUESTION = (
    "Turn the mirror from its pictured home mark to each lettered stop, in separate trials. "
    "The emitter stays fixed. At which stops can the central reflected ray pass through "
    "both installed guards? Select all that apply. One or more may be correct."
)
OPTIONS = {k: f"Stop {k}" for k in "ABCD"}
CORE = (1, 2, 3, 4)
VIEWS = (*CORE, 5)
K = 0.52
KEYS = {
    1: "Mirror and witness card",
    2: "Fixed-axis four-detent plate",
    3: "Near installed guard",
    4: "Far installed guard",
    5: "Spare guard and clamps",
}
GUARDS = [[[-2.6, -1.5], [0.55, 2.65]], [[-5.2, -3.4], [3.4, 5.2]]]
STOPS = [-0.25, -0.125, 0.125, 0.25]
CONTROLS = {"21": "beam", "32": "index", "43": "near", "54": "twin"}
DIFFERENT_STOPS = [-0.25, -0.22, 0.125, 0.25]


def angle(baseline: Q, slope: Q) -> Q:
    turn = 2 * slope / (1 - slope * slope)
    return (baseline + turn) / (1 - baseline * turn)


def answer(world: Record) -> str:
    return "".join(
        key
        for key, t in zip("ABCD", world["stops"], strict=True)
        if all(
            any(
                Q(str(lo))
                < x * angle(Q(str(world["baseline"])), Q(str(t)))
                < Q(str(hi))
                for lo, hi in slots
            )
            for x, slots in zip((4, 8), world["guards"], strict=True)
        )
    )


def geometry() -> Record:
    worlds = {
        "base": {"baseline": 0, "stops": STOPS, "guards": GUARDS},
        "twin": {
            "baseline": 0,
            "stops": STOPS,
            "guards": [GUARDS[0], [GUARDS[1][0], [1.5, 5.2]]],
        },
        "beam": {"baseline": 0.18, "stops": STOPS, "guards": GUARDS},
        "index": {"baseline": 0, "stops": DIFFERENT_STOPS, "guards": GUARDS},
        "near": {
            "baseline": 0,
            "stops": STOPS,
            "guards": [[GUARDS[0][0], [0.55, 1.7]], GUARDS[1]],
        },
    }
    return {"worlds": worlds, "core": list(CORE), "controls": CONTROLS}


def view(index: int) -> View:
    return View(
        index,
        KEYS[index] if index < 10 else f"Control fixture {index}",
        (3, 0, 15),
        (3, 0, 0),
        55,
        f"{index:02}",
    )

"""A finite optical rig with two oppositely translating apertures."""

from fractions import Fraction as Q
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

CASE_ID = "oblique_timed_shutters"
TITLE = "Oblique beams through moving shutters"
QUERY = "which_diverging_rays_pass_both_shutters_before_the_stop"
QUESTION = (
    "The two shutters move steadily from the pictured START through the pictured LATER position to a common stop. "
    "Before that stop, which marked centers lie on an unblocked straight ray from the red lamp at some time? "
    "Select all that apply. One or more may be correct."
)
OPTIONS = {k: f"Center {k}" for k in "ABCD"}
CORE = (1, 2, 3, 4)
VIEWS = (*CORE, 5)
K = 0.55
CONTROLS = {"21": "target", "32": "start", "43": "later", "54": "twin"}
ROLES = {
    1: "Fixed optical bench axis and receivers",
    2: "START across both linked slides",
    3: "LATER at the common witness instant",
    4: "Travel stop close-up",
    5: "Other bench during inspection",
}


def score(w: Record, i: int) -> Q:
    target = Q(str(w["targets"][i]))
    va, vb = [Q(str(x)) for x in w["speed"]]
    initial = Q(str(w["initial"]))
    stop = (Q(str(w["stop"])) - initial) / va
    p, q = target / 3, 2 * target / 3
    have_a = (p + Q(".5") - initial) / va, (p + Q("1.4") - initial) / va
    have_b = (q - Q("2.3")) / vb, (q - Q("4.76")) / vb
    return min(have_a[1], have_b[1], stop) - max(have_a[0], have_b[0], Q(0))


def answer(w: Record) -> str:
    return "".join(k for i, k in enumerate("ABCD") if score(w, i) > 0)


def geometry() -> Record:
    base = {
        "targets": [0.55, 1.65, 2.1, 3.7],
        "speed": [1, -1],
        "initial": 0,
        "stop": 1.45,
    }
    worlds = {
        "base": base,
        "twin": base | {"stop": 2.03},
        "target": base | {"targets": [1.9, *base["targets"][1:]]},
        "start": base | {"initial": 0.65, "speed": [0.35, -1]},
        "later": base | {"speed": [0.60, -1]},
    }
    return {"worlds": worlds, "core": list(CORE), "controls": CONTROLS}


def view(index: int) -> View:
    return View(
        index,
        ROLES[index] if index < 10 else f"Alternate scene {index}",
        (3, 1, 15),
        (3, 1, 0),
        55,
        f"{index:02}",
    )

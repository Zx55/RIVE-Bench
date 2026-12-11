"""Two transparent stripe carriers observed on one registered floor."""

from fractions import Fraction as Q
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

CASE_ID = "anamorphic_facade"
TITLE = "Projected stripe seam"
QUERY = "which_eye_station_minimizes_apparent_stripe_seam"
QUESTION = (
    "At stripe height, from which marker do the two tagged yellow stripe ends "
    "appear closest together? The panels are transparent. Choose one."
)
OPTIONS = {key: f"Marker {key}" for key in "ABCD"}
CORE = (1, 2, 3, 4)
VIEWS = (*CORE, 5)
K = 0.67
CONTROLS = {"21": "depth", "32": "near", "43": "twin", "54": "eye"}
ROLES = {
    1: "Two carrier rails before fitting",
    2: "Teal transparent carrier",
    3: "Rust transparent carrier",
    4: "Eye-station strip",
    5: "Spare display sign",
}


def gaps(w: Record) -> list[Q]:
    depths = [Q(str(v)) for v in w["depths"]]
    ends = [Q(str(v)) for v in w["ends"]]
    result = []
    for value in w["eyes"]:
        eye = Q(str(value))
        left, right = [(y - eye) / x for y, x in zip(ends, depths, strict=True)]
        result.append(abs(left - right) / (1 + left * right))
    return result


def answer(w: Record) -> str:
    return "ABCD"[min(enumerate(gaps(w)), key=lambda p: p[1])[0]]


def geometry() -> Record:
    base = {"depths": [2, 5], "ends": [1.3, 1.75], "eyes": [-1, 0, 1, 2]}
    worlds = {
        "base": base,
        "twin": base | {"ends": [1.3, 3.25]},
        "depth": base | {"depths": [3.6, 5]},
        "near": base | {"ends": [0.7, 1.75]},
        "eye": base | {"eyes": [-1, 0, 2, 1]},
    }
    return {"worlds": worlds, "core": list(CORE), "controls": CONTROLS}


def view(index: int) -> View:
    return View(
        index,
        ROLES[index] if index < 10 else f"Alternate fixture {index}",
        (2, 0, 14),
        (2, 0, 0),
        55,
        f"{index:02}",
    )

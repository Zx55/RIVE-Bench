"""A finite specular echo path, a real absorber, and registered listening posts."""

from fractions import Fraction as Q
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

CASE_ID = "courtyard_echo_baffle"
TITLE = "Courtyard echo baffle"
QUERY = "which_single_reflections_arrive_before_the_striped_reference"
QUESTION = (
    "A clap reflects at equal angles from the polished panel. All listening centers are at clapper height. "
    "Consider only this single reflection. The red-capped baffle blocks any path that strikes it. "
    "Which microphones can receive the reflection earlier "
    "than the striped microphone? Select all that apply. One or more may be correct."
)
OPTIONS = {k: f"Microphone {k}" for k in "ABCD"}
CORE = (1, 2, 3, 4)
VIEWS = (*CORE, 5)
K = 0.64
CONTROLS = {
    "21": "other_clap",
    "32": "twin",
    "43": "other_absorber",
    "54": "other_receivers",
}
ROLES = {
    1: "Clapper and the start of the register",
    2: "Installed polished reflector",
    3: "Installed foam absorber",
    4: "Candidate receiver bay",
    5: "Loft's matte spare panel",
}
ANCHORS = {
    1: ((0, 0), (1, 0), (0, 3)),
    2: ((1, 0), (7, 0), (1, 2)),
    3: ((2, 0), (6, 0), (2, 2)),
    4: ((3, 0), (10, 0), (3, 5)),
    5: ((1, 0), (7, 0), (1, 2)),
}


def margin(w: Record, n: int) -> Q:
    def xy(values: list[float]) -> list[Q]:
        return [Q(str(k)) for k in values]

    x, y = xy(w["clap"])
    xx, yy = xy(w["receivers"][n])
    xr, yr = xy(w["receivers"][4])
    first, last = xy(w["panel"])
    screen, lo, hi = xy(w["absorber"])
    hit = (x * yy + xx * y) / (yy + y)
    outgoing = -y + (yy + y) * (screen - x) / (xx - x)
    ref = (xr - x) ** 2 + (yr + y) ** 2
    path = (xx - x) ** 2 + (yy + y) ** 2
    return min(
        hit - first, last - hit, max(lo - outgoing, outgoing - hi), (ref - path) / 10
    )


def answer(w: Record) -> str:
    return "".join(k for i, k in enumerate("ABCD") if margin(w, i) > 0)


def geometry() -> Record:
    base = {
        "clap": [1, 1],
        "panel": [2, 6],
        "absorber": [4, 0.65, 1.10],
        "receivers": [[4, 3], [5, 1], [6, 2], [8, 5.5], [9, 3]],
    }
    worlds = {
        "base": base,
        "twin": base | {"panel": [1.32, 6]},
        "other_clap": base | {"clap": [2, 1]},
        "other_absorber": base | {"absorber": [4, 1.25, 1.65]},
        "other_receivers": base
        | {"receivers": [[4, 1.5], [5, 1], [6, 2], [8, 5.5], [9, 3]]},
    }
    return {"worlds": worlds, "core": list(CORE), "controls": CONTROLS}


def view(index: int) -> View:
    return View(
        index,
        ROLES[index] if index < 10 else f"Control shot {index}",
        (4, 2, 15),
        (4, 2, 0),
        55,
        f"{index:02}",
    )

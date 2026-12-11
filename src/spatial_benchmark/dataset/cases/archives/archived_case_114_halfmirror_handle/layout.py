"""A physical half-silvered pane and its two compatible handle mounts."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

CASE_ID = "halfmirror_handle"
CORE = (1, 2, 3)
ROLES = {
    1: "View through the half-silvered panel",
    2: "Reference side of the stamped handle",
    3: "Floor footprints and both mounting sockets",
    4: "Spare brass handle in the service bay",
}
MATS = ((2000, 2000), (8000, 4000), (4500, 3000), (1000, 6000))
OPTIONS = {c: f"Mat {c}" for c in "ABCD"}


def geometry() -> Record:
    worlds = {
        v: {
            "reflected": reflected,
            "pane": 5000,
            "mounts": [2000, 8000],
            "rail": 3000,
            "mats": [list(p) for p in MATS],
        }
        for v, reflected in (("base", True), ("twin", False))
    }
    return {"core": list(CORE), "controls": {}, "worlds": worlds}


def answer(w: Record) -> str:
    x = w["mounts"][0 if w["reflected"] else 1]
    y = w["rail"]
    distances = [(x - u) ** 2 + (y - v) ** 2 for u, v in w["mats"]]
    return "ABCD"[distances.index(min(distances))]


def view(i: int) -> View:
    return View(i, ROLES[i], (0, 0, 1), (1, 0, 1), 30, f"v{i}")

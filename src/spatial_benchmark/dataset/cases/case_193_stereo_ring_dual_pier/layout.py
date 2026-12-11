"""A finite lower doorway and three physically possible ring positions."""

from fractions import Fraction
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

CASE_ID = "stereo_ring_dual_pier"
CORE = (1, 2, 3)
RELEASE = (1, 4, 2, 3)
HELD = (11, 12, 13, 14)
ROLES = {
    1: "Ring and ruled pane from the left pier",
    2: "Ring and ruled pane from the right pier",
    3: "Survey of both pier fixtures, eye positions and doorway faces",
    4: "A separate stored trolley fitting",
    11: "Withheld left pier for the right-only completion",
    12: "Withheld right pier for the right-only completion",
    13: "Withheld doorway survey for the right-only completion",
    14: "Withheld trolley fitting for the right-only completion",
}
OPTIONS = {c: f"Position {c}" for c in "ABCD"}
UNIT = 1000
SCALE_XY = 10.05
PLAN_X = 1.93
PLAN_Y = 0.50
RESOLUTION = 1850, 840
RULER_PIER = ((-3, 1), (-2, 4))


def geometry() -> Record:
    fixed = {
        "high_y": [-2000, 1000],
        "low_y": [-3000, 0, 2100, 4000],
        "glass_x": 4000,
        "portal_x": [2960, 3040],
        "portal_y": [1500, 2470],
        "lens_z": 4400,
        "screen_height": 3030,
    }
    return {
        "worlds": {
            "base": fixed | {"ring": [8000, 1000, 1600]},
            "twin": fixed | {"ring": [6000, 250, 2300]},
            "right": fixed | {"ring": [4400, 1000, 2860]},
        },
        "core": list(CORE),
        "controls": {str(role): "right" for role in HELD},
    }


def answer(world: Record) -> str:
    depth, y, _ = world["ring"]
    lo, hi = world["portal_y"]
    return "".join(
        letter
        for letter, start in zip("ABCD", world["low_y"], strict=True)
        if all(
            lo < start + Fraction(x, depth) * (y - start) < hi
            for x in world["portal_x"]
        )
    )


def view(i: int) -> View:
    return View(i, ROLES[i], (0, 0, 1), (1, 0, 1), 18, f"v{i}")


def held_image(role: int) -> Path:
    return Path("private") / f"base-v{role + 10}.png"

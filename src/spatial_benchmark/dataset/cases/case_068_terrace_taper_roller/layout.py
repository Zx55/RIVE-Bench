"""Fixed physical camera roles and all audited frustum configurations."""

from dataclasses import dataclass
from functools import cache

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

from .geometry import CORE, audit

CASE_ID = "terrace_taper_roller"
TITLE = "Terrace taper roller"
QUERY = "no_slip_cone_first_material_return"
STATES = {"base": "base", "twin": "4"}
ADDITIONAL_STATES = ("1", "2", "3", "5")
EXTRA = {100 + 10 * int(s) + i: (i, s) for s in ADDITIONAL_STATES for i in CORE}
WIDTH = 1600
P3 = tuple[float, float, float]


@dataclass(frozen=True)
class Frame:
    center: P3
    width: float
    height: int
    lens: str
    observe_below: bool = False


FRAMES = {
    1: Frame((0, 0, 0.0), 3.37, 1110, "Small brass rim at the axial gauge"),
    2: Frame((0, 0, 0.0), 3.82, 1350, "Large rim at the axial gauge"),
    3: Frame((0.78, -0.22, 0), 2.59, 875, "Shoulder to shoulder on the bare axle"),
    4: Frame(
        (0.17, 0, 0), 2.81, 1036, "Actual seam through the flush start window", True
    ),
    5: Frame((-2.02, 0.025, 0), 6.29, 1140, "Terrace patch survey"),
}


@cache
def geometry() -> Record:
    return {
        "worlds": audit(),
        "launch_toe": [0, 0, 0],
        "shape": "axially circular right frustum with actual painted material generator",
    }


def which(variant: str, i: int) -> tuple[int, str]:
    return (i, STATES[variant]) if i in CORE else EXTRA[i]


def view(i: int) -> View:
    r, _ = which("base", i)
    f = FRAMES[r]
    x, y, z = f.center
    name = f.lens if r == i else f"Control {i} {f.lens}"
    return View(i, name, (x, y, z + (-17 if f.observe_below else 17)), (x, y, z), 51)

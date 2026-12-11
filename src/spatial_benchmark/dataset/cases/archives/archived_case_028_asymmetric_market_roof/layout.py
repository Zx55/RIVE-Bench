"""Metre coordinates for the shelter and the four stationary rack tests."""

from dataclasses import dataclass, replace

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View


@dataclass(frozen=True)
class Plane:
    intercept: float
    slope: float

    def at(self, x: float) -> float:
        return self.intercept + self.slope * x


@dataclass(frozen=True)
class Rack:
    name: str
    left: float
    right: float
    height: float

    @property
    def center(self) -> float:
        return (self.left + self.right) / 2

    def at(self, center: float) -> "Rack":
        distance = center - self.center
        return replace(self, left=self.left + distance, right=self.right + distance)


SPAN = 4.8
ROOF_BACK = 3.3
LEFT = Plane(1.68, 0.58)
RIGHT = Plane(3.10, -0.255)
RACKS = (
    Rack("Burgundy", 0.19, 0.59, 2.000),
    Rack("Amber", 1.55, 1.90, 2.320),
    Rack("Blue", 1.97, 3.50, 2.391),
    Rack("Green", 3.65, 4.18, 2.230),
)
EXTERIOR_CENTERS = {"Blue": 0.91, "Green": 2.10, "Burgundy": 2.94, "Amber": 3.95}
VIEWS = ("roof_section", "rack_heights", "floor_plan", "facade", "oracle")
STATES = ("base", "without_roof", "without_heights", "without_floor")

CASE_ID = "asymmetric_market_roof"
QUERY = "which_marked_rack_clears_both_roof_slopes"
TITLE = "Asymmetric market shelter"
QUESTION = (
    "Which rack fits in its matching floor outline with its entire top below the roof? "
    "The two flat roof slopes run the length of the shelter. The photos are "
    "orthographic. The floor-outline view looks straight down. The other views are level and square-on."
)
OPTIONS = {"A": "Burgundy rack", "B": "Amber rack", "C": "Blue rack", "D": "Green rack"}
LABELS = {
    "base": "B",
    "without_roof": "A",
    "without_heights": "D",
    "without_floor": "A",
}
CAPTURE_WORLDS = {"base": "base", "twin": "without_roof"}


def layout(world: str) -> tuple[Plane, Plane, tuple[Rack, ...], tuple[Rack, ...]]:
    a, b, c, d = RACKS
    if world == "without_roof":
        return Plane(2.12, 0.02), Plane(2.84, -0.255), RACKS, RACKS
    if world == "without_heights":
        changed = (a, replace(b, height=2.71), c, replace(d, height=1.83))
        return LEFT, RIGHT, changed, changed
    if world == "without_floor":
        return LEFT, RIGHT, RACKS, (a.at(b.center), b.at(a.center), c, d)
    return LEFT, RIGHT, RACKS, RACKS


def ridge(left: Plane, right: Plane) -> float:
    return (right.intercept - left.intercept) / (left.slope - right.slope)


def geometry() -> Record:
    worlds = {}
    for state in STATES:
        left, right, standing, marked = layout(state)
        installed = {}
        for letter, rack in zip(OPTIONS, marked, strict=True):
            installed[letter] = {
                "x": [round(rack.left * 1000), round(rack.right * 1000)],
                "height": round(rack.height * 1000),
            }
        worlds[state] = {
            "left": [round(left.intercept * 1000), round(left.slope * 1000)],
            "right": [round(right.intercept * 1000), round(right.slope * 1000)],
            "racks": installed,
            "answer": LABELS[state],
        }
    return {
        "worlds": worlds,
        "width": 4800,
        "feet_y": [1170, 1910],
        "front_roof_y": 40,
        "post_near_y": 88,
        "ridge_y": round(ROOF_BACK * 1000),
    }


def view(view_id: int, role: str) -> View:
    cameras = {
        "roof_section": ((2.4, -0.40, 1.53), (2.4, 0.30, 1.53), 35),
        "rack_heights": ((2.4, -5.13, 1.42), (2.4, -0.82, 1.42), 35),
        "floor_plan": ((2.4, 1.58, 1.52), (2.4, 1.58, 0.0), 35),
        "facade": ((2.4, -0.92, 2.03), (2.4, -0.71, 2.03), 35),
        "oracle": ((2.4, -0.52, 1.45), (2.4, 0.58, 1.45), 35),
    }
    return View(view_id, role, *cameras[role], role)

"""Metric fixture, tank levels, and fixed camera roles for all build stages."""

from pathlib import Path

from spatial_benchmark.dataset.artifacts import read_json
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View


SIZE = (1152, 768)
LETTERS = "ABCD"
COLORS = dict(zip(LETTERS, ("Red", "Green", "Blue", "Yellow"), strict=True))
ORIGINALS = (1, 2, 3)
CAPTURES = {view: ("base", view) for view in ORIGINALS} | {
    3 * omitted + view: (f"omit_{omitted}", view)
    for omitted in ORIGINALS
    for view in ORIGINALS
}
VIEW_NAMES = {
    1: "Clear tank faces",
    2: "Seated connector run",
    3: "Opaque receiver face",
}
# The long front-on elevations share a vertical axis. A separate wide crop shows the low hose.
FRAME = {
    1: (0.373333, 1.165, 1.920, 716),
    2: (0.907895, 0.327632, 3.031579, 285),
    3: (2.0, 1.1742, 1.8432, 768),
}
PORT_X_BY_HEIGHT = {745: 1.96, 1070: 2.088, 1275: 1.938, 1445: 2.083}


def geometry() -> Record:
    data = read_json(Path(__file__).with_name("geometry.json"))
    worlds = data.pop("worlds")
    return data | {"states": {"base": worlds, "twin": {"base": worlds["omit_2"]}}}


def camera(view_id: int) -> View:
    intervention, original = CAPTURES[view_id]
    x, z, _, _ = FRAME[original]
    name = f"{VIEW_NAMES[original]} · {intervention}"
    return View(view_id, name, (x, -5.0, z), (x, 0.0, z), 70.0)


def score(state: Record, radius: int) -> str:
    surface = state["receiver_height_mm"]
    centers = state["port_elevations"]
    feasible = [letter for letter in LETTERS if centers[letter] + radius < surface]
    if not feasible:
        raise ValueError("The receiver has no fully submerged outlet.")
    return max(feasible, key=centers.__getitem__)


def fills_ok(layout: Record, state: Record) -> bool:
    z = {name: state[f"{name}_height"] for name in ("triangle", "ring")}
    z["receiver"] = state["receiver_height_mm"]
    return (
        z["receiver"] == z[state["link"]]
        and all(
            layout["vessel_inner_floor_z_mm"][name]
            < height
            < layout["vessel_max_water_z_mm"][name]
            for name, height in z.items()
        )
        and layout["connector_highest_elevation"] < min(z.values())
    )

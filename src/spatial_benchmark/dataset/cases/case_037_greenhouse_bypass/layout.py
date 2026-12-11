"""Metric pipe geometry in millimetres with explicit crossing and service states."""

from spatial_benchmark.dataset.authoring.spec import Record

AXIS = 620
OVER = 1020
RADIUS = 38
CROSSINGS = ("C1", "C2", "C3", "C4")


def geometry() -> Record:
    """Return the physical layout and the direct-render and omission states."""
    return {
        "axis_mm": AXIS,
        "over_mm": OVER,
        "radius_mm": RADIUS,
        "rise_outer_mm": 790,
        "rise_inner_mm": 480,
        "runs": {
            "H": [[0, 0], [8150, 0]],
            "P": [[800, 0], [800, -1700], [3850, -1700]],
            "B": [[3850, -1700], [3850, 2050]],
            "M": [[6800, -1750], [6800, 5750]],
            "Q": [[4550, 4150], [12450, 4150]],
            "G": [[10350, 2900], [10350, 6150]],
        },
        "crossings": {
            "C1": {"center": [6800, 0], "lower": "H", "lateral": "M"},
            "C2": {"center": [3850, 0], "lower": "H", "lateral": "B"},
            "C3": {"center": [6800, 4150], "lower": "Q", "lateral": "M"},
            "C4": {"center": [10350, 4150], "lower": "Q", "lateral": "G"},
        },
        "tee": [800, 0],
        "spool_x": [1200, 1880],
        "spools": {"H": 0, "P": -1700},
        "terminals": {
            "IN": ["H", [0, 0]],
            "MINT": ["H", [8150, 0]],
            "BASIL": ["B", [3850, 2050]],
            "CHIVES": ["Q", [12450, 4150]],
            "SAGE": ["G", [10350, 6150]],
        },
        "caps": {
            "mint_transfer_south_cap": [6800, -1750],
            "mint_transfer_north_cap": [6800, 5750],
            "chives_west_cap": [4550, 4150],
            "sage_south_cap": [10350, 2900],
        },
        "plates": {
            "17": ["P", [2770, -1700]],
            "29": ["H", [2360, 0]],
            "34": ["H", [5300, 0]],
            "52": ["M", [6800, 2250]],
            "61": ["Q", [8280, 4150]],
        },
        "states": {
            "base": {"service": "P", "joins": [True, False, True, False]},
            "twin": {"service": "H", "joins": [True, False, True, False]},
            "omit2": {"service": "P", "joins": [False, False, True, False]},
            "omit3": {"service": "P", "joins": [True, True, True, False]},
            "omit4": {"service": "P", "joins": [True, False, False, False]},
            "omit5": {"service": "P", "joins": [True, False, True, True]},
        },
    }


def retained_paths(layout: Record, variant: str) -> dict[str, list[str]]:
    """Return one route to each node in the inlet component after the spool is removed."""
    state = layout["states"][variant]
    nodes = {
        "IN": ["tee"],
        "tee": ["H" if state["service"] == "P" else "B"],
        "H": ["MINT"],
    }
    for feature, joined in zip(
        layout["crossings"].values(), state["joins"], strict=True
    ):
        if joined:
            lower, lateral = feature["lower"], feature["lateral"]
            nodes.setdefault(lower, []).append(lateral)
    undirected: dict[str, set[str]] = {}
    for source, incident in nodes.items():
        for target in incident:
            undirected.setdefault(source, set()).add(target)
            undirected.setdefault(target, set()).add(source)
    reached: dict[str, list[str]] = {"IN": []}
    frontier = ["IN"]
    while frontier:
        target = frontier.pop()
        for neighbor in sorted(undirected[target] - reached.keys()):
            reached[neighbor] = [*reached[target], neighbor]
            frontier.append(neighbor)
    return reached


OUTLETS = {"A": "B", "B": "Q", "C": "G", "D": "MINT"}


def verdict(layout: Record, variant: str) -> str:
    reached = retained_paths(layout, variant)
    return "".join(letter for letter, node in OUTLETS.items() if node in reached)

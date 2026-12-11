"""Bind the six surveyed wet connections and the fixed pedestrian routes."""

from math import dist
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record

from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import create_recipe
from spatial_benchmark.dataset.cases.case_097_retention_walk.layout import (
    CONTROLS,
    QUERY,
)


def decode_topology(_plates: list[Record], visual: Record) -> dict[str, int]:
    reservoir = visual["1"]
    wet_palette = [reservoir["marker_colors"][f"basin{i}"] for i in range(5)]
    walk = visual["4"]
    points = [walk["markers"][f"junction{i}"][0] for i in range(7)]
    read = {}
    for gate in range(1, 7):
        for index, side in enumerate(("from", "to")):
            color = reservoir["marker_colors"][f"gate{gate}_end{index}"]
            read[f"gate{gate}_{side}"] = wet_palette.index(color)
    for edge in range(7):
        for index, side in enumerate(("from", "to")):
            center = walk["markers"][f"walk{edge}_end{index}"][0]
            ranked = sorted((dist(center, point), j) for j, point in enumerate(points))
            if ranked[1][0] - ranked[0][0] <= 12:
                raise ValueError("A rendered walkway endpoint is not uniquely indexed.")
            read[f"walk{edge}_{side}"] = ranked[0][1]
        read[f"walk{edge}_basin"] = wet_palette.index(
            walk["marker_colors"][f"walk{edge}"]
        )
    return read


RECIPE = create_recipe(
    prefix="retention_walk",
    query=QUERY,
    read_count=5,
    lean=Path(__file__).resolve().parents[1] / "lean",
    multiple=True,
    controls=CONTROLS,
    categorical=decode_topology,
)

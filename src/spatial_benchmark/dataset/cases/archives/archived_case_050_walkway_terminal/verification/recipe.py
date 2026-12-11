"""Read the two matched collars and destination assignments."""

from math import dist
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    PAINT,
    create_recipe,
)

from spatial_benchmark.dataset.cases.archives.archived_case_050_walkway_terminal.layout import (
    CONTROLS,
    QUERY,
)


def route(_plates: list[Record], visual: Record) -> dict[str, int]:
    a, b = (visual[str(i)] for i in (1, 2))
    starts = [tuple(a["marker_colors"][f"start{i}"]) for i in range(2)]
    chosen = starts.index(PAINT[0])
    gates = [b["marker_colors"][f"ring{i}"] for i in range(2)]
    collars = [a["marker_colors"][f"ring{i}"] for i in range(2)]
    destinations = {}
    for gate in range(2):
        port = gates.index(collars[gate])
        node = b["markers"][f"end{port}"][0]
        ranked = sorted((dist(node, b["markers"][f"label{i}"][0]), i) for i in range(4))
        if ranked[1][0] - ranked[0][0] <= 15:
            raise ValueError("A walkway trail does not reach a unique terminal label.")
        destinations[f"out{gate}"] = ranked[0][1]
    return {"start": chosen, **destinations}


RECIPE = create_recipe(
    prefix="walkway_terminal",
    query=QUERY,
    read_count=2,
    multiple=False,
    lean=Path(__file__).resolve().parents[1] / "lean",
    controls=CONTROLS,
    categorical=route,
)

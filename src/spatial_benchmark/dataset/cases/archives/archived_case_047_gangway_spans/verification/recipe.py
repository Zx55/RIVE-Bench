"""Bind true pin lengths and crossbar ends to the separate geometry verdicts."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    create_recipe,
)

from spatial_benchmark.dataset.cases.archives.archived_case_047_gangway_spans.layout import (
    CONTROLS,
    QUERY,
)

RECIPE = create_recipe(
    prefix="gangway_spans",
    query=QUERY,
    read_count=5,
    lean=Path(__file__).resolve().parents[1] / "lean",
    multiple=True,
    controls=CONTROLS,
)

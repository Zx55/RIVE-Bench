"""Bind directed reachability to the checked stair heights and arrows."""

from dataclasses import replace
from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import scene_recipe
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_142_stacked_archive_crossovers.layout import (
    CONTROLS,
    QUERY,
    audit,
    decode,
)

BASE = scene_recipe(
    prefix=QUERY,
    query=QUERY,
    count=5,
    multiple=True,
    lean=Path(__file__).resolve().parents[1] / "lean",
    controls=CONTROLS,
    decode=decode,
    audit=audit,
)


def verify_exhibit(plan: Record, rendering: Record) -> list[str]:
    checks = BASE.check_geometry(plan, rendering)
    for name, world in plan["worlds"].items():
        for branch, field in (("q", "upper"), ("r", "lower")):
            points = world["marks"]
            z = points[f"{branch}_lip"]["point"][2]
            alternatives = [
                points[f"{branch}_{k}"]["point"][2] for k in ("lower", "upper")
            ]
            gaps = [abs(z - other) for other in alternatives]
            selected = world["witness"][field]
            if gaps[selected] > 0.001 or gaps[1 - selected] < 0.70:
                raise ValueError(
                    f"The actual stepped landing fails to separate both levels in {name}."
                )
    return [
        *checks,
        "Each landing lip is physically level with its selected sill and vertically separated from the other.",
        "The observed arrow directions make the crossover graph directed at both ends.",
    ]


RECIPE = replace(BASE, check_geometry=verify_exhibit)

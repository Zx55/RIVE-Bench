"""RGB measurement and Lean proof registration for this case."""

from dataclasses import replace
from pathlib import Path

from spatial_benchmark.dataset.authoring.room_survey import create_room_recipe
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.verification.lean.terms import theorem

from spatial_benchmark.dataset.cases.case_169_blind_cassette_radiographs.layout import (
    CASE_ID,
    CONTROLS,
)

from .radii import radius_bounds

ROOM = create_room_recipe(
    prefix=CASE_ID,
    query=CASE_ID,
    read_count=5,
    lean=Path(__file__).resolve().parents[1] / "lean",
    multiple=True,
    controls=CONTROLS,
)


def read_source(root: Path, geometry: Record, world: Record) -> Record:
    observations = ROOM.source(root, geometry, world)
    for variant, evidence in observations.items():
        evidence["combined_radius"] = radius_bounds(root, variant, evidence)
    return observations


def proofs(geometry: Record, answers: dict[str, str], evidence: Record) -> list[str]:
    obligations = ROOM.proofs(geometry, answers, evidence)
    for variant in answers:
        name = f"{CASE_ID}_{variant}"
        obligations.append(
            theorem(
                f"{name}_all_options_bound",
                f"physicalOrder.all (admitsRadiusCheck {name}_observed) = true",
            )
        )
    return obligations


RECIPE = replace(ROOM, source=read_source, proofs=proofs)

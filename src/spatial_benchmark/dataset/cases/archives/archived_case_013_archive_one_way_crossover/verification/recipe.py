"""Bind one-way archive crossover to photographed marker cells."""

from dataclasses import replace
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    create_recipe,
    literal_list,
)
from spatial_benchmark.dataset.cases.archives.archived_case_013_archive_one_way_crossover.layout import (
    CASE_ID,
    CONTROLS,
    QUERY,
)
from spatial_benchmark.verification.lean.terms import theorem

_SURVEY = create_recipe(
    prefix=CASE_ID,
    query=QUERY,
    read_count=3,
    multiple=True,
    lean=Path(__file__).resolve().parents[1] / "lean",
    controls=CONTROLS,
)


def proofs(geometry: Record, answers: dict[str, str], evidence: Record) -> list[str]:
    result = _SURVEY.proofs(geometry, answers, evidence)
    situations = (
        ("base", 0, "AC", "ABD"),
        ("twin", 1, "ABCD", "BD"),
        ("base", 2, "ABCD", "ABD"),
    )
    for variant, gate, south, north in situations:
        observed = f"{CASE_ID}_{variant}_observed"
        name = f"{CASE_ID}_{'bidirectional' if gate == 2 else variant}_entry_sets"
        south_bits = literal_list([int(letter in south) for letter in "ABCD"])
        north_bits = literal_list([int(letter in north) for letter in "ABCD"])
        result.append(
            theorem(
                name,
                f"bayVisits {observed} {gate} 0 = {south_bits} ∧ "
                f"bayVisits {observed} {gate} 7 = {north_bits}",
            )
        )
    base = f"{CASE_ID}_base_observed"
    result.append(
        theorem(
            f"{CASE_ID}_bidirectional_shortcut",
            f"verdictsWithGate {base} 2 = [1, 1, 0, 1] ∧ "
            f"verdictsWithGate {base} 2 ≠ verdicts {base}",
        )
    )
    return result


RECIPE = replace(_SURVEY, proofs=proofs)

"""Bind the source measurements, checked state, and four option verdicts."""

from dataclasses import replace
from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import scene_recipe
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.dataset.cases.archives.archived_case_107_cabinet_brace_quarter_turn.layout import (
    CONTROLS,
    decode,
)

from .dimensions import bounds

SCOPE = scene_recipe(
    prefix="cabinet_brace_quarter_turn",
    query="cabinet_brace_quarter_turn",
    count=2,
    multiple=True,
    lean=Path(__file__).resolve().parents[1] / "lean",
    controls=CONTROLS,
    decode=decode,
)


def read_source(root: Path, geometry: Record, world: Record) -> Record:
    observations = SCOPE.source(root, geometry, world)
    for variant, observed in observations.items():
        observed["box_and_brace_bounds"] = bounds(root, variant, observed)
    return observations


def proofs(geometry: Record, answers: dict[str, str], evidence: Record) -> list[str]:
    obligations = SCOPE.proofs(geometry, answers, evidence)
    for variant, answer in answers.items():
        resolved = evidence[variant]["box_and_brace_bounds"]
        for letter, interval in resolved["specimens"].items():
            if letter in answer:
                a, b, cut = interval["a"][1], interval["b"][1], resolved["brace"][0]
                hypothesis = f"0 ≤ a ∧ 0 ≤ b ∧ {cut} ≤ c ∧ a ≤ {a} ∧ b ≤ {b}"
                conclusion = "a*a + b*b < c*c"
                lemma = "clearFromImageBounds"
            else:
                a, b, cut = interval["a"][0], interval["b"][0], resolved["brace"][1]
                hypothesis = f"0 ≤ c ∧ {a} ≤ a ∧ {b} ≤ b ∧ c ≤ {cut}"
                conclusion = "c*c < a*a + b*b"
                lemma = "blockedFromImageBounds"
            statement = f"∀ (a b c : Int), {hypothesis} → {conclusion}"
            constants = (
                ("ahi", "bhi", "clo") if letter in answer else ("alo", "blo", "chi")
            )
            bounds_arguments = " ".join(
                f"({name} := {value})"
                for name, value in zip(constants, (a, b, cut), strict=True)
            )
            tactic = (
                "by\n  intro a b c h\n"
                f"  apply {lemma} (a := a) (b := b) (cut := c) {bounds_arguments}"
                " <;> first | omega | decide"
            )
            obligations.append(
                theorem(
                    f"cabinet_{variant}_source_diagonal_{letter.lower()}",
                    statement,
                    tactic,
                )
            )
    return obligations


RECIPE = replace(SCOPE, source=read_source, proofs=proofs)

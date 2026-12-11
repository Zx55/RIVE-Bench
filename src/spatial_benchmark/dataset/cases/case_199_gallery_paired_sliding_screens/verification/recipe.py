"""Verify joint shutter closure over the measured continuous stroke."""

from dataclasses import replace
from math import ceil, floor
from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import observations, scene_recipe
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_199_gallery_paired_sliding_screens.layout import (
    CONTROLS,
    FIELDS,
    audit,
    decode,
    intervals,
)
from spatial_benchmark.verification.lean.bounded_options import option_certificates
from spatial_benchmark.verification.lean.terms import integer, theorem

CASE_ID = "gallery_paired_sliding_screens"
MARGINS = ("a", "b", "c", "d")
BASE_RECIPE = scene_recipe(
    prefix=CASE_ID,
    query=CASE_ID,
    count=4,
    multiple=True,
    lean=Path(__file__).parents[1] / "lean",
    controls=CONTROLS,
    decode=decode,
    audit=audit,
)


def source(root: Path, geometry: Record, world: Record) -> Record:
    result = {}
    for variant, evidence in observations(root, geometry, world, 4).items():
        decoded = decode(evidence)
        reference = geometry["worlds"][variant]["witness"]
        if decoded["reverse"] != reference["reverse"]:
            raise ValueError("The photographed belt and configured linkage disagree.")
        if any(abs(decoded[name] - reference[name]) > 4 for name in FIELDS):
            raise ValueError(
                "The photographed shutter positions disagree with the installed rails."
            )
        result[variant] = {
            "measurement": {name: {"value": value} for name, value in decoded.items()},
            "visual": evidence,
            "calibration": audit(evidence),
        }
    return result


def metric_claim(name: str, world: dict[str, int], answer: str) -> str:
    fields = ", ".join(integer(world[key]) for key in FIELDS)
    result = ", ".join(str(int(letter in answer)) for letter in "ABCD")
    return theorem(name, f"verdicts [{fields}] = [{result}]")


def proofs(geometry: Record, answers: dict[str, str], evidence: Record) -> list[str]:
    statements = ["open Survey"]
    for variant, answer in answers.items():
        name = f"{CASE_ID}_{variant}"
        world = geometry["worlds"][variant]["witness"]
        actual = {}
        for letter in "ABCD":
            a, b, c, d = intervals(world, letter)
            actual[letter.lower()] = 100 * (min(b, d, 100) - max(a, c, 0))
        allowed = {
            letter.lower(): (floor(1000 * lo) - 1, ceil(1000 * hi) + 1)
            for letter, (lo, hi) in evidence[variant]["calibration"][
                "signed_overlap_interval"
            ].items()
        }
        statements.append(metric_claim(name + "_stroke_world", world, answer))
        statements.extend(option_certificates(name, MARGINS, actual, allowed, answer))
    for label, (world, answer) in CONTROLS.items():
        statements.append(metric_claim(f"{CASE_ID}_control_{label}", world, answer))
    return statements


RECIPE = replace(BASE_RECIPE, source=source, proofs=proofs)

"""Certify every option over the native bounds at both faces of each slab."""

from dataclasses import replace
from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import scene_recipe
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.archives.archived_case_120_service_gallery_door_views.layout import (
    CONTROLS,
    FIELDS,
    MARGIN_FIELDS,
    audit,
    decode,
    exact_face_margins,
)
from spatial_benchmark.verification.lean.bounded_options import option_certificates
from spatial_benchmark.verification.lean.terms import integer, theorem

CASE_ID = "service_gallery_door_views"


def metric_claim(name: str, state: dict[str, int], label: str) -> str:
    world = ", ".join(integer(state[key]) for key in FIELDS)
    expected = ", ".join(str(int(letter in label)) for letter in "ABCD")
    return theorem(name, f"verdicts [{world}] = [{expected}]")


def proofs(geometry: Record, answers: dict[str, str], evidence: Record) -> list[str]:
    chunks = ["open Survey", "set_option maxHeartbeats 0"]
    for variant, label in answers.items():
        name = f"{CASE_ID}_{variant}"
        world = geometry["worlds"][variant]["witness"]
        margins = evidence[variant]["calibration"]["face_intervals_mm"]
        chunks.append(metric_claim(name + "_metric_world", world, label))
        chunks.extend(
            option_certificates(
                name, MARGIN_FIELDS, exact_face_margins(world), margins, label
            )
        )
    for control, (state, label) in CONTROLS.items():
        chunks.append(metric_claim(f"{CASE_ID}_control_{control}", state, label))
    return chunks


RECIPE = replace(
    scene_recipe(
        prefix=CASE_ID,
        query=CASE_ID,
        count=3,
        multiple=True,
        lean=Path(__file__).parents[1] / "lean",
        controls=CONTROLS,
        decode=decode,
        audit=audit,
    ),
    proofs=proofs,
)

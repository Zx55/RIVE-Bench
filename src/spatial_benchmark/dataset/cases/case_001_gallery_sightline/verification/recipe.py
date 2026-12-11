"""Frozen originals, evaluated layout, and gallery-specific Lean statements."""

from __future__ import annotations

from fractions import Fraction
from pathlib import Path
from typing import TYPE_CHECKING

from spatial_benchmark.dataset.artifacts import read_json
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_001_gallery_sightline.case import CASE
from spatial_benchmark.dataset.cases.case_001_gallery_sightline.verification.certify import (
    gallery_source_model,
)
from spatial_benchmark.dataset.cases.case_001_gallery_sightline.verification.measure import (
    measurements,
)
from spatial_benchmark.dataset.packets.originals import VARIANTS, original_images
from spatial_benchmark.verification.lean.terms import boxed, interval, point, theorem

if TYPE_CHECKING:
    from spatial_benchmark.verification.recipes import Recipe

ROOT = Path(__file__).resolve().parents[1]
TILE_UNITS = 1_000
SIGHT_Z = 2_800
FACE_X = 17_982


def scale(value: float) -> int:
    tiles = round(value * TILE_UNITS)
    if abs(tiles - value * TILE_UNITS) > 0.001:
        raise ValueError(f"Unexpected submillimetre authored coordinate {value}.")
    return tiles


def check_geometry(geometry: Record, world: Record) -> list[str]:
    if geometry != world["authored_layout"]:
        raise ValueError("The selected gallery renderer used a different layout.")
    for variant in VARIANTS:
        if world[variant]["answer"] != geometry["variants"][variant]["answer"]:
            raise ValueError(f"The {variant} gallery answer disagrees with its layout.")
    return [
        "Frozen gallery configuration equals the renderer's metric geometry receipt.",
        "The case-specific Lean world checks each ray against every intersecting-height layout box.",
    ]


def source(root: Path, geometry: Record, world: Record) -> Record:
    path = root / "gallery-observations.json"
    observations = read_json(path) if path.is_file() else {}
    originals = original_images(root)
    for variant, observed in observations.items():
        if variant not in VARIANTS:
            raise ValueError(f"Unknown gallery variant {variant}.")
        if observed["hashes"] != {
            str(row["view"]): row["sha256"] for row in originals[variant]
        }:
            raise ValueError(
                f"The {variant} gallery measurements bind different originals."
            )
        if variant == "base":
            measured = measurements(observed)
            scope = observed["survey"]
            hypotheses = gallery_source_model(measured, scope)
            observed["computed_intervals"] = measured
            observed["proof_model"] = hypotheses
    return {"dressed": world["background_props_added"], "observations": observations}


def world_terms(variant: Record, geometry: Record, dressed: bool) -> str:
    state = variant["state"]
    starts = [point([scale(y), 0, SIGHT_Z]) for y in (1, state["blue_pad"], 11, 16)]
    target = point([scale(state["clip_y"]), FACE_X, SIGHT_Z])
    obstacles = []
    for box in variant["boxes"]:
        lo, hi = box["lo"], box["hi"]
        if lo[2] <= 2.8 <= hi[2] and lo[0] < 18 and hi[0] > 0:
            spans = [[scale(lo[axis]), scale(hi[axis])] for axis in (1, 0, 2)]
            obstacles.append(boxed(spans))
    if dressed:
        for prop in geometry["background_exhibit_props"]:
            c, size = prop["center"], prop["size"]
            # Exact on the declared coordinate lattice. Conservative dressing bounds
            # cover the edge strips, handles, and bevels added by the Blender fixture.
            spans = []
            for axis in (1, 0, 2):
                center = Fraction(str(c[axis])) * 2
                half = Fraction(str(size[axis])) + Fraction(".020")
                spans.append(
                    [round((center - half) * 1000), round((center + half) * 1000)]
                )
            obstacles.append(boxed(spans))
    return "⟨" + ", ".join([*starts, target, "[" + ", ".join(obstacles) + "]"]) + "⟩"


def opening_term(window: list[list[int]]) -> str:
    return "⟨" + ", ".join(interval(span) for span in window) + "⟩"


def source_terms(variant: str, measured: Record) -> list[str]:
    if "proof_model" not in measured:
        return []
    measured = measured["proof_model"]
    prefix = f"gallery_{variant}"
    closure = measured["closure"]
    registration = (
        "⟨"
        + ", ".join(
            interval(closure[name]) for name in ("p0", "west", "north", "east", "rear")
        )
        + "⟩"
    )
    parts = [
        f"def {prefix}_registration : Registration := {registration}",
        theorem(
            f"{prefix}_registration_compatible",
            f"({prefix}_registration.total).Contains {closure['world_row']}",
            "by unfold Interval.Contains; decide",
        ),
        theorem(
            f"{prefix}_registration_chain",
            f"∀ p w n e t : Int, ({prefix}_registration.origin).Contains p → "
            f"({prefix}_registration.west).Contains w → ({prefix}_registration.north).Contains n → "
            f"({prefix}_registration.east).Contains e → ({prefix}_registration.rear).Contains t → "
            f"({prefix}_registration.total).Contains (p + w + n + e + t)",
            "by intro p w n e t hp hw hn he ht; exact registeredSum hp hw hn he ht",
        ),
        theorem(
            f"{prefix}_registration_excludes_alias",
            f"∀ y : Int, ({prefix}_registration.total).Contains y → "
            f"({interval(closure['alias'])} : Interval).Contains y → False",
            "by intro y registered alias; exact rejectAlias registered alias (by decide)",
        ),
    ]
    obs = measured["options"]
    for label, option in obs.items():
        name = f"{prefix}_option_{label.lower()}"
        eye_box = f"{name}_eye"
        target_box = f"{name}_target"
        parts.extend(
            (
                f"def {eye_box} : PointBox := {boxed(option['eye'])}",
                f"def {target_box} : PointBox := {boxed(option['target'])}",
            )
        )
        if option["verdict"]:
            sections = f"{name}_sections"
            value = ", ".join(opening_term(section) for section in option["sections"])
            parts.append(f"def {sections} : List Opening := [{value}]")
            parts.append(
                theorem(
                    name,
                    f"∀ eye target : Point, {eye_box}.Contains eye → {target_box}.Contains target → "
                    f"SurveyedPath {sections} eye target",
                    "by intro eye target he ht; exact pathFromSurvey he ht (by decide) (by decide)",
                )
            )
        else:
            wall = opening_term(option["wall"])
            depth = operator_depth(option)
            parts.append(
                theorem(
                    name,
                    f"∀ eye target : Point, {eye_box}.Contains eye → {target_box}.Contains target → "
                    f"FollowsRegion ({wall} : Opening) eye target",
                    "by intro eye target he ht; exact clearFromCorners he ht (by decide)",
                )
            )
            parts.append(
                theorem(
                    f"{name}_pier_depth",
                    f"({wall} : Opening).depth.Contains {depth}",
                    "by unfold Interval.Contains; decide",
                )
            )
    source_statement = " ∧ ".join(
        f"(∀ eye target : Point, {prefix}_option_{label.lower()}_eye.Contains eye → "
        f"{prefix}_option_{label.lower()}_target.Contains target → "
        + (
            f"SurveyedPath {prefix}_option_{label.lower()}_sections eye target)"
            if opt["verdict"]
            else f"FollowsRegion ({opening_term(opt['wall'])} : Opening) eye target)"
        )
        for label, opt in obs.items()
    )
    refs = ", ".join(f"{prefix}_option_{label.lower()}" for label in obs)
    source_suffix = "source" if measured["ready"] else "source_horizontal"
    parts.append(theorem(f"{prefix}_{source_suffix}", source_statement, f"⟨{refs}⟩"))
    return parts


def operator_depth(option: Record) -> int:
    low, high = option["wall"][0]
    return (low + high) // 2


def proofs(geometry: Record, answers: dict[str, str], observed: Record) -> list[str]:
    lines = ["open GallerySightline", "set_option maxHeartbeats 5000000"]
    for variant, archived in answers.items():
        if variant not in VARIANTS:
            raise ValueError(f"Unexpected gallery variant {variant}.")
        prefix = f"gallery_{variant}"
        world = f"{prefix}_world"
        term = world_terms(geometry["variants"][variant], geometry, observed["dressed"])
        lines.append(f"def {world} : World := {term}")
        claims = []
        for letter in CASE.options:
            predicate = f"option{letter} {world}"
            claim = predicate if letter in archived else f"¬ {predicate}"
            claims.append(f"({claim})")
            lines.append(theorem(f"{prefix}_world_option_{letter.lower()}", claim))
        lines.append(theorem(f"{prefix}_gt", " ∧ ".join(claims)))
        if variant in observed["observations"]:
            lines.extend(source_terms(variant, observed["observations"][variant]))
    return lines


def option_contract(
    options: dict[str, str], answers: dict[str, str], observed: Record
) -> list[str]:
    if options != CASE.options:
        raise ValueError("The options differ from the certified marker positions.")
    return []


def recipe() -> Recipe:
    from spatial_benchmark.verification.recipes import Recipe

    return Recipe(
        CASE.query,
        "gallery",
        source,
        proofs,
        check_geometry,
        option_proofs=option_contract,
        lean_sources=ROOT / "lean",
        multiple_select=True,
    )

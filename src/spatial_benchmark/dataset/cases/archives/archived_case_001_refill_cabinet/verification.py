"""Verify the cabinet world and generate proofs over RGB-bounded alternatives."""

from fractions import Fraction
from pathlib import Path
from typing import TYPE_CHECKING

from spatial_benchmark.dataset.artifacts import read_json
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.archives.archived_case_001_refill_cabinet.case import (
    CASE,
)
from spatial_benchmark.dataset.cases.archives.archived_case_001_refill_cabinet.evidence import (
    UNITS_PER_TILE,
    read_sources,
)
from spatial_benchmark.dataset.cases.archives.archived_case_001_refill_cabinet.layout import (
    centres,
    world_verdicts,
)
from spatial_benchmark.dataset.packets.originals import VARIANTS, original_images
from spatial_benchmark.verification.lean.terms import interval, theorem


if TYPE_CHECKING:
    from spatial_benchmark.verification.recipes import Recipe


BAYS = ("first", "second", "third", "fourth")
MARKS = ("a", "b", "c", "d")


def labels(world: Record) -> dict[str, str]:
    return {variant: world["verdicts"][variant]["answer"] for variant in VARIANTS}


def check_geometry(layout: Record, world: Record) -> list[str]:
    if layout != world["authored_layout"]:
        raise ValueError("The configured layout differs from the rendered cabinet.")
    if world_verdicts(layout) != world["verdicts"]:
        raise ValueError("The archived cabinet verdict has changed.")
    for variant in VARIANTS:
        scene = layout["variants"][variant]
        expected_disks = {
            letter: {
                "xy_mm": [round(1000 * coordinate) for coordinate in xy],
                "radius_mm": round(1000 * layout["marker_radius"]),
            }
            for letter, xy in scene["markers"].items()
        }
        for view, band in [(1, "caps"), (2, "handles"), (3, "markers")]:
            capture = world["captures"][f"{variant}/{view}"]
            if (
                capture["in_frame_band"] != band
                or len(capture["mesh_ray_witnesses"]) != 4
                or min(capture["other_band_frustum_clearances"].values()) <= 0
                or capture["evaluated_markers"] != expected_disks
            ):
                raise ValueError("The evaluated camera or marker geometry disagrees.")
    return [
        "authored geometry matches the archived Blender layout",
        "evaluated marker centers and radii match the exact floor query",
        "every original has four mesh-ray witnesses and a guarded frustum exclusion for both other bands",
    ]


def source(root: Path, layout: Record, world: Record) -> Record:
    if read_json(root / "inputs.json")["question"] != CASE.question:
        raise ValueError("The photograph reference or floor-ray wording has changed.")
    for variant, records in original_images(root).items():
        for item in records:
            capture = world["captures"][f"{variant}/{item['view']}"]
            if item["sha256"] != capture["sha256"]:
                raise ValueError(
                    "A selected original is not the evaluated camera capture."
                )
    return read_sources(root)


def mapping(names: tuple[str, ...], values: list[str]) -> str:
    return (
        "(fun "
        + " ".join(
            f"| .{name} => {value}" for name, value in zip(names, values, strict=True)
        )
        + ")"
    )


def flags(values: list[bool]) -> str:
    return mapping(BAYS, [str(flag).lower() for flag in values])


def scale(value: int | float | Fraction, pitch: Fraction) -> int:
    result = Fraction(str(value)) * UNITS_PER_TILE / pitch
    if result.denominator != 1:
        raise ValueError("The numeric world does not fit the proof's exact tile units.")
    return result.numerator


def world_term(layout: Record, variant: str) -> str:
    scene = layout["variants"][variant]
    pitch = Fraction(str(layout["tiles_xy"][0]))
    radius = Fraction(str(layout["marker_radius"]))
    lane = mapping(BAYS, [str(scale(x, pitch)) for x in centres(layout)])
    strips = []
    ahead = []
    for letter in "ABCD":
        x, y = (Fraction(str(coord)) for coord in scene["markers"][letter])
        strips.append(interval((scale(x - radius, pitch), scale(x + radius, pitch))))
        ahead.append(str(y + radius < 0).lower())
    return (
        f"⟨{flags(scene['blue_caps'])}, {flags(scene['round_handles'])}, "
        f"{lane}, {mapping(MARKS, strips)}, {mapping(MARKS, ahead)}⟩"
    )


def reading_term(reading: Record) -> str:
    lane = mapping(BAYS, [interval(band) for band in reading["lane_bands"]])
    left = mapping(
        MARKS, [interval(reading["marker_edges"][letter]["left"]) for letter in "ABCD"]
    )
    right = mapping(
        MARKS, [interval(reading["marker_edges"][letter]["right"]) for letter in "ABCD"]
    )
    return (
        f"⟨{flags(reading['blue_caps'])}, {flags(reading['round_handles'])}, "
        f"{lane}, {left}, {right}⟩"
    )


def claim(world: str, letter: str, answer: str) -> str:
    proposition = f"RefillCabinet.Option {world} .{letter.lower()}"
    return proposition if letter == answer else f"¬ ({proposition})"


def world_lines(layout: Record, variant: str, answer: str) -> list[str]:
    prefix = f"refill_{variant}"
    name = f"{prefix}_world"
    claims = {letter: claim(name, letter, answer) for letter in "ABCD"}
    return [
        f"def {name} : World := {world_term(layout, variant)}",
        *[
            theorem(f"{prefix}_world_option_{letter.lower()}", proposition)
            for letter, proposition in claims.items()
        ],
        theorem(f"{prefix}_gt", " ∧ ".join(f"({value})" for value in claims.values())),
    ]


def option_bounds(reading: Record, target: int, letter: str) -> tuple[str, bool]:
    lane_lo, lane_hi = reading["lane_bands"][target]
    edge = reading["marker_edges"][letter]
    left_lo, left_hi = edge["left"]
    right_lo, right_hi = edge["right"]
    if left_hi <= lane_lo and lane_hi <= right_lo:
        return "crossesFromBounds seen (by decide) (by decide)", True
    if right_hi < lane_lo:
        return "missesToLeft seen (by decide)", False
    if lane_hi < left_lo:
        return "missesToRight seen (by decide)", False
    raise ValueError(f"The original floor intervals do not settle option {letter}.")


def source_lines(variant: str, reading: Record, answer: str) -> list[str]:
    prefix = f"refill_{variant}"
    observed = f"{prefix}_reading"
    (target,) = [
        i
        for i, (blue, loop) in enumerate(
            zip(reading["blue_caps"], reading["round_handles"], strict=True)
        )
        if blue and loop
    ]
    bay = BAYS[target]
    setup = [
        f"def {observed} : Reading := {reading_term(reading)}",
        theorem(
            f"{prefix}_exists",
            f"Admits {observed} {prefix}_world",
            "by\n  constructor\n  · intro bay; cases bay <;> (unfold Interval.Contains; decide)\n  · intro mark; cases mark <;> (unfold Interval.Contains; decide)",
        ),
        theorem(
            f"{prefix}_target",
            f"∀ bay : Bay, {observed}.blue bay = true ∧ {observed}.loop bay = true ↔ bay = .{bay}",
            "by\n  intro bay\n  cases bay <;> decide",
        ),
    ]
    claims = {}
    for letter in "ABCD":
        body, crosses = option_bounds(reading, target, letter)
        if crosses != (letter == answer):
            raise ValueError(
                "The original-only conclusion differs from the world verdict."
            )
        proposition = claim("world", letter, answer)
        name = f"{prefix}_option_{letter.lower()}"
        claims[name] = proposition
        setup.append(
            f"theorem {name} (world : World) (seen : Admits {observed} world) :\n"
            f"    {proposition} := by\n"
            f"  rw [optionAtTarget (targetFromReading seen {prefix}_target)]\n"
            f"  exact {body}\n"
            f"#print axioms {name}"
        )
    statement = " ∧ ".join(f"({value})" for value in claims.values())
    proof = ", ".join(f"{name} world seen" for name in claims)
    return setup + [
        f"theorem {prefix}_source (world : World) (seen : Admits {observed} world) :\n"
        f"    {statement} := ⟨{proof}⟩\n#print axioms {prefix}_source"
    ]


def proofs(layout: Record, answers: dict[str, str], observed: Record) -> list[str]:
    lines = ["open RefillCabinet"]
    for variant in VARIANTS:
        lines.extend(world_lines(layout, variant, answers[variant]))
        reading = observed["readings"].get(variant)
        if reading is not None:
            lines.extend(source_lines(variant, reading, answers[variant]))
    return lines


def option_contract(
    options: dict[str, str], answers: dict[str, str], observed: Record
) -> list[str]:
    if options != CASE.options:
        raise ValueError(
            "A choice differs from the floor-marker comparisons checked by Lean."
        )
    return []


def recipe() -> "Recipe":
    from spatial_benchmark.verification.recipes import Recipe

    return Recipe(
        CASE.query,
        "refill",
        source,
        proofs,
        check_geometry,
        labels,
        option_proofs=option_contract,
        lean_sources=Path(__file__).with_name("lean"),
    )

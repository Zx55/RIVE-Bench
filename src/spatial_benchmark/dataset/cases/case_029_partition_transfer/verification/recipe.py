"""Check the exact fixture, its camera contracts and the per-option Lean statements."""

from itertools import product
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_029_partition_transfer.case import CASE
from spatial_benchmark.dataset.cases.case_029_partition_transfer.layout import (
    CAPTURES,
    COLORS,
    PIERS,
    STATES,
    answer,
    camera,
)
from spatial_benchmark.dataset.cases.case_029_partition_transfer.verification.evidence import (
    source,
)
from spatial_benchmark.dataset.packets.originals import VARIANTS
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe


def check_geometry(geometry: Record, world: Record) -> list[str]:
    if geometry != CASE.layout() or world["authored_layout"] != geometry:
        raise ValueError("The selected partition and its renderer receipt disagree.")
    answers = {
        name: {state: answer(name, state) for state in states}
        for name, states in STATES.items()
    }
    if world["answers"] != answers:
        raise ValueError("The archived answers disagree with the fixture coordinates.")

    captures = world["captures_inspected"]
    rows = {(row["variant"], row["view"]): row for row in captures}
    if len(rows) != len(captures) or set(rows) != set(product(VARIANTS, CAPTURES)):
        raise ValueError(
            "The used camera pool requires both source and omission receipts."
        )

    for (variant, view), row in rows.items():
        _, state, original = CAPTURES[view]
        findings = row["findings"]
        seen = PIERS[:-1] if original == 1 else PIERS[1:]
        if (
            findings["state"] != state
            or findings["original_view"] != original
            or findings["assembly_centers_mm"] != geometry["states"][variant][state]
            or set(findings["visible_pier_edge_px"]) != {str(x) for x in seen}
            or findings["excluded_pier_frustum_px"] < 10
            or findings["wall_end_frustum_px"] < 20
            or findings["hidden_assembly_wall_guard_mm"] < 750
            or findings["max_cue_to_pier_plane_shift_px"] > 4
        ):
            raise ValueError(
                "An evaluated pier, cue or concealed geometry fails its camera contract."
            )

        this = row["camera"]
        standard = rows[(VARIANTS[0], original)]["camera"]
        if (
            this["matrix_world"] != standard["matrix_world"]
            or this["lens_mm"] != standard["lens_mm"]
            or abs(this["lens_mm"] - camera(original).lens_mm) > 0.0001
        ):
            raise ValueError(
                "A source or omission capture changes the approved camera pose."
            )
    return [
        "paired camera matrices and lens settings unchanged across states",
        "four evaluated pier faces per image and shared-wall ends beyond both frusta",
        "opposite-side hardware bounding boxes occluded by the solid partition",
        "evaluated center hardware and pier-face lateral parallax under four pixels",
        "all physical option distances reproduced from the evaluated assembly centers",
    ]


def lean_record(values: list[str]) -> str:
    return "⟨" + ", ".join(values) + "⟩"


def ints(values: list[int]) -> str:
    return lean_record([str(v) for v in values])


def gaps(geometry: Record) -> tuple[list[int], list[int]]:
    positions = geometry["piers"]["centers"]
    deltas = [b - a for a, b in zip(positions, positions[1:])]
    return deltas[:3], list(reversed(deltas[1:]))


def verdict(query: str, letter: str, winner: str) -> str:
    claim = f"Nearest {query} .{letter.lower()}"
    return claim if letter == winner else f"¬ ({claim})"


def exact_proofs(geometry: Record, answers: dict[str, str], seen: Record) -> list[str]:
    front, rear = gaps(geometry)
    out = [
        "open Partition",
        f"def partitionFront : Gaps Int := {ints(front)}",
        f"def partitionRear : Gaps Int := {ints(rear)}",
        theorem(
            "partition_exact_registration",
            "∀ i j, Reversed partitionFront partitionRear i j ↔ i = .last ∧ j = .last",
            "by intro i j; cases i <;> cases j <;> decide",
        ),
    ]
    height = geometry["gauge"]["railHeight"]
    exit_y = geometry["wall"]["y"][1]
    for variant, states in geometry["states"].items():
        prefix = f"partition_{variant}"
        for state, positions in states.items():
            stem = prefix if state == "base" else f"{prefix}_{state}"
            mark = answer(variant, state)
            if state == "base" and mark != answers[variant]:
                raise ValueError("The metric world and its archived answer must agree.")
            entry = f"{stem}_entry"
            exit_at = f"{stem}_exit"
            query = f"{stem}_query"
            plate_pos = ints([positions[color] for color in COLORS])
            out.extend(
                (
                    f"def {entry} : Partition.Point := {ints([positions['gauge'], -309, height])}",
                    f"def {exit_at} : Partition.Point := through {entry} {exit_y}",
                    theorem(
                        f"{stem}_normal",
                        f"{exit_at} = {ints([positions['gauge'], exit_y, height])}",
                    ),
                    f"def {query} : Query := ⟨{exit_at}.x, {plate_pos}⟩",
                )
            )
            if state == "omit_1":
                out.append(
                    theorem(
                        f"{stem}_retained", f"{query}.plates = {prefix}_query.plates"
                    )
                )
            if state == "omit_2":
                out.append(
                    theorem(
                        f"{stem}_retained", f"{query}.marker = {prefix}_query.marker"
                    )
                )
            claims = [verdict(query, letter, mark) for letter in "ABCD"]
            names = [f"{stem}_world_option_{letter}" for letter in "abcd"]
            out.extend(
                theorem(name, claim) for name, claim in zip(names, claims, strict=True)
            )
            suffix = "gt" if state == "base" else "control"
            out.append(
                theorem(f"{stem}_{suffix}", " ∧ ".join(claims), lean_record(names))
            )
    out.append(
        theorem(
            "partition_same_bay_flip",
            "1100 < partition_base_query.marker ∧ partition_base_query.marker < 3800 ∧ "
            "1100 < partition_twin_query.marker ∧ partition_twin_query.marker < 3800 ∧ "
            "partition_base_query.plates = partition_twin_query.plates ∧ "
            "Nearest partition_base_query .b ∧ Nearest partition_twin_query .d",
        )
    )
    return out


def evidence_term(readings: Record) -> str:
    front = lean_record([ints(row) for row in readings["front_gap_signature"]])
    rear = lean_record([ints(row) for row in readings["rear_gap_signature"]])
    plates = lean_record([ints(readings["plate_millibay"][color]) for color in COLORS])
    pairs = [
        (".first", ".last")[readings[f"{key}_triple"]] for key in ("front", "rear")
    ]
    return lean_record([front, rear, *pairs, ints(readings["marker_millibay"]), plates])


def witness_term(variant: str) -> str:
    layout = CASE.layout()
    width = layout["piers"]["width"]
    front, rear = gaps(layout)
    span = PIERS[2] - PIERS[1]
    origin = PIERS[1] - width // 2
    data = layout["states"][variant]["base"]
    query = lean_record(
        [
            str(1000 * (data["gauge"] - origin)),
            ints([1000 * (data[color] - origin) for color in COLORS]),
        ]
    )
    return lean_record(
        [
            str(width * width),
            ints([1000 * value * value for value in front]),
            ints([1000 * value * value for value in rear]),
            ".last",
            ".last",
            str(span),
            query,
        ]
    )


def source_proofs(
    options: dict[str, str], answers: dict[str, str], observed: Record
) -> list[str]:
    if options != CASE.options:
        raise ValueError("The four choices must identify the four plate colors.")
    out = []
    for variant, answer_letter in answers.items():
        reading = observed["partition_metrology"][variant]
        if reading["answer"] != answer_letter:
            raise ValueError(
                "The original-derived verdict and the exact world disagree."
            )

        prefix = f"partition_{variant}"
        band = f"{prefix}_seen"
        model = f"{prefix}_witness"
        excludes = f"{prefix}_excludes"
        separates = f"{prefix}_separates"
        answer_term = f".{answer_letter.lower()}"
        out.extend(
            (
                f"def {band} : Evidence := {evidence_term(reading)}",
                f"def {model} : World := {witness_term(variant)}",
                theorem(
                    f"{prefix}_world_conforms",
                    f"Admissible {band} {model}",
                    "by\n  refine ⟨by decide, by decide, by decide, by decide, by decide, ?_⟩"
                    "\n  intro _\n  decide",
                ),
                theorem(
                    f"{prefix}_source_has_witness",
                    f"∃ w : World, Admissible {band} w",
                    lean_record([model, f"{prefix}_world_conforms"]),
                ),
                theorem(
                    excludes,
                    f"∀ i j, i ≠ {band}.frontAnchor ∨ j ≠ {band}.rearAnchor → Excluded {band} i j",
                    f"by\n  intro i j wrong\n  cases i <;> cases j <;> first | decide | simp [{band}] at wrong",
                ),
                theorem(
                    separates,
                    f"∀ q, q ≠ {answer_term} → Dominates {band}.marker "
                    f"({band}.plates.get {answer_term}) ({band}.plates.get q)",
                    "by\n  intro q wrong\n  cases q <;> first | contradiction | decide",
                ),
            )
        )
        winner_name = option_name(prefix, answer_letter)
        for letter in (answer_letter, *(p for p in "ABCD" if p != answer_letter)):
            name = option_name(prefix, letter)
            claim = verdict("w.query", letter, answer_letter)
            body = (
                f"sourceBest h {excludes} {answer_term} {separates}"
                if letter == answer_letter
                else f"notAlso ({winner_name} w h) (by decide)"
            )
            out.append(
                f"theorem {name} (w : World) (h : Admissible {band} w) : {claim} :=\n"
                f"  {body}\n#print axioms {name}"
            )
        out.append(
            theorem(
                f"{prefix}_source",
                f"∀ w : World, Admissible {band} w → "
                + " ∧ ".join(
                    verdict("w.query", letter, answer_letter) for letter in "ABCD"
                ),
                "fun w h => "
                + lean_record([f"{option_name(prefix, k)} w h" for k in "ABCD"]),
            )
        )
    return out


def labels(world: Record) -> dict[str, str]:
    return {variant: world["answers"][variant]["base"] for variant in VARIANTS}


RECIPE = Recipe(
    CASE.query,
    "partition",
    source,
    exact_proofs,
    check_geometry,
    labels,
    option_proofs=source_proofs,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
)

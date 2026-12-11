"""Verify the photographed and authored rainwater court with the kernel."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_022_rainwater_court.case import CASE
from spatial_benchmark.dataset.cases.case_022_rainwater_court.layout import (
    OPTIONS,
    ORIGINALS,
    RECEIVER_VENT,
    SOURCE_VENT,
    TWIN,
    WIDTHS,
    WORLDS,
    film,
    geometry as authored,
    role_world,
)
from spatial_benchmark.dataset.cases.case_022_rainwater_court.verification.evidence import (
    source,
)
from spatial_benchmark.dataset.packets.originals import VARIANTS
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import interval, theorem
from spatial_benchmark.verification.recipe import Recipe

PREFIX = "rainwater_court"
STATES = {"base": "base", "twin": TWIN, **{f"omit_{i}": f"omit_{i}" for i in ORIGINALS}}


def different(a: float, b: float) -> bool:
    return abs(a - b) > 1e-5


def check_geometry(geometry: Record, rendered: Record) -> list[str]:
    if (
        geometry != authored()
        or rendered["authored_layout"] != geometry
        or rendered["stage"] != "dressed"
    ):
        raise ValueError("The dressed court geometry differs from its authored case.")
    rows = rendered["captures"]
    index = {(row["variant"], row["view"]): row for row in rows}
    expected = {
        (capture.variant, capture.view.id) for capture in CASE.captures("dressed")
    }
    if index.keys() != expected or len(index) != len(rows):
        raise ValueError(
            "The rainwater court is missing a required original or control."
        )
    for (variant, identifier), row in index.items():
        role, key = role_world(variant, identifier)
        witness = row["findings"]
        state = geometry["worlds"][key]
        if (witness["role"], witness["world"], witness["answer"]) != (
            role,
            key,
            state["answer"],
        ):
            raise ValueError("The capture uses a wrong evidence role or geometry.")
        if (
            not witness["projection_px"]
            or witness["operation_caps_closed"] != (role not in (6, 7))
            or witness["crossing_cover_removed"] != (role == 8)
        ):
            raise ValueError(
                "An admitted witness is missing or the scene operating phase is wrong."
            )
        required_eye = film(role, WORLDS[key])
        matrix = row["camera"]["matrix_world"]
        baseline = index["base", role]["camera"]["matrix_world"]
        if (
            different(witness["ortho_width_m"], WIDTHS[role - 1])
            or any(
                different(axis[3], p)
                for axis, p in zip(matrix[:3], required_eye, strict=True)
            )
            or any(
                different(a, b)
                for x, y in zip(matrix, baseline, strict=True)
                for a, b in zip(x[:3], y[:3], strict=True)
            )
        ):
            raise ValueError(
                "The capture framing or physical coordinate chart changed unexpectedly."
            )
        if (
            min(
                state[key]
                for key in (
                    "disjoint_passage_clearance_mm",
                    "full_passage_submergence_mm",
                    "vent_headroom_mm",
                )
            )
            <= 0
        ):
            raise ValueError(
                "The continuous circuit arrangement fails hydraulic clearance."
            )
    return [
        "Continuous hollow conduit paths join each lower tank bore to exactly one water source through three visible matching banks.",
        "Whole route envelopes are disjoint and submerged, separate source and receiver vents stay open to air, and maintenance phases remove the tightly capped inspection covers.",
        "All eight source roles bind to the original measurements, covered terminal bank, and uncovered crossover detail.",
    ]


def labels(rendered: Record) -> dict[str, str]:
    return {
        variant: rendered["authored_layout"]["worlds"][STATES[variant]]["answer"]
        for variant in VARIANTS
    }


def tuple_of(*values: object) -> str:
    return "⟨" + ", ".join(map(str, values)) + "⟩"


def pattern(mapping: dict[str, object]) -> str:
    return (
        "(fun "
        + " ".join(f"| {key} => {value}" for key, value in mapping.items())
        + ")"
    )


def swaps(values: list[bool]) -> str:
    return tuple_of(*(str(item).lower() for item in values))


def world_term(row: Record) -> str:
    return tuple_of(
        swaps(row["swaps"]),
        row["upper_mm"],
        row["lower_mm"],
        pattern(dict(zip(("false", "true"), row["sources_mm"], strict=True))),
        pattern(dict(zip(("false", "true"), row["receivers_mm"], strict=True))),
        pattern(dict(zip((".a", ".b", ".c", ".d"), row["mouth_tops_mm"], strict=True))),
        0,
        row["highest_passage_mm"],
        SOURCE_VENT,
        RECEIVER_VENT,
        "true",
    )


def seen_term(row: Record) -> str:
    return tuple_of(
        swaps(row["swaps"]),
        interval(row["offset"]),
        pattern(
            {
                "false": interval(row["sources"]["red"]),
                "true": interval(row["sources"]["cream"]),
            }
        ),
        pattern(
            {
                f".{letter.lower()}": interval(value)
                for letter, value in row["mouth_tops"].items()
            }
        ),
    )


def qualified(world: str, letter: str, verdict: bool) -> str:
    predicate = f"WholeBelow {world} .{letter.lower()}"
    return predicate if verdict else f"¬ ({predicate})"


def world_proofs(
    geometry: Record, archived: dict[str, str], observed: Record
) -> list[str]:
    statements = [
        "open RainwaterCourt",
        "#print axioms RainwaterCourt.disjoint_sources",
        "#print axioms RainwaterCourt.equal_head_gives_transfer",
        "#print axioms RainwaterCourt.transfer_all",
    ]
    for state, label in STATES.items():
        exact = geometry["worlds"][label]
        row = observed["readings"][state]
        answer = exact["answer"]
        if (
            answer != row["answer"]
            or exact["swaps"] != row["swaps"]
            or (state in VARIANTS and archived[state] != answer)
        ):
            raise ValueError("The original only route and exact pipe world differ.")
        prefix = f"{PREFIX}_{state}"
        world = f"{prefix}_world"
        statements.append(f"def {world} : World := {world_term(exact)}")
        statements.append(
            theorem(
                f"{prefix}_isolated",
                f"Supplies {world}.routes false ≠ Supplies {world}.routes true",
                f"disjoint_sources {world}.routes",
            )
        )
        cases = []
        for letter in OPTIONS:
            name = f"{prefix}_exact_{letter.lower()}"
            predicates = qualified(world, letter, letter in answer)
            cases.append((name, predicates))
            statements.append(theorem(name, predicates, "by decide"))
        statements.append(
            theorem(
                f"{prefix}_gt",
                " ∧ ".join(t for _, t in cases),
                tuple_of(*(n for n, _ in cases)),
            )
        )
    return statements


def option_intervals(prefix: str, world: str, reading: Record) -> list[str]:
    evidence = f"{prefix}_seen"
    answer = reading["answer"]
    compatibility = """by
  refine ⟨by decide, rfl, by decide, ?_, ?_, ?_, ?_, rfl⟩
  · intro route
    cases route <;> decide
  · intro pick
    cases pick <;> decide
  · intro route
    cases route <;> decide
  · intro route
    cases route <;> decide"""
    statements = [
        f"def {evidence} : Evidence := {seen_term(reading)}",
        theorem(f"{prefix}_known", f"Admits {evidence} {world} 1", compatibility),
        theorem(
            f"{prefix}_nonempty",
            f"∃ w : World, Admits {evidence} w 1",
            tuple_of(world, f"{prefix}_known"),
        ),
    ]

    names = []
    predicates = []
    for letter in OPTIONS:
        claim = qualified("w", letter, letter in answer)
        method = "accepts" if letter in answer else "excludes"
        label = option_name(prefix, letter)
        names.append(f"{label} w d h")
        predicates.append(claim)
        statements.append(
            theorem(
                label,
                f"∀ (w : World) (d : Int), Admits {evidence} w d → {claim}",
                f"fun w d h => {method} h .{letter.lower()} (by decide)",
            )
        )
    statements.append(
        theorem(
            f"{prefix}_source",
            f"∀ (w : World) (d : Int), Admits {evidence} w d → "
            + " ∧ ".join(predicates),
            f"fun w d h => {tuple_of(*names)}",
        )
    )
    return statements


def option_proofs(
    options: dict[str, str], _archived: dict[str, str], observed: Record
) -> list[str]:
    if options != OPTIONS:
        raise ValueError(
            "The four verified inspection mouths differ from the listed options."
        )
    statements = []
    for state in STATES:
        prefix = f"{PREFIX}_{state}"
        world = f"{prefix}_world"
        reading = observed["readings"][state]
        statements.extend(option_intervals(prefix, world, reading))
        statements.extend(
            option_intervals(f"{prefix}_wide", world, reading["plus_one"])
        )

    base_answer = observed["readings"]["base"]["answer"]
    for role in ORIGINALS:
        state = f"omit_{role}"
        alt = observed["readings"][state]["answer"]
        differing = next(
            letter for letter in OPTIONS if (letter in alt) != (letter in base_answer)
        )
        old, new = f"{PREFIX}_base", f"{PREFIX}_{state}"
        props = [
            qualified(f"{name}_world", differing, answer)
            for name, answer in (
                (old, differing in base_answer),
                (new, differing in alt),
            )
        ]
        statements.append(
            theorem(
                f"{new}_changes_choice",
                " ∧ ".join(props),
                tuple_of(
                    f"{old}_exact_{differing.lower()}",
                    f"{new}_exact_{differing.lower()}",
                ),
            )
        )
    return statements


RECIPE = Recipe(
    CASE.query,
    PREFIX,
    source,
    world_proofs,
    check_geometry,
    labels,
    option_proofs,
    Path(__file__).resolve().parents[1] / "lean",
    multiple_select=True,
)

"""Emit typed option certificates for integer-valued, bounded RGB readings."""

from collections.abc import Mapping
from typing import TypeAlias

from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import integer, theorem

BoundedReading: TypeAlias = tuple[int, int]
LETTERS = "ABCD"


def option_certificates(
    stem: str,
    fields: tuple[str, ...],
    exact: Mapping[str, int],
    source: Mapping[str, BoundedReading],
    label: str,
) -> list[str]:
    """Use the calling case's State and passes definitions for all verdicts."""
    if not fields or set(fields) != exact.keys() or set(fields) != source.keys():
        raise ValueError("A source bound and exact value are required for each field.")
    if not label or any(letter not in LETTERS for letter in label):
        raise ValueError("Invalid expected option set.")
    world, admits = f"{stem}_world", f"{stem}_admits"
    values = ", ".join(integer(exact[key]) for key in fields)
    fit = []
    for key in fields:
        low, high = source[key]
        if not low <= exact[key] <= high:
            raise ValueError(f"RGB bounds for {key} exclude the exact specimen.")
        fit.extend(
            (f"({integer(low)} ≤ state.{key})", f"(state.{key} ≤ {integer(high)})")
        )
    parts = [
        f"def {world} : State := ⟨{values}⟩",
        f"def {admits} (state : State) : Prop := " + " ∧ ".join(fit),
        theorem(
            f"{stem}_consistent", f"{admits} {world}", f"by unfold {admits}; decide"
        ),
    ]

    def option(state: str, letter: str) -> str:
        claim = f"passes {state} .{letter.lower()}"
        return f"({claim})" if letter in label else f"(¬ {claim})"

    parts.append(theorem(f"{stem}_gt", " ∧ ".join(option(world, k) for k in LETTERS)))
    tactic = f"by\n  intro state evidence\n  simp [{admits}, passes] at *\n  omega"
    conditional = f"∀ state, {admits} state → "
    parts.append(
        theorem(
            f"{stem}_source",
            conditional + " ∧ ".join(option("state", k) for k in LETTERS),
            tactic,
        )
    )
    parts.extend(
        theorem(
            option_name(stem, letter),
            conditional + option("state", letter),
            tactic,
        )
        for letter in LETTERS
    )
    return parts

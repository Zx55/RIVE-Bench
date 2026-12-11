"""Certify each sightline alternative from the checked route and wall evidence."""

from typing import Any

from spatial_benchmark.dataset.cases.case_018_entryway_mirror.case import OPTIONS
from spatial_benchmark.verification.lean.options import determined_option_proofs


def proofs(
    options: dict[str, str], answers: dict[str, str], source: dict[str, Any]
) -> list[str]:
    if options != OPTIONS:
        raise ValueError("The entryway options differ from the certified meanings.")
    if source["kind"] != "source_visibility":
        return []

    names = [f"photographedWindow{i}" for i, _ in enumerate(source["clear_sections"])]
    window = names[
        next(
            i for i, row in enumerate(source["clear_sections"]) if row["key"] == "door"
        )
    ]
    windows = ", ".join(names)
    declarations = f"""def entrywayWallHit := Entryway.wallHit photographedWall
def entrywayClear := Entryway.clear [{windows}] photographedWall
def entrywayPossibleInteriorBlock := Entryway.possibleInteriorBlock [{windows}] photographedWall
def entryway_base_admissible := Entryway.admissible photographedEye photographedTarget_base
def entryway_twin_admissible := Entryway.admissible photographedEye photographedTarget_twin

theorem entryway_base_no_wall (world : Point × Point)
    (seen : entryway_base_admissible world) : ¬ entrywayWallHit world := by
  have openBand := checkedWindow seen.1 seen.2 {window}_all_corners 0
    (by unfold Interval.Contains; decide)
  exact Entryway.rejectsWallHit (by decide) openBand.1

theorem entryway_twin_hits_wall (world : Point × Point)
    (seen : entryway_twin_admissible world) : entrywayWallHit world :=
  entryway_twin_source world.1 world.2 seen.1 seen.2 0 (by unfold Interval.Contains; decide)
"""
    base = determined_option_proofs(
        "entryway_base",
        "Point × Point",
        "entryway_base_admissible",
        {
            "A": (
                "entrywayClear",
                "  exact ⟨entryway_base_source world.1 world.2 seen.1 seen.2, "
                "entryway_base_no_wall world seen⟩",
            ),
            "B": ("entrywayWallHit", "  exact entryway_base_no_wall world seen"),
            "C": (
                "entrywayPossibleInteriorBlock",
                "  exact Entryway.rejectsInteriorFromClear (entryway_base_option_a world seen)",
            ),
        },
        answers["base"],
        "D",
    )
    twin = determined_option_proofs(
        "entryway_twin",
        "Point × Point",
        "entryway_twin_admissible",
        {
            "A": (
                "entrywayClear",
                "  exact Entryway.rejectsClearFromWall (entryway_twin_hits_wall world seen)",
            ),
            "B": ("entrywayWallHit", "  exact entryway_twin_hits_wall world seen"),
            "C": (
                "entrywayPossibleInteriorBlock",
                "  exact Entryway.rejectsInteriorFromWall (entryway_twin_hits_wall world seen)",
            ),
        },
        answers["twin"],
        "D",
    )
    return [declarations, *base, *twin]

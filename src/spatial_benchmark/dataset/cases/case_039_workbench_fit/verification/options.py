"""Certify the fit, depth, and opening alternatives from RGB size bounds."""

from typing import Any

from spatial_benchmark.dataset.cases.case_039_workbench_fit.case import CASE
from spatial_benchmark.dataset.packets.originals import VARIANTS
from spatial_benchmark.dataset.cases.case_039_workbench_fit.verification.clearance import (
    size_bounds,
)
from spatial_benchmark.verification.lean.options import option_name


def proofs(
    options: dict[str, str], answers: dict[str, str], source: dict[str, Any]
) -> list[str]:
    if options != CASE.options:
        raise ValueError("The workbench options differ from the certified meanings.")
    if source["kind"] != "fit_intervals":
        return []

    result = []
    for name in VARIANTS:
        bounds = source["bounds"][name]
        width, depth, height = zip(bounds["box"], bounds["bay"], strict=True)
        if not all(need[1] < have[0] for need, have in (width, height)):
            continue
        fits = depth[0][1] < depth[1][0]
        blocked = depth[1][1] < depth[0][0]
        if not (fits or blocked):
            continue

        prefix = f"fit_{name}"
        admissible = f"{prefix}_admissible"
        box, bay = size_bounds(bounds["box"]), size_bounds(bounds["bay"])
        result.append(f"def {admissible} := WorkbenchFit.admissible {box} {bay}")
        enough = f"{prefix}_opening_fits"
        result.append(
            f"""theorem {enough} (world : Size × Size) (seen : {admissible} world) :
    world.1.width < world.2.width ∧ world.1.height < world.2.height :=
  WorkbenchFit.openingFits seen (by decide) (by decide)"""
        )
        checked_fit = f"{prefix}_source world.1 world.2 seen.1 seen.2"
        fit_body = f"  exact {checked_fit}"
        if fits:
            depth_body = f"  exact WorkbenchFit.rejectDepthOption ({checked_fit})"
        else:
            depth_body = f"  exact WorkbenchFit.acceptDepthOption seen ({enough} world seen) (by decide)"
        geometric = {
            "A": ("binFits", fit_body),
            "B": ("shortDepth", depth_body),
            "C": ("narrowOpening", f"  exact Int.not_le_of_gt ({enough} world seen).1"),
            "D": ("lowOpening", f"  exact Int.not_le_of_gt ({enough} world seen).2"),
        }
        for letter, (predicate, body) in geometric.items():
            check = option_name(prefix, letter)
            proposition = f"WorkbenchFit.{predicate} world"
            if letter != answers[name]:
                proposition = f"¬ ({proposition})"
            result.append(
                f"theorem {check} (world : Size × Size) (seen : {admissible} world) :\n"
                f"    {proposition} := by\n{body}\n#print axioms {check}\n"
            )
    return result

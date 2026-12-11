"""Certify both aperture ends, their complete shank path, and omission alternatives."""

from dataclasses import replace
from pathlib import Path

from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import create_recipe
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import interval

from ..layout import (
    BAND_NAMES,
    CASE_ID,
    INNER,
    LEFT_ALTERNATE,
    LETTERS,
    OUTER,
    SIDES,
    TWIN,
    offsets,
)
from .measure import source

BASE_RECIPE = create_recipe(
    prefix=CASE_ID,
    query=CASE_ID,
    read_count=2,
    lean=Path(__file__).parents[1] / "lean",
    multiple=False,
    controls={},
)


def check_geometry(geometry: Record, native: Record) -> list[str]:
    checks = BASE_RECIPE.check_geometry(geometry, native)
    for variant, world in geometry["worlds"].items():
        expected = {row["part"] for row in world["openings"]}
        evaluated = native["evaluated_plates"][variant]
        if set(evaluated) != expected:
            raise ValueError("The rendered pair of plates is incomplete.")
        if any(
            plate["tail_vertices"] < 4
            or plate["circular_vertices"] < 170
            or plate["head_axial_clearance_um"] <= 0
            or plate["stem_enters_wall_um"] <= 0
            for plate in evaluated.values()
        ):
            raise ValueError("The native head, tracks, or anchors are inconsistent.")
    return checks + [
        "The Blender plate meshes contain through-cut circles and channels. Each fixed screw has positive axial clearance on the near side and a stem extending into the wall."
    ]


def theorem(signature: str, statement: str, tactic: str = "by decide") -> str:
    name = signature.split()[0]
    return f"theorem {signature} : {statement} := {tactic}\n#print axioms {name}\n"


def row(items) -> str:
    return "⟨" + ", ".join(str(x) for x in items) + "⟩"


def by_shelf(items: list[str]) -> str:
    cases = [f"if k = {i} then {value} else" for i, value in enumerate(items[:-1])]
    return row(["fun k => " + " ".join([*cases, items[-1]])])


def world_term(state: dict[str, int]) -> str:
    return by_shelf([row(offsets(state, letter)) for letter in LETTERS])


def observation_term(evidence: Record) -> str:
    return by_shelf(
        [row(interval(evidence[letter][side]) for side in SIDES) for letter in LETTERS]
    )


def verdict(world: str, index: int, accepts: bool) -> str:
    return (
        f"CanWithin {world} {index} {INNER}"
        if accepts
        else f"¬ CanWithin {world} {index} {OUTER}"
    )


def joined(world: str, key: str) -> str:
    return " ∧ ".join(verdict(world, i, c in key) for i, c in enumerate(LETTERS))


def proofs(geometry: Record, answers: dict[str, str], evidence: Record) -> list[str]:
    statements = ["open KeyholeRelease"]
    for variant, answer in answers.items():
        name = f"{CASE_ID}_{variant}"
        state, obs = f"{name}_world", f"{name}_obs"
        values = evidence[variant]
        statements += [
            f"def {state} : World := {world_term(geometry['worlds'][variant]['witness'])}",
            f"def {obs} : Observation := {observation_term(values['bands_mm'])}",
            theorem(name + "_gt", joined(state, answer)),
            theorem(
                name + "_consistent",
                f"Admits {obs} {state}",
                "by\n  unfold Admits LeftSeen RightSeen SpatialProofs.Interval.Contains\n  decide",
            ),
        ]
        margins = values["selected_and_disjoint_mm"]
        index = LETTERS.index(answer)
        selected = margins[answer]["shift_mm"]
        for i, letter in enumerate(LETTERS):
            for side in SIDES:
                dims = values["hardware_mm"][letter][side]
                bounds = [str(x) for group in BAND_NAMES for x in dims[group]]
                statements.append(
                    theorem(
                        f"{name}_{letter.lower()}_{side}_hardware_guard",
                        "HardwareGuard " + " ".join(bounds),
                    )
                )
            success = letter == answer
            tactic = (
                f"fitFromBounds (s := {selected}) seen (by decide)"
                if success
                else "disjointFromBounds seen (by decide)"
            )
            statements.append(
                theorem(
                    f"{option_name(name, letter)} (w : World) (seen : Admits {obs} w)",
                    verdict("w", i, success),
                    f"by exact {tactic}",
                )
            )
        statements += [
            theorem(
                f"{name}_source (w : World) (seen : Admits {obs} w)",
                joined("w", answer),
                "by exact " + row(f"{option_name(name, c)} w seen" for c in LETTERS),
            ),
            theorem(
                f"{name}_continuous_slide (w : World) (seen : Admits {obs} w) (p scale : Int) "
                f"(unit : 0 < scale) (start : 0 ≤ p) (finish : p ≤ {selected} * scale)",
                f"MotionFree w {index} p scale",
                f"by exact wholeSlide (photographedWindow (k := {index}) seen (by decide)) unit start finish",
            ),
        ]
    obs = f"{CASE_ID}_base_obs"
    for omitted, witness, key, retained in (
        ("left", LEFT_ALTERNATE, "A", "RightSeen"),
        ("right", TWIN, "D", "LeftSeen"),
    ):
        state = f"{CASE_ID}_without_{omitted}"
        statements += [
            f"def {state} : World := {world_term(witness)}",
            theorem(
                f"{CASE_ID}_omission_{omitted}",
                f"{retained} {obs} {state} ∧ {joined(state, key)}",
                f"by\n  simp only [{retained}, SpatialProofs.Interval.Contains]\n  decide",
            ),
        ]
    return statements


RECIPE = replace(
    BASE_RECIPE,
    source=source,
    check_geometry=check_geometry,
    proofs=proofs,
)

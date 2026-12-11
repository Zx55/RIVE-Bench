"""Certify exact worlds, independent RGB intervals and four necessity controls."""

from fractions import Fraction
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_026_rain_garden_spillway.case import CASE
from spatial_benchmark.dataset.cases.case_026_rain_garden_spillway.layout import (
    EXPECTED,
    OPTIONS,
    WORLDS,
    role_world,
    scene_layout,
)
from spatial_benchmark.dataset.cases.case_026_rain_garden_spillway.verification.evidence import (
    source,
)
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import interval, theorem
from spatial_benchmark.verification.recipe import Recipe

NAMES = dict(zip(WORLDS, ("base", "twin", "omit2", "omit3", "omit4"), strict=True))
INPUT_FIELDS = ("fall_x", "fall_y", "start_x", "start_y", "curb", "width")


def check_geometry(layout: Record, world: Record) -> list[str]:
    if layout != scene_layout() or world["layout"] != layout:
        raise ValueError("Physical and frozen spillway geometry differ.")
    rows = {(c["variant"], c["view"]): c for c in world["captures"]}
    expected = {(c.variant, c.view.id) for c in CASE.captures(world["stage"])}
    if len(rows) != len(world["captures"]) or set(rows) != expected:
        raise ValueError("A native matched capture is duplicated or missing.")
    if world["answers"] != {key: state.answer() for key, state in WORLDS.items()}:
        raise ValueError("Frozen geometry disagrees with recorded exact labels.")

    for (variant, view), row in rows.items():
        role, state = role_world(variant, view)
        attrs = row["findings"]
        if (attrs["role"], attrs["state"]) != (role, state):
            raise ValueError(
                "The physical ray findings refer to a different camera or world."
            )
        if (
            row["camera"]["matrix_world"]
            != rows["base", role]["camera"]["matrix_world"]
        ):
            raise ValueError("The role camera moved for a matched alternate.")
        if (
            attrs["plane"]["connected_quads"] != 165
            or attrs["plane"]["nominal_plan_area_tiles"] != 48
            or attrs["plane"]["max_plane_residual_mm"] > 0.01
        ):
            raise ValueError(
                "The central apron lost continuous rectangular coplanarity."
            )
        if role <= 2:
            if (
                not attrs["equal_scale"]
                or len(attrs["surface_receipts"]) != 2
                or len(attrs["level_receipts"]) != 2
            ):
                raise ValueError(
                    "One signed slope is missing level or surface pin evidence."
                )
        else:
            if len(attrs["inlay_receipts"]) != 4:
                raise ValueError("A shared inlay is missing from a registered crop.")
            if role == 3 and attrs["outside_curb_px"] < 100:
                raise ValueError("The start image can expose a curb witness.")
            if role == 4 and (
                attrs["outside_start_px"] < 100
                or set(attrs["openings"]) != set(OPTIONS)
                or any(
                    len(p["channel_receipts"]) != 6 or len(p["jambs"]) != 2
                    for p in attrs["openings"].values()
                )
            ):
                raise ValueError(
                    "The receiving plan lacks four physical channels or crops the start poorly."
                )

    return [
        "The apron consists of one connected rectangular mesh. Its full tessellation follows the frozen affine height field and ends at the first blue boundary.",
        "Perpendicular orthographic profiles with equal lateral and vertical scale ray-check both exposed grade pins and two ends of a level staff.",
        "Overhead orthographic cameras ray-check the four registered surface inlays. The start and curb exclude each other by crop margin.",
        "Each pictured gap is a real recessed channel sampled by six rays with masonry jambs at both sides.",
        "Matched variants retain fixed cameras. Source verification separately decodes and compares the original RGB rasters.",
    ]


def lookup(terms: list[str]) -> str:
    result = terms[-1]
    for index in reversed(range(len(terms) - 1)):
        result = f"if i = {index} then {terms[index]} else {result}"
    return f"(fun i => {result})"


def millitile(value: str) -> str:
    n = Fraction(value) * 1000
    if n.denominator != 1:
        raise ValueError("World parameters must fit the base millitile scale.")
    return str(n.numerator)


def world_term(layout: Record, state_key: str) -> str:
    state = layout["worlds"][state_key]
    numbers = [
        state["fall_x"],
        state["fall_y"],
        *state["start"],
        layout["curb"],
        layout["width"],
    ]
    mouths = lookup(
        [
            "⟨" + ", ".join(map(millitile, state["openings"][letter])) + "⟩"
            for letter in OPTIONS
        ]
    )
    return "⟨" + ", ".join([*map(millitile, numbers), mouths]) + "⟩"


def observed_term(reading: Record) -> str:
    bounds = reading["bounds_milliform"]
    mouths = lookup(
        [
            "⟨" + ", ".join(map(interval, bounds["mouths"][letter])) + "⟩"
            for letter in OPTIONS
        ]
    )
    return (
        "⟨"
        + ", ".join(
            [
                *[interval(bounds[key]) for key in INPUT_FIELDS],
                mouths,
                interval(bounds["encounter"]),
            ]
        )
        + "⟩"
    )


def verdict(world: str, index: int, yes: bool) -> str:
    claim = f"OpensAt {world} {index}"
    return claim if yes else f"¬ ({claim})"


def exact_proofs(
    layout: Record, labels: dict[str, str], _evidence: Record
) -> list[str]:
    if labels != {"base": "C", "twin": "A"}:
        raise ValueError("The paired exact answers have changed.")
    script = ["open Spillway"]
    for (state, suffix), answer in zip(NAMES.items(), EXPECTED, strict=True):
        name = f"spillway_{suffix}"
        w = f"{name}_world"
        script.append(f"def {w} : World := {world_term(layout, state)}")
        for index, letter in enumerate(OPTIONS):
            script.append(
                theorem(
                    f"{name}_exact_{letter.lower()}",
                    verdict(w, index, letter == answer),
                )
            )
        script.append(
            theorem(
                f"{name}_gt",
                verdict(w, list(OPTIONS).index(answer), True),
                f"{name}_exact_{answer.lower()}",
            )
        )
        if state == "base":
            continue
        varying = {
            "omit-1": "gx",
            "omit-2": "gy",
            "omit-3": "startX",
            "omit-4": "mouths",
        }[state]
        fields = ("gx", "gy", "startX", "startY", "curb", "width")
        retained = [
            f"{w}.{field} = spillway_base_world.{field}"
            for field in fields
            if field != varying
        ]
        if varying != "mouths":
            for i in range(len(OPTIONS)):
                for edge in ("left", "right"):
                    retained.append(
                        f"({w}.mouths {i}).{edge} = (spillway_base_world.mouths {i}).{edge}"
                    )
        script.append(theorem(f"{name}_matched_exact", " ∧ ".join(retained)))
    script.append(
        theorem(
            "spillway_base_axis_shortcut_d",
            "spillway_base_world.gx < spillway_base_world.gy ∧ "
            "(spillway_base_world.mouths 3).left < spillway_base_world.startX ∧ "
            "spillway_base_world.startX < (spillway_base_world.mouths 3).right ∧ "
            "¬ (OpensAt spillway_base_world 3)",
        )
    )
    return script


def actual_proofs(
    options: Record, _labels: dict[str, str], evidence: Record
) -> list[str]:
    if options != OPTIONS:
        raise ValueError("The four option labels have changed.")
    script = []
    for state, suffix in NAMES.items():
        name = f"spillway_{suffix}"
        w, e = f"{name}_world", f"{name}_obs"
        observed = evidence["readings"][state]
        answer = observed["answer"]
        script.append(f"def {e} : Evidence := {observed_term(observed)}")
        script.append(theorem(f"{name}_proof_bounds", f"Certified {e}"))
        script.append(
            theorem(
                f"{name}_fits",
                f"Fits {e} 1 {w}",
                "by constructor <;> decide",
            )
        )
        script.append(
            theorem(
                f"{name}_compatible",
                f"∃ w : World, Fits {e} 1 w",
                f"⟨{w}, {name}_fits⟩",
            )
        )
        kernel = f"∀ (s : Int) (world : World), 0 < s → Fits {e} s world → "
        for index, letter in enumerate(OPTIONS):
            checked = observed["bounds_milliform"]
            positive = letter == answer
            rule = (
                "includesFromRGB"
                if positive
                else "rejectsBeforeRGB"
                if checked["encounter"][1] < checked["mouths"][letter][0][0]
                else "rejectsAfterRGB"
            )
            script.append(
                theorem(
                    option_name(name, letter),
                    kernel + verdict("world", index, positive),
                    f"by\n  intro s world hs seen\n  exact {rule} hs {name}_proof_bounds seen (by decide)",
                )
            )
        script.append(
            theorem(
                f"{name}_source",
                kernel + verdict("world", list(OPTIONS).index(answer), True),
                option_name(name, answer),
            )
        )
        script.append(
            theorem(
                f"{name}_no_earlier_boundary",
                kernel + "∀ (num den : Int), 0 < den → 0 ≤ num → "
                "num * world.gy < den * (world.curb - world.startY) → "
                "(0 < den * world.startX + num * world.gx ∧ "
                "den * world.startX + num * world.gx < den * world.width ∧ "
                "0 < den * world.startY + num * world.gy ∧ "
                "den * world.startY + num * world.gy < den * world.curb)",
                "by\n  intro s world hs seen num den hd hn early\n"
                f"  exact strictlyBeforeBlue ({name}_source s world hs seen).1 hd hn early",
            )
        )
    script.append(
        theorem(
            "spillway_base_source_axis_shortcut_d",
            "∀ (s : Int) (world : World), 0 < s → Fits spillway_base_obs s world → "
            "(world.gx < world.gy ∧ (world.mouths 3).left < world.startX ∧ "
            "world.startX < (world.mouths 3).right)",
            "by\n"
            "  intro s world hs seen\n"
            "  have xgrade := seen.gx.2\n"
            "  have ygrade := seen.gy.1\n"
            "  have xmin := seen.startX.1\n"
            "  have xmax := seen.startX.2\n"
            "  obtain ⟨left, right⟩ := seen.mouth 3\n"
            "  have a := left.2\n"
            "  have b := right.1\n"
            "  simp [spillway_base_obs, Between] at xgrade ygrade xmin xmax a b\n"
            "  omega",
        )
    )
    return script


def labels(world: Record) -> dict[str, str]:
    return {"base": world["answers"]["base"], "twin": world["answers"]["omit-1"]}


RECIPE = Recipe(
    CASE.query,
    "spillway",
    source,
    exact_proofs,
    check_geometry,
    labels,
    option_proofs=actual_proofs,
    lean_sources=Path(__file__).parents[1] / "lean",
)

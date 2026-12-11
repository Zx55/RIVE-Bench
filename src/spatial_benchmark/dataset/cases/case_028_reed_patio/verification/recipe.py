"""Compile the continuous nearest-paver proof and matched native receipts."""

from itertools import product
from math import cos, radians, sin
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_028_reed_patio.case import CASE
from spatial_benchmark.dataset.cases.case_028_reed_patio.layout import (
    AXIS_PLAY,
    CORE_HALF,
    EXPECTED,
    FILMS,
    FOCAL,
    OPTIONS,
    ROW,
    SIZE,
    geometry,
    role_world,
)
from spatial_benchmark.dataset.cases.case_028_reed_patio.verification.evidence import (
    source,
)
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import interval, theorem
from spatial_benchmark.verification.recipe import Recipe

NAMES = {
    "base": "patio_base",
    "omit_1": "patio_twin",
    "omit_2": "patio_omit_2",
    "omit_3": "patio_omit_3",
}


def check_geometry(layout: Record, world: Record) -> list[str]:
    if layout != geometry() or world["layout"] != layout:
        raise ValueError("Frozen and physical patio configurations differ.")
    indexed = {(c["variant"], c["view"]): c for c in world["captures"]}
    required = {(c.variant, c.view.id) for c in CASE.captures(world["stage"])}
    if len(indexed) != len(world["captures"]) or set(indexed) != required:
        raise ValueError("The producer skipped or duplicated a capture role.")
    for (variant, view), row in indexed.items():
        role, state = role_world(variant, view)
        findings = row["findings"]
        if findings["state"] != state or findings["role"] != role:
            raise ValueError("One capture is bound to the wrong authored world.")
        if (
            row["camera"]["matrix_world"]
            != indexed["base", role]["camera"]["matrix_world"]
        ):
            raise ValueError("An intervention changed a fixed camera.")
        if role == 3:
            if findings["crop_max_y_tiles"] >= 1.90 or set(
                findings["pad_centers_px"]
            ) != set(OPTIONS):
                raise ValueError(
                    "The independent front chart lost a center or exposed the hidden row."
                )
            continue
        if (
            findings["projection"] != "level_pinhole"
            or len(findings["floor_anchors_px"]) != 9
            or len(findings["core_first_hits"]) != 9
            or findings["full_pot_field_margin_px"] <= 288
            or findings["pavers_outside_mm"] <= 250
        ):
            raise ValueError(
                "Native view does not certify full plausible row, mesh witnesses and chart isolation."
            )
        expected = state in (f"omit_{role}", f"edge_{role}")
        if findings["expected_bloom"] != expected:
            raise ValueError("The visibility intervention changed role.")
        if expected:
            if not all(
                x.startswith(("Witness flower core", "Witness petal"))
                for x in findings["core_first_hits"]
            ):
                raise ValueError(
                    "At least one required positive core ray is obstructed."
                )
        elif findings["model_visibility_edge_margin_mm"] <= 0:
            raise ValueError("Entire plant is not obstructed in one retained view.")
    return [
        "Both level perspective cameras cover the continuous allowed support prism with crop margin.",
        "Object bounds exclude all ordinary scene meshes from the core ray bundle, except the opaque screen and target.",
        "Each intended screen occlusion covers the complete modeled plant envelope and each positive exposure hits the identifiable core or petals.",
        "Every paver footprint lies outside both oblique frusta, and the independent overhead chart crops out the rear support.",
        "All omission and near-boundary captures use the same view transforms as the fixed primary camera roles.",
    ]


def column(role: int, point: tuple[float, float]) -> float:
    film = FILMS[role - 1]
    dx, dy = point[0] - film.eye[0], point[1] - film.eye[1]
    angle = radians(film.heading)
    c, s = cos(angle), sin(angle)
    return SIZE[0] / 2 + FOCAL * (dx * c - dy * s) / (dx * s + dy * c)


def absence_guard(role: int, evidence: Record, p: float) -> None:
    reading = evidence["oblique"][role - 1]
    if reading["yellow_pixels"]:
        return
    # Rounded source endpoint, adverse stem pose, core radius, and known level camera.
    index = 0 if role == 1 else 1
    boundary = reading["role_band_millitiles"][index] / 1000
    width = CORE_HALF + AXIS_PLAY
    values = [
        column(role, (x, y))
        for x, y in product(
            (boundary - width, boundary + width), (ROW - 0.062, ROW + 0.024)
        )
    ]
    unsigned_margin = (
        (reading["screen_edge_u_px"] - p - max(values))
        if role == 1
        else (min(values) - reading["screen_edge_u_px"] - p)
    )
    if unsigned_margin <= 5:
        raise ValueError(
            f"Conservative absent region would not expose a robust core patch in role {role}: {unsigned_margin}px."
        )


def lookup(values: list[str]) -> str:
    result = values[-1]
    for i in range(len(values) - 2, -1, -1):
        result = f"if k = {i} then {values[i]} else {result}"
    return f"(fun k => {result})"


def world_term(entry: Record) -> str:
    pads = lookup([str(x) for x in entry["pad_x_millitiles"]])
    return f"⟨{entry['pot_x_millitiles']}, {pads}⟩"


def obs_term(entry: Record) -> str:
    a, b = [interval(ob["role_band_millitiles"]) for ob in entry["oblique"]]
    pads = lookup(
        [interval(entry["pavers"]["column_bands_millitiles"][c]) for c in OPTIONS]
    )
    return f"⟨{a}, {b}, {pads}⟩"


def choice(position: str, letter: str, correct: str) -> str:
    p = f"nearest {position} {list(OPTIONS).index(letter)}"
    return p if letter == correct else f"¬ {p}"


def exact_proofs(
    layout: Record, answers: dict[str, str], _evidence: Record
) -> list[str]:
    if answers != {"base": EXPECTED["base"], "twin": EXPECTED["omit_1"]}:
        raise ValueError("Frozen labels are inconsistent.")
    proof = ["open ReedPatio"]
    for key, name in NAMES.items():
        w = name + "_world"
        state = layout["worlds"][key]
        proof.append(f"def {w} : World := {world_term(state)}")
        for letter in OPTIONS:
            p, correct = list(OPTIONS).index(letter), list(OPTIONS).index(EXPECTED[key])
            if p == correct:
                justification = "by decide"
            else:
                justification = f"excludes {w} {correct} {p} (by decide) (by decide)"
            proof.append(
                theorem(
                    f"{name}_exact_{letter.lower()}",
                    choice(w, letter, EXPECTED[key]),
                    justification,
                )
            )
        proof.append(
            theorem(
                f"{name}_gt",
                choice(w, EXPECTED[key], EXPECTED[key]),
                f"{name}_exact_{EXPECTED[key].lower()}",
            )
        )
    for i in (1, 2):
        w = NAMES[f"omit_{i}"] + "_world"
        proof.append(
            theorem(
                f"patio_omit_{i}_same_pavers",
                f"∀ j : Fin 4, {w}.paver j = patio_base_world.paver j",
            )
        )
    proof.append(
        theorem(
            "patio_omit_3_same_target", "patio_omit_3_world.pot = patio_base_world.pot"
        )
    )
    return proof


def support_proofs(
    options: dict[str, str], _answers: dict[str, str], evidence: Record
) -> list[str]:
    if options != OPTIONS:
        raise ValueError("Paver options changed after proof selection.")
    proof = []
    for key, name in NAMES.items():
        entry = evidence["readings"]["twin" if key == "omit_1" else key]
        correct = EXPECTED[key]
        if correct != entry["answer"]:
            raise ValueError("Native source and exact world disagree.")
        for role in (1, 2):
            absence_guard(role, entry, entry["pixel_pad"])
        w = name + "_world"
        o = name + "_obs"
        proof.append(f"def {o} : Observation := {obs_term(entry)}")
        proof.append(theorem(name + "_admitted", f"FitsAt {o} 1 {w}"))
        proof.append(
            theorem(
                name + "_exists",
                f"∃ w : World, FitsAt {o} 1 w",
                f"⟨{w}, {name}_admitted⟩",
            )
        )
        winner = list(OPTIONS).index(correct)
        cert = name + "_pair_cert"
        proof.append(
            theorem(cert, f"∀ k : Fin 4, {winner} ≠ k → SufficientPair {o} {winner} k")
        )
        for letter in OPTIONS:
            ix = list(OPTIONS).index(letter)
            label = option_name(name, letter)
            body = (
                f"fun scale w positive seen other diff => continuousNearestPair {o} w scale positive seen {winner} other ({cert} other diff)"
                if ix == winner
                else f"fun scale w positive seen => excludes w {winner} {ix} (by decide) (continuousNearestPair {o} w scale positive seen {winner} {ix} ({cert} {ix} (by decide)))"
            )
            proof.append(
                theorem(
                    label,
                    f"∀ scale : Int, ∀ w : World, 0 < scale → FitsAt {o} scale w → {choice('w', letter, correct)}",
                    body,
                )
            )
        proof.append(
            theorem(
                f"{name}_source",
                f"∀ scale : Int, ∀ w : World, 0 < scale → FitsAt {o} scale w → nearest w {winner}",
                option_name(name, correct),
            )
        )
    return proof


def labels(world: Record) -> dict[str, str]:
    return {
        key: world["layout"]["worlds"][name]["answer"]
        for key, name in (("base", "base"), ("twin", "omit_1"))
    }


RECIPE = Recipe(
    CASE.query,
    "patio",
    source,
    exact_proofs,
    check_geometry,
    labels,
    option_proofs=support_proofs,
    lean_sources=Path(__file__).parents[1] / "lean",
)

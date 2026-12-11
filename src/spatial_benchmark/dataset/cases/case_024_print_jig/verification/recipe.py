"""Freeze the press drive, observed rigid transfer and full-face option proofs."""

from collections.abc import Sequence
from fractions import Fraction
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_024_print_jig.case import CASE
from spatial_benchmark.dataset.cases.case_024_print_jig.layout import (
    CAMERA_WINDOW,
    EXPECTED,
    FACE_RADIUS,
    OPTIONS,
    WORLDS,
    World,
    geometry,
    role_world,
    validate_world,
)
from spatial_benchmark.dataset.cases.case_024_print_jig.verification.evidence import (
    UNIT,
    source,
)
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import interval, theorem
from spatial_benchmark.verification.recipe import Recipe


NAMES = dict(
    zip(
        EXPECTED,
        ("jig_base", "jig_twin", "jig_omit2", "jig_omit3", "jig_omit4"),
        strict=True,
    )
)
COORDINATES = (
    "axis_x",
    "axis_y",
    "start_dx",
    "start_dy",
    "radius",
    "stop_dx",
    "stop_dy",
)


def check_geometry(layout: Record, world: Record) -> list[str]:
    if layout != geometry() or world["layout"] != layout:
        raise ValueError("The snapshot and the linked bench assembly differ.")
    if world["answers"] != EXPECTED or world["nominal_clearances_mm"] != {
        item.name: validate_world(item) for item in WORLDS
    }:
        raise ValueError("Native ground truth differs from the mechanical fixtures.")
    entries = {(entry["variant"], entry["view"]): entry for entry in world["captures"]}
    expected = {
        (capture.variant, capture.view.id) for capture in CASE.captures(world["stage"])
    }
    if set(entries) != expected or len(entries) != len(world["captures"]):
        raise ValueError("A sealed original or replacement capture is missing.")
    for (variant, view), entry in entries.items():
        role, scene = role_world(variant, view)
        report = entry["findings"]
        if report["world"] != scene.name or report["view_role"] != role:
            raise ValueError(
                "The photo graph no longer preserves its four causal roles."
            )
        if (
            entry["camera"]["matrix_world"]
            != entries["base", role]["camera"]["matrix_world"]
        ):
            raise ValueError("The completion moves a retained camera.")
        if (
            report["camera_window"] != layout["films"][str(role)]
            or report["rolled_180_degrees"] != (role == 4)
            or not report["above_bench"]
        ):
            raise ValueError("An original changes its signed viewing chart.")
        if role == 1:
            valid = all(
                report[key]
                for key in (
                    "slot_open_only_on_shown_side",
                    "precise_tangent_wall_at_both_stops",
                    "visible_start_and_shaft",
                )
            )
        elif role == 2:
            valid = (
                report["exposed_coplanar_tooth_profiles"] == list(scene.teeth)
                and report["shaft_centers_mm"] == list(scene.gear_centers())
                and report["planes_share_height"]
            )
        else:
            valid = (
                report["shared_fixed_marks_exposed"]
                and report["full_source_envelope_exposed"]
                and report["arm_removed_for_plate"] == (role == 4)
            )
        if not valid:
            raise ValueError(
                "The native render does not support its intended physical witness."
            )
    return [
        "All stop arcs have open radial walls and physical tangent stops that constrain the same pin to one signed quarter-turn.",
        "Each external mesh joins adjacent coplanar involute bodies. Both models keep the same equal-tooth end shafts and noninterfering stacked covers.",
        "The raised face stays over the complete fixed obstacle envelope before the separate vertical drop. The stamp rim and underside use the same straight cylinder.",
        "Exactly the same large fixed fasteners register the starter and placement photos. Camera incidence, wheel bodies and pad footprints are checked against native RGB.",
    ]


def lookup(terms: Sequence[str]) -> str:
    result = terms[-1]
    for index in reversed(range(len(terms) - 1)):
        result = f"if i = {index} then {terms[index]} else {result}"
    return f"(fun i => {result})"


def structure(values: Sequence[str | int]) -> str:
    return "⟨" + ", ".join(map(str, values)) + "⟩"


def int_unit(value: Fraction | int) -> int:
    number = value * UNIT
    assert int(number) == number
    return int(number)


def world_term(world: World) -> str:
    (cx, cy), span, (width, height) = CAMERA_WINDOW[4]
    mm_to_px = Fraction(width, span)
    origin_x = Fraction(width, 2) + cx * mm_to_px
    origin_y = -Fraction(height, 2) + cy * mm_to_px
    dx, dy = world.initial_tip()
    pads = []
    for pad in world.pads:
        left, right, low, high = pad.edges()
        actuated = (
            origin_x - right * mm_to_px,
            origin_x - left * mm_to_px,
            origin_y - high * mm_to_px,
            origin_y - low * mm_to_px,
        )
        pads.append(structure([int_unit(value) for value in actuated]))
    return structure(
        [
            str(world.slot_ccw).lower(),
            len(world.teeth) - 1,
            int_unit(origin_x),
            int_unit(origin_y),
            int_unit(-dx * mm_to_px),
            int_unit(-dy * mm_to_px),
            int_unit(FACE_RADIUS * mm_to_px),
            0,
            0,
            lookup(pads),
        ]
    )


def observed_term(entry: Record) -> str:
    observed = entry["envelope"]
    pads = [
        structure([interval(edge) for edge in observed["pad_edges"][name]])
        for name in OPTIONS
    ]
    return structure(
        [
            str(entry["crank"]["ccw_above"]).lower(),
            entry["drive"]["external_meshes"],
            *(interval(observed[key]) for key in COORDINATES),
            lookup(pads),
        ]
    )


def predicate(term: str, i: int, true: bool) -> str:
    claim = f"ContainsFace {term} {i}"
    return claim if true else f"¬ ({claim})"


def exact_proofs(layout: Record, frozen: dict[str, str], _source: Record) -> list[str]:
    if frozen != {"base": "B", "twin": "A"}:
        raise ValueError("Expected the retained base B and private twin A.")
    script = ["open PrintJig"]
    for world in WORLDS:
        prefix = NAMES[world.name]
        term = f"{prefix}_world"
        correct = EXPECTED[world.name]
        script.append(f"def {term} : World := {world_term(world)}")
        for i, name in enumerate(OPTIONS):
            script.append(
                theorem(
                    f"{prefix}_exact_{name.lower()}",
                    predicate(term, i, name == correct),
                )
            )
        script.append(
            theorem(
                f"{prefix}_gt",
                predicate(term, list(OPTIONS).index(correct), True),
                f"{prefix}_exact_{correct.lower()}",
            )
        )
        teeth = world.teeth
        start = 90_000 if world.slot_ccw else -90_000
        end = 90_000 if world.output_ccw() else -90_000
        angulars = [f"a{index}" for index in range(len(teeth))]
        mesh_eq = [
            f"{first}*{angulars[i]} + {second}*{angulars[i + 1]} = 0"
            for i, (first, second) in enumerate(zip(teeth[:-1], teeth[1:], strict=True))
        ]
        shaft_relation = " → ".join(
            [f"{angulars[0]} = {start}", *mesh_eq, f"{angulars[-1]} = {end}"]
        )
        script.append(
            theorem(
                f"{prefix}_equal_end_drive",
                f"∀ ({' '.join(angulars)} : Int), {shaft_relation}",
                "by omega",
            )
        )
    height = f"({layout['face_raised_z_mm']} : Int)"
    script.append(
        theorem(
            "jig_raised_full_rotation_height",
            f"{layout['pad_top_z_mm']} < {height} ∧ {layout['bolt_top_z_mm']} < {height}",
        )
    )
    top = f"({layout['gear_top_mm']} : Int)"
    script.append(
        theorem(
            "jig_clear_gearing_housing",
            f"{top} < {layout['under_press_bridge_mm']} ∧ {top} < {layout['under_crank_hood_mm']}",
        )
    )
    script.append(
        theorem(
            "jig_slot_pin_radial_guard",
            f"({layout['pin_radius_mm']} : Int) < {layout['slot_half_width_mm']}",
        )
    )
    return script


def proof_body(e: str, result: str, i: int) -> str:
    return (
        "by\n"
        "  intro s w hs fit\n"
        "  rcases fit with ⟨input, meshes, px, py, ux, uy, radius, driftX, driftY, allEdges⟩\n"
        f"  have edge := allEdges ({i} : Fin 4)\n"
        f"  simp (config := {{decide := true}}) [{e}, InBand] at px py ux uy radius driftX driftY edge\n"
        f"  have sense : worldSign w = {result} := by\n"
        "    unfold worldSign\n"
        f"    simp [{e}] at input meshes\n"
        "    rw [input, meshes]\n"
        "    decide\n"
        "  simp [ContainsFace, outputX, outputY, dx, dy, sense]\n"
        "  omega"
    )


def option_proofs(
    options: Record, _labels: dict[str, str], evidence: Record
) -> list[str]:
    if options != OPTIONS:
        raise ValueError("The four physical pad labels changed.")
    script = []
    for world in WORLDS:
        name = NAMES[world.name]
        entry = evidence["readings"][world.name]
        if entry["drive"]["tooth_counts"] != list(world.teeth):
            raise ValueError("The photographed gear train and rendered drive differ.")
        e, w = f"{name}_observed", f"{name}_world"
        script.append(f"def {e} : Evidence := {observed_term(entry)}")
        script.append(theorem(f"{name}_fits", f"FitsAt {e} 1 {w}"))
        script.append(
            theorem(
                f"{name}_compatible",
                f"∃ w : World, FitsAt {e} 1 w",
                f"⟨{w}, {name}_fits⟩",
            )
        )
        premise = f"∀ (s : Int) (w : World), 0 < s → FitsAt {e} s w → "
        choice = entry["answer"]
        for i, letter in enumerate(options):
            script.append(
                theorem(
                    option_name(name, letter),
                    premise + predicate("w", i, letter == choice),
                    proof_body(e, str(entry["nominal_output_ccw"]).lower(), i),
                )
            )
        index = list(OPTIONS).index(choice)
        script.append(
            theorem(
                f"{name}_source",
                premise + predicate("w", index, True),
                option_name(name, choice),
            )
        )
        script.append(
            theorem(
                f"{name}_whole_face",
                premise
                + f"∀ x y, InCircle w.radius (outputX w) (outputY w) x y → InPad (w.pad {index}) x y",
                (
                    "by\n"
                    "  intro s w hs hfit\n"
                    f"  have hr := hfit.2.2.2.2.2.2.1\n"
                    f"  simp [{e}, InBand] at hr\n"
                    f"  exact coversEveryPoint w {index} (by omega) ({name}_source s w hs hfit)"
                ),
            )
        )
    return script


def labels(world: Record) -> dict[str, str]:
    return {"base": world["answers"]["base"], "twin": world["answers"]["omit_1"]}


RECIPE = Recipe(
    CASE.query,
    "jig",
    source,
    exact_proofs,
    check_geometry,
    labels,
    option_proofs=option_proofs,
    lean_sources=Path(__file__).parents[1] / "lean",
)

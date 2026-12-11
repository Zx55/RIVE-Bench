"""Bind exact quilt worlds, original-image evidence and Lean option proofs."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_013_guest_flat_quilt.case import CASE
from spatial_benchmark.dataset.cases.case_013_guest_flat_quilt.layout import (
    EXPECTED,
    capture_state,
    scene_layout,
)
from spatial_benchmark.dataset.cases.case_013_guest_flat_quilt.verification.evidence import (
    source,
)
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import interval, theorem
from spatial_benchmark.verification.recipe import Recipe


def check_geometry(layout: Record, native: Record) -> list[str]:
    if layout != scene_layout() or layout != native["layout"]:
        raise ValueError("The frozen world differs from the authored mesh geometry.")
    rows = {(r["variant"], r["view"]): r for r in native["captures"]}
    plan = {(r.variant, r.view.id) for r in CASE.captures(native["stage"])}
    if set(rows) != plan or len(rows) != len(native["captures"]):
        raise ValueError("The dressed camera pool is incomplete.")
    for (variant, view), row in rows.items():
        role, state = capture_state(variant, view)
        finding = row["findings"]
        if (finding["role"], finding["state"]) != (role, state):
            raise ValueError("A native capture refers to the wrong scene.")
        if (
            row["camera"]["matrix_world"]
            != rows["base", role]["camera"]["matrix_world"]
        ):
            raise ValueError("A physical completion changed its camera transform.")
        rays = finding["rays"]
        if role == 1 and rays["patch"]["first_hit"] != "Red quilt patch":
            raise ValueError("The stitched patch is missing.")
        if role in (2, 3):
            expected = {
                "raised_free_hem": "Raised free hem",
                "resting_free_hem": "Resting free hem",
                "fold_seam_left": "Central fold seam",
                "fold_seam_right": "Central fold seam",
            }
            if any(
                not rays[key]["in_frame"] or rays[key]["first_hit"] != mesh
                for key, mesh in expected.items()
            ):
                raise ValueError(
                    "One stationary half, lifted hem or hinge seam is not visible."
                )
            if rays["covered_patch"]["first_hit"] not in {
                "Raised lining",
                "Resting lining",
            }:
                raise ValueError("The hidden material point lacks a backing occluder.")
        if role in (6, 7):
            fit = [value for name, value in rays.items() if "_liner_" in name]
            if len(fit) != 8 or any(
                not p["in_frame"]
                or "liner corner fitting" not in (p["first_hit"] or "")
                for p in fit
            ):
                raise ValueError(
                    "A co-planar fitted liner corner is visually occluded."
                )
    return [
        "Both independent stationary and moving halves and the physical half-seams are in frame.",
        "A ray to the hidden material point in each folding exposure intersects opaque lining.",
        "Both label layers show eight fitted liner corner landmarks on the slat roof planes.",
        "The alternative capture suite shares the same cameras and named physical roles.",
    ]


def bool_term(flag: bool) -> str:
    return str(flag).lower()


def point_term(p: list[int]) -> str:
    return f"(({p[0]}, {p[1]}) : Quilt.Point)"


def edge_term(lo: int, hi: int) -> str:
    return f"⟨{lo}, {hi}⟩"


def rectangle(layout: Record, scene: Record, option: str) -> str:
    upper = option in "AB"
    letters = scene["upper"] if upper else scene["lower"]
    shared_spans = layout["slat_spans_mm"]
    spans = scene.get("upper_spans_mm", shared_spans) if upper else shared_spans
    bounds = edge_term(*spans[letters.index(option)])
    cross = edge_term(*layout["cross_span_mm"])
    xx, yy = (bounds, cross) if upper else (cross, bounds)
    return f"(⟨{xx}, {yy}⟩ : Slat)"


def conjoin(acc: list[str]) -> str:
    return " ∧ ".join(f"({item})" for item in acc)


def assertion(point: str, slat: str, accept: bool) -> str:
    condition = f"Under {point} {slat}"
    return condition if accept else f"¬ ({condition})"


def role_projection(world: Record) -> str:
    upper_edges = [edge for span in world.get("upper_spans_mm", ()) for edge in span]
    fields = (
        world["flat_patch_mm"],
        [world["width_side"]],
        [world["length_side"]],
        [world["bay"]],
        world["headings"],
        [*map(ord, world["upper"]), *upper_edges],
        list(map(ord, world["lower"])),
    )
    contents = ", ".join(str(values) for values in fields)
    return f"[{contents}]"


def proofs(layout: Record, archived: dict[str, str], evidence: Record) -> list[str]:
    worlds = layout["worlds"]
    if archived != {
        "base": worlds["base"]["answer"],
        "twin": worlds["omit-2"]["answer"],
    }:
        raise ValueError("Quilt proof label mismatch.")
    script = [
        "open Quilt",
        "#print axioms Quilt.fold_stationary\n#print axioms Quilt.fold_reflects",
    ]
    mode = layout["mode_guards"]
    script += [
        theorem(
            "quilt_half_turn_docks_quarter_turn_excluded",
            f"({mode['outer_short_mm']} : Int) < {mode['dock_short_mm']} ∧ ({mode['dock_short_mm']} : Int) < {mode['outer_long_mm']}",
        )
    ]
    for key, state in worlds.items():
        read = evidence["readouts"][key]
        tag = "twin" if key == "omit-2" else key.replace("-", "")
        prefix = f"quilt_{tag}"
        signs = [
            state["width_side"] == 1,
            state["length_side"] == 1,
            state["heading"] == -1,
        ]
        if signs != [
            read["width_positive"],
            read["length_positive"],
            not read["forward"],
        ]:
            raise ValueError(
                "The signed folds or tray heading are inconsistent between actual and source geometry."
            )
        patch = point_term(state["flat_patch_mm"])
        modes = " ".join(map(bool_term, signs))
        w = f"{prefix}_patch"
        script += [f"def {w} : Quilt.Point := patchInChest {patch} {modes}"]
        assertions = [
            assertion(w, rectangle(layout, state, letter), letter in state["answer"])
            for letter in CASE.options
        ]
        script += [theorem(f"{prefix}_gt", conjoin(assertions))]
        r = prefix + "_seen"
        terms = [
            *(interval(pair) for pair in read["flat_patch_mm"]),
            str(read["settling_mm"]),
            *map(bool_term, signs),
        ]
        script += [f"def {r} : Readout := ⟨{', '.join(terms)}⟩"]
        option_props = []
        for option in CASE.options:
            name = option_name(prefix, option)
            op = read["options"][option]
            q = f"{name}_band"
            corners = ", ".join(interval(edge) for edge in op["edges"])
            script += [f"def {q} : Boundary := ⟨{corners}⟩"]
            claim = assertion(f"({r}.point raw dx dy)", "slat", op["under"])
            option_props.append(
                f"({q}.Allows slat{option} → {claim.replace(' slat', ' slat' + option)})"
            )
            script += [
                f"theorem {name} (raw : Quilt.Point) (dx dy : Int) (slat : Slat)\n"
                f"    (seen : {r}.Allows raw dx dy) (edge : {q}.Allows slat) : {claim} := by\n"
                f"  simp [{r}, {q}, Readout.Allows, Readout.point, InBand, Boundary.Allows,\n"
                "    patchInChest, Under, recentered, fold, centerOffset] at seen edge ⊢\n"
                "  omega\n"
                f"#print axioms {name}"
            ]
        calls = [
            f"{option_name(prefix, option)} raw dx dy slat{option} seen"
            for option in CASE.options
        ]
        script += [
            f"theorem {prefix}_source (raw : Quilt.Point) (dx dy : Int) (slatA slatB slatC slatD : Slat)\n"
            f"    (seen : {r}.Allows raw dx dy) : {' ∧ '.join(option_props)} := by\n"
            f"  exact ⟨{', '.join(calls)}⟩\n#print axioms {prefix}_source"
        ]
    script += [
        f"def quilt_base_roles : List (List Int) := {role_projection(layout['worlds']['base'])}"
    ]
    for role in range(1, 8):
        name = f"quilt_omit_role_{role}"
        suite = role_projection(layout["worlds"][f"omit-{role}"])
        script += [f"def {name} : List (List Int) := {suite}"]
        script += [
            theorem(
                f"{name}_preserves_other_observations",
                f"∀ i : Fin 7, i.val ≠ {role - 1} → quilt_base_roles[i.val]! = {name}[i.val]!",
            )
        ]
    return script


def labels(_native: Record) -> dict[str, str]:
    return {"base": EXPECTED["base"], "twin": EXPECTED["omit-2"]}


RECIPE = Recipe(
    CASE.query,
    "quilt",
    source,
    proofs,
    check_geometry,
    labels=labels,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
    multiple_select=True,
)

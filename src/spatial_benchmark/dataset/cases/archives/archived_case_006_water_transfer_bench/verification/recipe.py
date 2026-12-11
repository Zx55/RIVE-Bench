"""Bind the rendered bench, measured elevation bands, and four Lean verdicts."""

from math import dist
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.archives.archived_case_006_water_transfer_bench.case import (
    CASE,
)
from spatial_benchmark.dataset.cases.archives.archived_case_006_water_transfer_bench.layout import (
    CAPTURES,
    COLORS,
    FRAME,
    LETTERS,
    fills_ok,
    score,
)
from spatial_benchmark.dataset.cases.archives.archived_case_006_water_transfer_bench.verification.evidence import (
    source,
)
from spatial_benchmark.dataset.packets.originals import VARIANTS
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import interval, theorem
from spatial_benchmark.verification.recipe import Recipe


def check_geometry(geometry: Record, world: Record) -> list[str]:
    if geometry != CASE.layout() or geometry != world["authored_layout"]:
        raise ValueError("The hydraulic fixture or its renderer receipt changed.")
    states = geometry["states"]
    radius = geometry["opening_radius_mm"]
    judged = {
        variant: {name: score(state, radius) for name, state in trials.items()}
        for variant, trials in states.items()
    }
    if judged != world["answers"]:
        raise ValueError("The archived answers disagree with the fixture elevations.")
    rows = {(row["variant"], row["view"]): row for row in world["captures_inspected"]}
    expected = {(c.variant, c.view.id) for c in CASE.captures(world["stage"])}
    if len(rows) != len(world["captures_inspected"]) or set(rows) != expected:
        raise ValueError("The fixed camera and omission receipts are incomplete.")
    for (variant, view), row in rows.items():
        state_name, original = CAPTURES[view]
        state = states[variant][state_name]
        f = row["findings"]
        expected_levels = {tag: state[f"{tag}_height"] for tag in ("triangle", "ring")}
        expected_levels["receiver"] = state["receiver_height_mm"]
        if (
            not fills_ok(geometry, state)
            or not f["hydrated_steady_model"]
            or f["levels_mm"] != expected_levels
            or f["plugs"] != COLORS
            or f["state"] != state_name
            or f["original"] != original
        ):
            raise ValueError(
                "The rendered vessel geometry disagrees with its water or outlet state."
            )
        if (
            f["projection_type"] != "ORTHO"
            or abs(f["projection_width_m"] - FRAME[original][2]) > 1e-5
            or dist(f["view_axis"], (0, 1, 0)) > 1e-6
            or f["height_parallax_px"] > 0.005
            or row["camera"]["matrix_world"]
            != rows["base", original]["camera"]["matrix_world"]
        ):
            raise ValueError(
                "A capture no longer shares the validated frame, vertical axis or camera."
            )
        hits = f["cue_hits"]
        if original == 1 and any(
            hits[tag] != f"{tag} water volume" for tag in ("triangle", "ring")
        ):
            raise ValueError(
                "The clear-tank shot does not expose both liquid boundaries through the panes."
            )
        if original == 2:
            active = state["link"]
            spare = "ring" if active == "triangle" else "triangle"
            if (
                hits["hose"] != f"Continuous hose to {active}"
                or hits[spare] != f"{spare} sealed copper cap"
                or any(
                    not hits[tag].startswith(f"{active} seated quick-connect collar")
                    for tag in (active, "receiver")
                )
                or FRAME[original][1]
                + FRAME[original][2] * FRAME[original][3] / (2 * f["native_size"][0])
                >= (min(state["port_elevations"].values()) - 32) / 1000
            ):
                raise ValueError(
                    "An evaluated plumbing view leaks a rim or lacks a visible seated connection."
                )
        if original == 3 and (
            not f["water_inside_receiver"]
            or any(not hits[tag].endswith("colored face") for tag in LETTERS)
        ):
            raise ValueError(
                "The face camera must show the capped outlets and leave the receiver surface hidden."
            )
    return [
        "All rendered water elevations, closures, and option verdicts match the shared typed scene.",
        "Fixed native orthographic cameras share gravity as vertical and have no height parallax across the fixture depth.",
        "Evaluated rays see the supply liquids through their clear panes and the occupied collars and hose in the lower camera.",
        "The unused socket is visibly plugged, the plumbing frame excludes the outlet rims, and the receiver surface is occluded by its shell.",
    ]


def lean_record(*parts: object) -> str:
    return "⟨" + ", ".join(str(part) for part in parts) + "⟩"


def world_term(geometry: Record, state: Record) -> str:
    return lean_record(
        state["triangle_height"],
        state["ring_height"],
        "." + state["link"],
        state["receiver_height_mm"],
        geometry["connector_highest_elevation"],
        0,
        lean_record(*(state["port_elevations"][p] for p in LETTERS)),
        geometry["opening_radius_mm"],
    )


def term(metrology: Record) -> str:
    water = metrology["water_bands_mm"]
    ports = metrology["port_center_bands_mm"]
    return lean_record(
        interval(water["triangle"]),
        interval(water["ring"]),
        "." + metrology["connected"],
        lean_record(*(interval(ports[p]) for p in LETTERS)),
        interval(metrology["opening_radius_band_mm"]),
    )


def verdict(world: str, letter: str, answer: str) -> str:
    claim = f"HighestWet {world} .{letter.lower()}"
    return claim if letter == answer else f"¬ ({claim})"


def exact_proofs(
    geometry: Record, answers: dict[str, str], _observed: Record
) -> list[str]:
    out = ["open WaterTransfer"]
    for variant, cases in geometry["states"].items():
        for name, state in cases.items():
            prefix = f"bench_{variant}" + (f"_{name}" if name != "base" else "")
            world = f"{prefix}_world"
            answer = score(state, geometry["opening_radius_mm"])
            if name == "base" and answer != answers[variant]:
                raise ValueError("The typed scene and archived score disagree.")
            out.extend(
                (
                    f"def {world} : World := {world_term(geometry, state)}",
                    theorem(f"{prefix}_equilibrium", f"Equilibrium {world}"),
                )
            )
            claims = [verdict(world, letter, answer) for letter in LETTERS]
            names = [f"{prefix}_world_option_{letter.lower()}" for letter in LETTERS]
            out.extend(
                theorem(label, claim)
                for label, claim in zip(names, claims, strict=True)
            )
            out.append(
                theorem(
                    f"{prefix}_{'gt' if name == 'base' else 'control'}",
                    " ∧ ".join(claims),
                    lean_record(*names),
                )
            )
    retained = {
        "omit_1": ("feed", "ports"),
        "omit_2": ("triangle", "ring", "ports"),
        "omit_3": ("triangle", "ring", "feed"),
    }
    for name, fields in retained.items():
        equalities = [
            f"bench_base_world.{field} = bench_base_{name}_world.{field}"
            for field in fields
        ]
        out.append(theorem(f"bench_base_{name}_retained", " ∧ ".join(equalities)))
    return out


def source_proofs(
    options: dict[str, str], answers: dict[str, str], data: Record
) -> list[str]:
    if options != CASE.options:
        raise ValueError("The four options must refer to the four observed colors.")
    out = []
    for variant, result in answers.items():
        measured = data["bench_metrology"][variant]
        if measured["answer"] != result:
            raise ValueError("The source intervals and exact scene disagree.")
        stem = f"bench_{variant}"
        observed = f"{stem}_seen"
        world = f"{stem}_world"
        sufficient = f"{stem}_separations"
        out.extend(
            (
                f"def {observed} : Evidence := {term(measured)}",
                theorem(
                    f"{stem}_world_conforms",
                    f"Admissible {observed} {world}",
                    "by\n  refine ⟨?_, ?_, by decide, ?_, ?_, by decide⟩\n"
                    "  · simp only [Interval.Contains]\n    decide\n"
                    "  · simp only [Interval.Contains]\n    decide\n"
                    "  · intro p\n    cases p <;> simp only [Interval.Contains] <;> decide\n"
                    "  · simp only [Interval.Contains]\n    decide",
                ),
                theorem(
                    f"{stem}_source_has_witness",
                    f"∃ w : World, Admissible {observed} w",
                    lean_record(world, f"{stem}_world_conforms"),
                ),
                theorem(sufficient, f"SourceBest {observed} .{result.lower()}"),
            )
        )
        winner = option_name(stem, result)
        for letter in (result, *(p for p in LETTERS if p != result)):
            name = option_name(stem, letter)
            signature = f"(w : World) (h : Admissible {observed} w) : {verdict('w', letter, result)}"
            body = (
                f"certifiesWinner h {sufficient}"
                if letter == result
                else f"fun bad => (by decide : (.{result.lower()} : Outlet) ≠ .{letter.lower()}) (uniqueWinner ({winner} w h) bad)"
            )
            out.append(f"theorem {name} {signature} :=\n  {body}\n#print axioms {name}")
        claims = " ∧ ".join(verdict("w", letter, result) for letter in LETTERS)
        proofs = lean_record(*(f"{option_name(stem, p)} w h" for p in LETTERS))
        out.append(
            theorem(
                f"{stem}_source",
                f"∀ w : World, Admissible {observed} w → {claims}",
                f"fun w h => {proofs}",
            )
        )
    return out


def labels(world: Record) -> dict[str, str]:
    return {variant: world["answers"][variant]["base"] for variant in VARIANTS}


RECIPE = Recipe(
    CASE.query,
    "bench",
    source,
    exact_proofs,
    check_geometry,
    labels,
    option_proofs=source_proofs,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
)

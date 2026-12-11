"""Check the optical witness and bind the same scene to all option proofs."""

from math import ceil, floor
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_021_library_sorter.case import CASE
from spatial_benchmark.dataset.cases.case_021_library_sorter.layout import (
    CAPTURES,
    COLORS,
    MOUTH_Y,
    MOUTHS,
    SIZE,
    TAB_HALF,
    World,
    drop_box,
    parts,
    state,
    verdict,
)
from spatial_benchmark.dataset.cases.case_021_library_sorter.verification.evidence import (
    source,
)
from spatial_benchmark.dataset.packets.originals import VARIANTS
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import interval, theorem
from spatial_benchmark.verification.recipe import Recipe


def check_geometry(geometry: Record, world: Record) -> list[str]:
    if geometry != CASE.layout() or world["authored_layout"] != geometry:
        raise ValueError(
            "The frozen sorter configuration disagrees with the checked render."
        )
    rows = {(row["variant"], row["view"]): row for row in world["captures_inspected"]}
    expected = {(c.variant, c.view.id) for c in CASE.captures(world["stage"])}
    if len(world["captures_inspected"]) != len(rows) or set(rows) != expected:
        raise ValueError(
            "The camera, positive-intervention, or omission records are incomplete."
        )
    for (variant, view), row in rows.items():
        key, role = CAPTURES[view]
        current = state(variant, key)
        f = row["data"]
        positive = role in (2, 3) and current.tab == (-1900 if role == 2 else 1900)
        if (
            f["role"] != role
            or f["state"] != key
            or f["selected_mm"] != current.tab
            or f["expected_positive"] != positive
            or f["sampled_tab_rays"] != 27
            or f["clear_rim_rays"] != (20 if role == 4 else 0)
            or f["native_size"] != list(SIZE)
            or f["visible_tab_rays"] != (27 if positive else 0)
            or f["unobstructed_drop_box_mm"] != list(map(list, drop_box(current)))
            or row["camera"]["matrix_world"]
            != rows["base", role]["camera"]["matrix_world"]
            or row["camera"]["lens_mm"] != rows["base", role]["camera"]["lens_mm"]
        ):
            raise ValueError(
                f"An optical or swept-box receipt is inconsistent for {variant}/{view}."
            )
        if positive:
            u, v = f["tab_bounds_px"]
            if not (
                5 < u[0] < u[1] < SIZE[0] - 5
                and 5 < v[0] < v[1] < SIZE[1] - 5
                and u[1] - u[0] > 40
                and v[1] - v[0] > 50
            ):
                raise ValueError(
                    "The required visible candidate cannot be checked at native scale."
                )
        elif role in (2, 3) and any(
            not tag.startswith("witness notch") for tag in f["marks"]["notch_hits"]
        ):
            raise ValueError(
                "The negative aperture record lost its tangible matching witness."
            )
    answers = {
        variant: {key: verdict(state(variant, key)) for key in members}
        for variant, members in geometry["states"].items()
    }
    if answers != world["answers"]:
        raise ValueError("The recorded labels differ from the exact tray geometry.")
    return [
        "Identical calibrated cameras in original and matched controls.",
        "Both governed end stop tabs have 27 surface ray hits in matched positive controls and zero direct tab hits in the selected originals.",
        "Empty source recesses retain their one-cut or three-cut fixed witness plates.",
        "Evaluated solids and independent books, carts, and panels leave the entire release-to-floor swept token box clear.",
    ]


def group(*items: object) -> str:
    return "⟨" + ", ".join(str(item) for item in items) + "⟩"


def match_type(cases: dict[str, str]) -> str:
    return (
        "(fun choice => match choice with "
        + " ".join(f"| .{label.lower()} => {value}" for label, value in cases.items())
        + ")"
    )


def world_term(current: World) -> str:
    sites = (".near", ".middle", ".far")
    site = sites[current.stops.index(current.tab)]
    mouths = {
        p: group(x0, x1, *MOUTH_Y)
        for (x0, x1), p in zip(MOUTHS, current.trays, strict=True)
    }
    return group(site, current.tab, 1450, match_type(mouths))


def solids_term(current: World) -> str:
    parts_mm = (
        group(
            *(
                end(value)
                for lo, hi in zip(part.lo, part.hi, strict=True)
                for end, value in ((floor, lo), (ceil, hi))
            )
        )
        for part in parts(current)
        if part.name != "tray floor"
    )
    return "[" + ", ".join(parts_mm) + "]"


def verdict_for(label: str, world: str, winner: str) -> str:
    proposition = f"catches {world} .{label.lower()}"
    return proposition if label == winner else f"¬ ({proposition})"


def exact_proofs(
    geometry: Record, answers: dict[str, str], _source: Record
) -> list[str]:
    out = ["open LibrarySorter", "set_option maxHeartbeats 8000000"]
    for variant, members in geometry["states"].items():
        for key in members:
            current = state(variant, key)
            prefix = f"sorter_{variant}" + (f"_{key}" if key != "base" else "")
            name = f"{prefix}_world"
            solids = f"{prefix}_solids"
            winner = verdict(current)
            if key == "base" and winner != answers[variant]:
                raise ValueError(
                    "Exact tray geometry and archived answer have diverged."
                )
            out.extend(
                (
                    f"def {name} : World := {world_term(current)}",
                    f"def {solids} : List Solid := {solids_term(current)}",
                    theorem(
                        f"{prefix}_clear_drop", f"clearSweep {name} {solids} = true"
                    ),
                )
            )
            claims = [verdict_for(p, name, winner) for p in COLORS]
            names = [f"{prefix}_exact_{p.lower()}" for p in COLORS]
            out.extend(
                theorem(proof, claim)
                for proof, claim in zip(names, claims, strict=True)
            )
            out.append(
                theorem(
                    f"{prefix}_{'gt' if key == 'base' else 'control'}",
                    " ∧ ".join(claims),
                    group(*names),
                )
            )
    return out


def source_proofs(
    options: dict[str, str], answers: dict[str, str], data: Record
) -> list[str]:
    if options != COLORS:
        raise ValueError("The labels need to refer to the same four tray colors.")
    out = []
    for variant, winner in answers.items():
        observed = data["metrology"][variant]
        prefix = f"sorter_{variant}"
        evidence = f"{prefix}_evidence"
        exact_world = f"{prefix}_world"
        stops = observed["stop_bands_mm"]
        if winner != observed["answer"]:
            raise ValueError("The RGB source judgment differs from the exact outcome.")
        poses = observed["mouth_edge_bands_mm"]
        mouths = match_type(
            {
                p: group(
                    *(
                        interval(poses[p][side])
                        for side in ("left", "right", "front", "back")
                    )
                )
                for p in COLORS
            }
        )
        out.append(
            f"def {evidence} : Evidence := {group(interval(stops[1]), interval(observed['release_y_mm']), mouths, 'false', 'false')}"
        )
        for eye, band, known in (("east", stops[0], -1900), ("west", stops[2], 1900)):
            half = max(abs(coord - known) for coord in band) + TAB_HALF
            out.extend(
                (
                    theorem(
                        f"{prefix}_{eye}_coverage",
                        f"clearAcrossAperture .{eye} ({known}) {half} = true",
                    ),
                    theorem(
                        f"{prefix}_{eye}_empty",
                        f"{evidence}.{eye}ShowsTab = false",
                        "rfl",
                    ),
                )
            )
        out.extend(
            (
                theorem(
                    f"{prefix}_world_conforms",
                    f"Admissible {evidence} {exact_world}",
                    "by\n  refine ⟨?_, ?_, ?_, ?_, ?_⟩\n"
                    "  · intro near; simp [World.site, " + exact_world + "] at near\n"
                    "  · intro far; simp [World.site, " + exact_world + "] at far\n"
                    "  · intro _; unfold Interval.Contains; decide\n"
                    "  · unfold Interval.Contains; decide\n"
                    "  · intro p; cases p <;> simp only [MouthFits, Interval.Contains] <;> decide",
                ),
                theorem(
                    f"{prefix}_source_has_witness",
                    f"∃ w : World, Admissible {evidence} w",
                    group(exact_world, f"{prefix}_world_conforms"),
                ),
            )
        )
        verdicts = []
        for p in COLORS:
            claim = verdict_for(p, "w", winner)
            verdicts.append(claim)
            method = "confirmsCatch" if p == winner else "confirmsMiss"
            check = "SourceCatches" if p == winner else "SourceMisses"
            support = f"{prefix}_test_{p.lower()}"
            name = option_name(prefix, p)
            out.append(theorem(support, f"{check} {evidence} .{p.lower()}"))
            out.append(
                f"theorem {name} (w : World) (h : Admissible {evidence} w) : {claim} :=\n"
                f"  {method} h {prefix}_east_empty {prefix}_west_empty {support}\n#print axioms {name}"
            )
        proof = group(*(f"{option_name(prefix, p)} w h" for p in COLORS))
        out.append(
            theorem(
                f"{prefix}_source",
                f"∀ w : World, Admissible {evidence} w → {' ∧ '.join(verdicts)}",
                f"fun w h => {proof}",
            )
        )
    return out


def labels(world: Record) -> dict[str, str]:
    return {variant: world["answers"][variant]["base"] for variant in VARIANTS}


RECIPE = Recipe(
    CASE.query,
    "sorter",
    source,
    exact_proofs,
    check_geometry,
    labels,
    option_proofs=source_proofs,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
)

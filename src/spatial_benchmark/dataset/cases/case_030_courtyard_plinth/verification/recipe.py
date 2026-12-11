"""Bind the checked cabinet height and full horizontal-ray certificates."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_030_courtyard_plinth.case import CASE
from spatial_benchmark.dataset.cases.case_030_courtyard_plinth.layout import (
    LETTERS,
    SHADE,
    STATE_NAMES,
    WORLDS,
    answer,
    body_y,
    source_for_view,
    state_for_view,
    station,
    targets,
)
from spatial_benchmark.dataset.cases.case_030_courtyard_plinth.verification.evidence import (
    source,
    visibility,
)
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe


def labels(world: Record) -> dict[str, str]:
    return {name: world["answers"][name] for name in ("base", "twin")}


def check_geometry(layout: Record, world: Record) -> list[str]:
    if (
        layout != CASE.layout()
        or layout != world["authored_layout"]
        or world["stage"] != "dressed"
        or not world["extra_clutter"]
    ):
        raise ValueError(
            "The source scene and dressed mesh receipt must use the same courtyard geometry."
        )
    if world["answers"] != {state: answer(state) for state in STATE_NAMES}:
        raise ValueError(
            "The archived outcomes do not reproduce the four physical queries."
        )
    rows = {(row["variant"], row["view"]): row for row in world["captures"]}
    if set(rows) != {(c.variant, c.view.id) for c in CASE.captures("dressed")} or len(
        rows
    ) != len(world["captures"]):
        raise ValueError("The physical omission or selected camera pool is incomplete.")

    z = layout["viewing_height"]
    cabinet = layout["plinth"]
    expected_z = [cabinet["lower_z"], cabinet["height"]]
    if not expected_z[0] < z < expected_z[1]:
        raise ValueError(
            "The opaque walls must extend continuously through the common viewing height."
        )

    for (variant, view), row in rows.items():
        original, state = source_for_view(view), state_for_view(view, variant)
        diagnostics = row["findings"]
        spec = layout["camera_pool"][str(original)]
        if (
            diagnostics["view"] != original
            or diagnostics["state"] != state
            or diagnostics["size_px"] != spec["size"]
            or abs(diagnostics["ortho_width"] - spec["ortho_width"]) > 0.0001
            or row["camera"]["matrix_world"]
            != rows["base", original]["camera"]["matrix_world"]
        ):
            raise ValueError(
                "A source or its matched RGB alternate changes the optic chart."
            )
        if original == 1:
            expected = [cabinet["x"], list(body_y(state, old=False)), expected_z]
            if (
                diagnostics["wall_bounds_mm"] != expected
                or diagnostics["wall_face_material"] != "cabinet"
                or diagnostics["shaft_hit"] != "Wood underside inset"
                or diagnostics["old_ray_hits"]
                != {letter: letter == answer(state) for letter in LETTERS}
                or diagnostics["shoe_to_outline_px"] > 1
                or any(
                    hit != f"Shoe {name}"
                    for name, hit in diagnostics["shoe_hits"].items()
                )
            ):
                raise ValueError(
                    "The evaluated plinth or tipped view does not preserve the approved rigid geometry."
                )
            continue
        expected_excluded = {
            2: {"station", "targets"},
            3: {"traces", "targets"},
            4: {"traces", "station"},
        }[original]
        if (
            set(diagnostics["excluded"]) != expected_excluded
            or min(diagnostics["excluded"].values()) < 10
        ):
            raise ValueError("A different courtyard source reveals another pose clue.")
        if original in (2, 3) and diagnostics["mark_to_ground_px"] > 1:
            raise ValueError(
                "The footprint or socket is too high for its ground calibration."
            )
        if original == 2 and any(
            hit != f"Impression center {name}"
            for name, hit in diagnostics["feature_hits"].items()
        ):
            raise ValueError("A shoe impression is hidden in the empty bay view.")
        if original == 3 and diagnostics["feature_hits"] != {
            "eye": "Round black eye socket"
        }:
            raise ValueError("The center of the specified black socket is not visible.")
        if original == 4:
            hues = dict(zip(LETTERS, SHADE, strict=True))
            if WORLDS[state]["target_swap"]:
                hues["C"], hues["D"] = hues["D"], hues["C"]
            if (
                diagnostics["target_elevations_mm"] != {letter: z for letter in LETTERS}
                or diagnostics["feature_hits"]
                != {letter: f"Target head {letter}" for letter in LETTERS}
                or diagnostics["target_materials"] != hues
                or diagnostics["base_to_ground_px"] > 2
            ):
                raise ValueError(
                    "A colored head's location or height contradicts the source interpretation."
                )
    return [
        "Same camera poses, frame sizes and scales in the selected and omission recordings",
        "Visible separate shoes and rigid vertical side shell through the common viewing height",
        "All four exact horizontal rays audited against the upright cabinet's evaluated mesh",
        "Floor trace and socket center rays, head rays, and frustum exclusion of the other task clues",
        "Equal-height heads, physical colors, and bounded planimetric projection of the foot ferrules",
    ]


def tuple_term(*values: str | int) -> str:
    return "⟨" + ", ".join(map(str, values)) + "⟩"


def bands(intervals: list[list[int]]) -> str:
    return tuple_term(*(tuple_term(*b) for b in intervals))


def by_pick(values: dict[str, str]) -> str:
    return (
        "(fun p => match p with "
        + " ".join(f"| .{k.lower()} => {val}" for k, val in values.items())
        + ")"
    )


def option(p: str, letter: str, winner: str) -> str:
    predicate = f"Blocks {p} .{letter.lower()}"
    return predicate if letter == winner else f"¬ ({predicate})"


def bounds_term(shell: Record, ray_bounds: Record) -> str:
    opts = ray_bounds["choices"]
    full = by_pick({k: tuple_term(*row["whole_slab_y"]) for k, row in opts.items()})
    sample = by_pick({k: tuple_term(*row["witness_y"]) for k, row in opts.items()})
    return tuple_term(
        bands(shell["outer"]),
        bands(shell["inner"]),
        ray_bounds["x_witness"],
        full,
        sample,
    )


def world_term(state: str) -> str:
    eye_x, eye_y = station(state)
    params = {}
    for letter, (x, y) in targets(state).items():
        span = x - eye_x
        m = y - eye_y
        b = span * eye_y - m * eye_x
        params[letter] = tuple_term(m, b, span, "by decide")
    return tuple_term(
        f"fun x y => Courtyard.Box.covers {bands([CASE.layout()['plinth']['x'], list(body_y(state))])} x y",
        by_pick(params),
    )


def verify_consistency(stem: str, witness: str, data: str) -> str:
    expansions = f"[{witness}, {data}, Courtyard.Box.covers, Courtyard.Band.covers, Courtyard.Trace.atX, Courtyard.integer]"
    tactic = (
        "by\n  constructor\n"
        f"  · intro x y h; have dx := x.pos; have dy := y.pos; simp only {expansions} at h ⊢; omega\n"
        f"  · intro x y h; have dx := x.pos; have dy := y.pos; simp only {expansions} at h ⊢; omega\n"
        f"  · intro p x h; have dx := x.pos; cases p <;> simp only {expansions} at h ⊢ <;> omega\n"
        "  · intro p; cases p <;> decide"
    )
    return theorem(stem, f"Admissible {data} {witness}", tactic)


def verdict_lemmas(
    stem: str, subject: str, data: str, winner: str, universal: bool
) -> tuple[list[str], list[str]]:
    terms, names = [], []
    for letter in LETTERS:
        pick = f".{letter.lower()}"
        fit = letter == winner
        scope = "source" if universal else "world"
        separates = f"{stem}_{scope}_margin_{letter.lower()}"
        terms.append(theorem(separates, f"{'Fits' if fit else 'Avoids'} {data} {pick}"))
        proof = "Courtyard.obstructed" if fit else "Courtyard.clear"
        if universal:
            name = option_name(stem, letter)
            statement = f"∀ w, Admissible {data} w → {option('w', letter, winner)}"
            body = f"by intro w h; exact {proof} h {separates}"
        else:
            name = f"{stem}_world_option_{letter.lower()}"
            statement = option(subject, letter, winner)
            body = f"{proof} {stem}_fits {separates}"
        terms.append(theorem(name, statement, body))
        names.append(name)
    return terms, names


def exact_proofs(layout: Record, outcomes: dict[str, str], seen: Record) -> list[str]:
    pad_matrix = [pad["center"] for pad in layout["plinth"]["pads"]]
    edge = layout["plinth"]
    source_basis = [tuple_term(x, -y) for x, y in pad_matrix]
    floor_basis = [tuple_term(x, y) for x, y in pad_matrix]
    out = [
        "open Courtyard",
        theorem(
            "plinth_upright_shell_height",
            f"({edge['lower_z']} : Int) < {layout['viewing_height']} ∧ ({layout['viewing_height']} : Int) < {edge['height']}",
        ),
        theorem(
            "plinth_distinct_shoes_register",
            f"[{', '.join(source_basis)}].map fromBelow = [{', '.join(floor_basis)}]",
        ),
        theorem(
            "plinth_handed_rotation_disagrees",
            "det "
            + " ".join(source_basis[:3])
            + " < 0 ∧ 0 < det "
            + " ".join(floor_basis[:3]),
        ),
    ]
    for state in STATE_NAMES:
        name = f"plinth_{state}"
        w, observed = f"{name}_world", f"{name}_exact"
        bounds = [layout["plinth"]["x"], list(body_y(state))]
        shell = {"outer": bounds, "inner": bounds}
        eye = tuple((v, v) for v in station(state))
        points = {
            letter: tuple((v, v) for v in xy) for letter, xy in targets(state).items()
        }
        ray = visibility(eye, points, shell)
        result = answer(state)
        if ray["answer"] != result or (state in outcomes and outcomes[state] != result):
            raise ValueError("The exact sightlines and archived answer disagree.")
        out.extend(
            (
                f"def {w} : Courtyard.Scene := {world_term(state)}",
                f"def {observed} : Courtyard.Evidence := {bounds_term(shell, ray)}",
                verify_consistency(f"{name}_fits", w, observed),
            )
        )
        options, names = verdict_lemmas(name, w, observed, result, universal=False)
        out.extend(options)
        out.append(
            theorem(
                f"{name}_gt",
                " ∧ ".join(option(w, letter, result) for letter in LETTERS),
                tuple_term(*names),
            )
        )
    return out


def source_proofs(
    options: dict[str, str], outcomes: dict[str, str], seen: Record
) -> list[str]:
    if options != CASE.options:
        raise ValueError("The four colors must identify their surveyed heads.")
    out = []
    for variant, source_data in seen["readings"].items():
        result = outcomes[variant]
        if source_data["answer"] != result:
            raise ValueError("The source bounds and archived geometry disagree.")
        stem = f"plinth_{variant}"
        source_name = f"{stem}_seen"
        witness = f"{stem}_world"
        out.extend(
            (
                f"def {source_name} : Courtyard.Evidence := {bounds_term(source_data, source_data)}",
                verify_consistency(f"{stem}_world_conforms", witness, source_name),
                theorem(
                    f"{stem}_source_has_witness",
                    f"∃ w, Admissible {source_name} w",
                    tuple_term(witness, f"{stem}_world_conforms"),
                ),
            )
        )
        options, names = verdict_lemmas(stem, "w", source_name, result, universal=True)
        out.extend(options)
        result_term = " ∧ ".join(option("w", letter, result) for letter in LETTERS)
        out.append(
            theorem(
                f"{stem}_source",
                f"∀ w, Admissible {source_name} w → {result_term}",
                "by intro w h; exact " + tuple_term(*(f"{name} w h" for name in names)),
            )
        )
    return out


RECIPE = Recipe(
    CASE.query,
    "plinth",
    source,
    exact_proofs,
    check_geometry,
    labels,
    option_proofs=source_proofs,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
)

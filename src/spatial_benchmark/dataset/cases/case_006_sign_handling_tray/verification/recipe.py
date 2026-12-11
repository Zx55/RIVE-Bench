"""Bind rendered geometry, actual source bounds and a single Lean instance."""

from fractions import Fraction
from math import dist, prod
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_006_sign_handling_tray.case import CASE
from spatial_benchmark.dataset.cases.case_006_sign_handling_tray.layout import (
    CAPTURES,
    answer,
    project_center,
)
from spatial_benchmark.dataset.cases.case_006_sign_handling_tray.verification.evidence import (
    SCALE,
    source,
)
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe


def labels(world: Record) -> dict[str, str]:
    return world["answers"]


def check_evaluated_sign(geometry: Record, findings: Record, view: int) -> None:
    sign = geometry["sign"]
    front = findings["sign_front_world"]
    a, b, c = (front[i] for i in (0, 1, 4))
    dx = [(bb - aa) / 1.4 for aa, bb in zip(a, b, strict=True)]
    dy = [cc - aa for aa, cc in zip(a, c, strict=True)]
    if abs(dist(a, b) - 1.4) > 1e-5 or abs(dist(a, c) - 1) > 1e-5:
        raise ValueError("The evaluated sign width or height changed.")

    ballast = findings["ballast_geometry"]
    relative = [
        value - anchor
        for value, anchor in zip(ballast["center_world_m"], a, strict=True)
    ]
    weights = sign["shell_kg"], sign["ballast_kg"]
    if abs(prod(ballast["size_m"]) * sign["ballast_density_kg_m3"] - weights[1]) > 1e-4:
        raise ValueError("The evaluated steel plate must have the authored mass.")
    ballast_local = [
        1000 * sum(d * q for d, q in zip(relative, axis, strict=True))
        for axis in (dx, dy)
    ]
    mass = [
        (shell * weights[0] + ballast * weights[1]) / sum(weights)
        for shell, ballast in zip(sign["shell_center"], ballast_local, strict=True)
    ]
    if (
        dist(mass, [float(Fraction(value)) for value in findings["world"]["center"]])
        > 0.01
    ):
        raise ValueError(
            "The rendered enclosure and ballast do not realize the certified center."
        )

    if view < 3:
        px, py = sign["pivots"][view - 1]
        gravity = [
            x * (mass[0] - px) + y * (mass[1] - py) for x, y in zip(dx, dy, strict=True)
        ]
        if max(abs(gravity[0]), abs(gravity[1])) > 0.01 or gravity[2] >= 0:
            raise ValueError("The evaluated pivot-to-center vector is not downward.")
    else:
        x, y = project_center(findings["world"])
        evaluated = [(1000 * a[i] + dx[i] * mass[0] + dy[i] * mass[1]) for i in (0, 1)]
        if dist(evaluated, [float(x), float(y)]) > 0.01:
            raise ValueError(
                "The evaluated level dry fit does not project to the certified tray point."
            )


def check_geometry(geometry: Record, world: Record) -> list[str]:
    if geometry != CASE.layout() or geometry != world["authored_layout"]:
        raise ValueError(
            "The frozen camera and metric fixture disagree with the renderer."
        )
    states = geometry["states"]
    if {variant: answer(rows["base"]) for variant, rows in states.items()} != labels(
        world
    ):
        raise ValueError("The archived outcomes disagree with the fixture.")
    inspected = world["captures_inspected"]
    rows = {(row["variant"], row["view"]): row for row in inspected}
    expected = {
        (capture.variant, capture.view.id) for capture in CASE.captures(world["stage"])
    }
    if len(rows) != len(inspected) or set(rows) != expected:
        raise ValueError("The camera receipt is incomplete or has repeated views.")

    for (variant, view), row in rows.items():
        intervention, original = CAPTURES[view]
        findings = row["findings"]
        standard = rows[("base", original)]["camera"]
        if (
            findings["world"] != states[variant][intervention]
            or findings["state"] != intervention
            or findings["original"] != original
            or row["camera"]["matrix_world"] != standard["matrix_world"]
            or row["camera"]["lens_mm"] != standard["lens_mm"]
        ):
            raise ValueError("The evaluated camera, state, or source roles changed.")
        if original < 4:
            if findings["ballast_samples_behind_enamel"] != 8:
                raise ValueError("A ballast vertex is not behind the opacity guard.")
            check_evaluated_sign(geometry, findings, original)
        if original < 3 and findings["cord_sample_objects"] != ["Red plumb cord"] * 4:
            raise ValueError("The required cue is obscured.")
        if original == 3 and findings["hidden_socket_field_rays"] != 54:
            raise ValueError("The sign fails to cover the full socket field.")
        if original == 4 and len(findings["visible_socket_center_objects"]) != 12:
            raise ValueError("The empty tray does not expose all twelve rail sockets.")

    for variant in ("base", "twin"):
        x, y = project_center(states[variant]["base"])
        start, end = geometry["tray"]["rail_endpoints_y"]
        if not start < y < end or not 0 < x < geometry["tray"]["width"]:
            raise ValueError(
                "The mass projection must meet the finite tray and rail spans."
            )

    return [
        "Pairwise pinhole camera matrices and focal lengths agree across states.",
        "Artwork-side enamel occludes every sampled ballast vertex.",
        "The evaluated ballast mass, gravity vector, and loaded center projection match the typed world.",
        "Both red cord traces have an unobstructed sampled vertical span.",
        "The dry fit covers sampled rails and label fields in both inserts.",
        "The open views show 12 socket recess centers each.",
    ]


def lean_tuple(*fields: object) -> str:
    return "⟨" + ", ".join(str(field) for field in fields) + "⟩"


def interval(edges: list[int]) -> str:
    return lean_tuple(*edges)


def units(value: int | str | Fraction) -> int:
    scaled = Fraction(value) * SCALE
    if scaled.denominator != 1:
        raise ValueError("A metric world value exceeds the fixed point resolution.")
    return scaled.numerator


def world_term(state: Record) -> str:
    ox = state["position"]["origin"][0]
    sign = state["position"]["direction"]
    return lean_tuple(
        lean_tuple(*map(units, state["center"])),
        units(ox),
        "true" if sign == -1 else "false",
        0,
        units(ox + 1210 * sign),
        units(ox + 214 * sign),
        lean_tuple(*map(units, state["bases"])),
    )


def evidence_term(reading: Record) -> str:
    # Round the combined source band outward after rounding each input band.
    lo = (5 * reading["line_one"][0] - reading["line_two"][1]) // 7
    hi = -((reading["line_two"][0] - 5 * reading["line_one"][1]) // 7)
    return lean_tuple(
        interval(reading["line_one"]),
        interval(reading["line_two"]),
        interval([lo, hi]),
        interval(reading["origin"]),
        interval(reading["drift"]),
        interval(reading["clip_x"]),
        interval(reading["diamond_x"]),
        lean_tuple(*(interval(reading["rails"][str(i)]) for i in range(1, 7))),
    )


def verdict(witness: str, letter: str, result: str) -> str:
    claim = f"Between {witness} .{letter.lower()}"
    return claim if letter in result else f"¬ ({claim})"


def exact_proofs(
    geometry: Record, outcomes: dict[str, str], _source: Record
) -> list[str]:
    terms = ["open SignTray"]
    for variant, states in geometry["states"].items():
        for intervention, state in states.items():
            stem = f"tray_{variant}"
            if intervention != "base":
                stem += f"_{intervention}"
            witness = f"{stem}_world"
            result = answer(state)
            if intervention == "base" and result != outcomes[variant]:
                raise ValueError(
                    "The exact numeric solution disagrees with the archived answer."
                )
            terms.append(f"def {witness} : World := {world_term(state)}")
            terms.append(
                theorem(
                    f"{stem}_world_x",
                    f"trayX {witness} = {units(project_center(state)[0])}",
                )
            )
            verdicts = [verdict(witness, letter, result) for letter in "ABCD"]
            names = [f"{stem}_world_option_{letter.lower()}" for letter in "ABCD"]
            terms.extend(
                theorem(name, claim)
                for name, claim in zip(names, verdicts, strict=True)
            )
            suffix = "gt" if intervention == "base" else "control"
            terms.append(
                theorem(f"{stem}_{suffix}", " ∧ ".join(verdicts), lean_tuple(*names))
            )
    terms.extend(
        (
            theorem(
                "tray_nominal_plumbs",
                f"lineOne tray_base_world.center = {units(920)} ∧ "
                f"83 * tray_base_world.center.y - 33 * tray_base_world.center.x = {units(24160)}",
            ),
            theorem(
                "tray_unique_plumb_intersection",
                f"∀ p : SignTray.Point, lineOne p = {units(920)} → 83 * p.y - 33 * p.x = {units(24160)} → "
                "p.x = tray_base_world.center.x ∧ p.y = tray_base_world.center.y",
                "by intro p one two; simp only [tray_base_world] ; unfold lineOne at one; omega",
            ),
            theorem(
                "tray_omit_one_retains_right_ray",
                f"83 * tray_base_omit_1_world.center.y - 33 * tray_base_omit_1_world.center.x = {units(24160)}",
            ),
            theorem(
                "tray_omit_two_retains_left_ray",
                f"lineOne tray_base_omit_2_world.center = {units(920)}",
            ),
            theorem(
                "tray_omit_three_retains_center",
                "tray_base_omit_3_world.center = tray_base_world.center",
            ),
            theorem(
                "tray_omit_four_retains_pose",
                "trayX tray_base_omit_4_world = trayX tray_base_world",
            ),
        )
    )
    return terms


def source_proofs(
    options: dict[str, str], outcomes: dict[str, str], observed: Record
) -> list[str]:
    if options != CASE.options:
        raise ValueError("Options must identify the four rail pairs.")
    terms = []
    for variant, reading in observed["readings"].items():
        result = reading["answer"]
        if result != outcomes[variant]:
            raise ValueError("The measured and authored verdicts disagree.")
        stem = f"tray_{variant}"
        seen, witness = f"{stem}_seen", f"{stem}_world"
        center, pose, admitted = (
            f"{stem}_center_band",
            f"{stem}_pose_band",
            f"{stem}_world_conforms",
        )
        terms.extend(
            (
                f"def {seen} : Evidence := {evidence_term(reading)}",
                theorem(center, f"CenterBand {seen}"),
                theorem(pose, f"PoseBand {seen}"),
                theorem(
                    admitted,
                    f"Admissible {seen} {witness}",
                    "by\n  refine ⟨by decide, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩"
                    "\n  all_goals first | (unfold Interval.Contains; decide) | "
                    "(intro rail; cases rail <;> unfold Interval.Contains <;> decide)",
                ),
                theorem(
                    f"{stem}_source_has_witness",
                    f"∃ w, Admissible {seen} w",
                    lean_tuple(witness, admitted),
                ),
            )
        )
        names = []
        for letter in "ABCD":
            pick = f".{letter.lower()}"
            accepted = letter in result
            separated = f"{stem}_separated_{letter.lower()}"
            terms.append(
                theorem(
                    separated, f"{'Inside' if accepted else 'Outside'} {seen} {pick}"
                )
            )
            name = option_name(stem, letter)
            names.append(name)
            lemma = "sourceInside" if accepted else "sourceOutside"
            terms.append(
                theorem(
                    name,
                    f"∀ w, Admissible {seen} w → {verdict('w', letter, result)}",
                    f"by intro w h; exact {lemma} h {center} {pose} {pick} {separated}",
                )
            )
        terms.append(
            theorem(
                f"{stem}_source",
                f"∀ w, Admissible {seen} w → "
                + " ∧ ".join(verdict("w", letter, result) for letter in "ABCD"),
                "by intro w h; exact " + lean_tuple(*(f"{name} w h" for name in names)),
            )
        )
    return terms


RECIPE = Recipe(
    query=CASE.query,
    prefix="tray",
    source=source,
    proofs=exact_proofs,
    check_geometry=check_geometry,
    labels=labels,
    option_proofs=source_proofs,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
    multiple_select=True,
)

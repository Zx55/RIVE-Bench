"""Lean certificate generation for exact worlds and native source bounds."""

from math import dist
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_027_garden_camera_survey.case import CASE
from spatial_benchmark.dataset.cases.case_027_garden_camera_survey.layout import (
    EXPECTED,
    FILM_WIDTH,
    OPTIONS,
    RIM_Z,
    SIGHT_Z,
    TRELLIS_TOP_Z,
    WALL_FACES,
    geometry,
    role_for,
    world_name,
)
from spatial_benchmark.dataset.cases.case_027_garden_camera_survey.verification.evidence import (
    source,
)
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe

NAMES = {
    "base": "garden_base",
    "omit-1": "garden_twin",
    "omit-2": "garden_omit_2",
    "omit-3": "garden_omit_3",
    "omit-4": "garden_omit_4",
}
NORMALS = {1: (0, 1, 0), 2: (-1, 0, 0), 3: (0, 0, -1), 4: (0, 1, 0)}
OBS_FIELDS = {1: "rimX", 2: "rimY", 3: "mounts", 4: "openings"}


def mesh_verdict(captures: Record, layout: Record) -> None:
    for state, row in captures.items():
        spec = layout["worlds"][state]
        if list(row) != list(OPTIONS):
            raise ValueError("Mesh audit lost or permuted a declared camera mount.")
        for option, verdict in row.items():
            same_bay = len(set(verdict["corner_opens"])) == 1
            if (
                len(verdict["corner_opens"]) != 4
                or len(verdict["first_hits"]) != 5
                or verdict["one_bay"]
                != (same_bay and verdict["corner_opens"][0] is not None)
                or verdict["one_bay"] != (option in spec["answer"])
            ):
                raise ValueError(
                    "Actual query rays no longer support the exact option verdict."
                )
            for hit, covered in zip(
                verdict["first_hits"],
                [*verdict["corner_opens"], verdict["center_opens"]],
                strict=True,
            ):
                if bool(hit) == bool(covered):
                    raise ValueError(
                        "Trellis mesh blocking disagrees with the matching opening."
                    )


def check_geometry(layout: Record, world: Record) -> list[str]:
    if layout != geometry() or world["layout"] != layout:
        raise ValueError("The frozen geometry and Blender geometry diverged.")
    if not 0 < RIM_Z < SIGHT_Z < TRELLIS_TOP_Z or SIGHT_Z - RIM_Z != 50:
        raise ValueError(
            "The four imaginary targets and lenses require a common clear height."
        )
    captures = {(r["variant"], r["view"]): r for r in world["captures"]}
    required = {(cap.variant, cap.view.id) for cap in CASE.captures(world["stage"])}
    if set(captures) != required or len(captures) != len(world["captures"]):
        raise ValueError("Missing or duplicate capture records.")
    if set(world["query_mesh"]) != set(layout["worlds"]):
        raise ValueError("Matched worlds did not all get physical ray sweeps.")
    mesh_verdict(world["query_mesh"], layout)

    for (variant, image), entry in captures.items():
        role = role_for(image)
        finding = entry["findings"]
        if (
            finding["world"] != world_name(variant, image)
            or finding["role"] != role
            or finding["projection"] != "ORTHO"
            or finding["trellis_outside_view_culled"] != (role in (1, 3))
            or finding["width_m"] != FILM_WIDTH
            or dist(finding["camera_axis"], NORMALS[role]) > 1e-6
            or entry["camera"]["matrix_world"]
            != captures["base", role]["camera"]["matrix_world"]
        ):
            raise ValueError("A source capture uses another camera or world.")
        if role == 3 and finding["fence_front_center_row_px"][1] >= 0:
            raise ValueError("The mount chart must exclude the trellis face.")

    return [
        "The two registered orthographic side captures reach both endpoints of their own terracotta rim silhouette through an open hatch.",
        "The mount chart sees four actual gold caps and crops away the trellis and the bed. The trellis elevation hides the four mount centers and blocks the planter behind closed shutters.",
        "The modeled query eyes and imaginary target corners have the same height, 50 mm above the rim. Mesh ray sweeps include all four corner paths per mount and a center-only control.",
        "All five modeled state answers agree with the inspected opaque mesh hits. Color trim stays outside the two opening spans and physical faces lie within the declared slab.",
    ]


def band(values: list[int] | tuple[int, int]) -> str:
    return f"⟨{values[0]}, {values[1]}⟩"


def rec(*values: object) -> str:
    return "⟨" + ", ".join(map(str, values)) + "⟩"


def lookup(values: list[str]) -> str:
    result = values[-1]
    for index in range(len(values) - 2, -1, -1):
        result = f"if i = {index} then {values[index]} else {result}"
    return "(fun i => " + result + ")"


def boolean_lookup(values: list[str]) -> str:
    return f"(fun | false => {values[0]} | true => {values[1]})"


def world_term(value: Record) -> str:
    return rec(
        band(value["east"]),
        band(value["north"]),
        lookup([band(v) for v in value["cameras"]]),
        lookup([band(v) for v in value["openings"]]),
        *WALL_FACES,
    )


def observation_term(entry: Record) -> str:
    return rec(
        boolean_lookup([band(v) for v in entry["rim_east_endpoint_bands_mm"]]),
        boolean_lookup([band(v) for v in entry["rim_north_endpoint_bands_mm"]]),
        lookup([rec(band(x), band(y)) for x, y in entry["mount_center_bands_mm"]]),
        lookup([rec(band(a), band(b)) for a, b in entry["opening_side_bands_mm"]]),
        "⟨-100, 100⟩",
    )


def option(world: str, letter: str, answer: str) -> str:
    positive = f"sees {world} {list(OPTIONS).index(letter)}"
    return positive if letter in answer else f"¬ {positive}"


def conjunction(world: str, answer: str) -> str:
    return " ∧ ".join(option(world, k, answer) for k in OPTIONS)


def world_proofs(
    layout: Record, answers: dict[str, str], _evidence: Record
) -> list[str]:
    if answers != {"base": EXPECTED["base"], "twin": EXPECTED["omit-1"]}:
        raise ValueError("The public/paired proof labels changed after authoring.")
    proof = ["open GardenSurvey", "set_option maxHeartbeats 0"]
    for key, entry in layout["worlds"].items():
        stem, expected = NAMES[key], EXPECTED[key]
        w = f"{stem}_world"
        proof.append(f"def {w} : World := {world_term(entry)}")
        proof.append(theorem(f"{stem}_valid", f"ValidWorld {w}"))
        names = [f"{stem}_exact_{k.lower()}" for k in OPTIONS]
        proof.extend(
            theorem(name, option(w, letter, expected))
            for name, letter in zip(names, OPTIONS, strict=True)
        )
        proof.append(theorem(f"{stem}_gt", conjunction(w, expected), rec(*names)))

    for i, field in OBS_FIELDS.items():
        w = f"{NAMES[f'omit-{i}']}_world"
        eqs = []
        for f in OBS_FIELDS.values():
            if f != field:
                if f in {"openings", "mounts"}:
                    fin = 2 if f == "openings" else 4
                    eqs.append(
                        f"(∀ j : Fin {fin}, {w}.{f} j = garden_base_world.{f} j)"
                    )
                else:
                    eqs.append(f"{w}.{f} = garden_base_world.{f}")
        proof.append(
            theorem(f"garden_omission_{i}_retains_other_geometry", " ∧ ".join(eqs))
        )
    return proof


def witness_flags(index: int, beyond_right: bool) -> str:
    return " ".join(
        str(value).lower() for value in (index >= 2, index % 2 == 1, beyond_right)
    )


def source_option(
    name: str, world_obs: str, letter: str, answer: str, audit: Record
) -> str:
    a = list(OPTIONS).index(letter)
    context = f"∀ w : World, Admissible w {world_obs} → {option('w', letter, answer)}"
    if letter in answer:
        g = next(j for j, gap in enumerate(audit["margin_by_opening"]) if gap[0] > 0)
        body = (
            f"fun _ model => sourceAccept model "
            f"(show SourceFits {world_obs} {a} {g} by decide)"
        )
    else:
        witnesses = [
            f"(show BlocksBy {world_obs} {a} {g} {witness_flags(i, side)} by decide)"
            for g, (i, side) in enumerate(audit["rejection_witnesses"])
        ]
        body = "fun _ model => sourceReject model " + " ".join(witnesses)
    return theorem(name, context, body)


def full_profile(stem: str, observed: str, letter: str, option_receipt: Record) -> str:
    a = list(OPTIONS).index(letter)
    g = next(
        j
        for j, margin in enumerate(option_receipt["margin_by_opening"])
        if margin[0] > 0
    )
    ray = f"difference (w.mounts {a}).x (w.mounts {a}).y x y f"
    antecedent = (
        f"∀ w : World, Admissible w {observed} → ∀ x y f : Int, "
        "w.rimX.Holds x → w.rimY.Holds y → (Band.mk w.near w.far).Holds f → "
    )
    both = f"0 < {ray} (w.openings {g}).lo ∧ {ray} (w.openings {g}).hi < 0"
    check = f"(show SourceFits {observed} {a} {g} by decide)"
    body = (
        f"fun w h x y f hx hy hf => clearFootprint hx hy hf "
        f"(sourceSide h h.2.1 {check}) (sourceSide h h.2.2.1 {check})"
    )
    return theorem(f"{stem}_whole_bundle_{letter.lower()}", antecedent + both, body)


def source_proofs(
    options: dict[str, str], answers: dict[str, str], evidence: Record
) -> list[str]:
    if options != OPTIONS:
        raise ValueError("Each mount requires its own stable option.")
    proof = []
    for key, stem in NAMES.items():
        result_key = "twin" if key == "omit-1" else key
        data = evidence["readings"][result_key]
        answer = EXPECTED[key]
        if data["answer"] != answer or answers.get(result_key, answer) != answer:
            raise ValueError("The native source intervals disagree with checked GT.")
        seen = f"{stem}_observation"
        w = f"{stem}_world"
        proof += [
            f"def {seen} : Observed := {observation_term(data)}",
            theorem(f"{stem}_admitted", f"Admissible {w} {seen}"),
            theorem(
                f"{stem}_has_world",
                f"∃ w : World, Admissible w {seen}",
                rec(w, f"{stem}_admitted"),
            ),
        ]
        calls = []
        for letter in options:
            name = option_name(stem, letter)
            proof.append(
                source_option(name, seen, letter, answer, data["options"][letter])
            )
            calls.append(f"{name} w model")
            if letter in answer:
                proof.append(full_profile(stem, seen, letter, data["options"][letter]))
        proof.append(
            theorem(
                f"{stem}_source",
                f"∀ w : World, Admissible w {seen} → {conjunction('w', answer)}",
                f"fun w model => {rec(*calls)}",
            )
        )
    return proof


def labels(world: Record) -> dict[str, str]:
    return {
        variant: world["layout"]["worlds"][world_name(variant, 1)]["answer"]
        for variant in ("base", "twin")
    }


RECIPE = Recipe(
    CASE.query,
    "garden",
    source,
    world_proofs,
    check_geometry,
    labels,
    option_proofs=source_proofs,
    lean_sources=Path(__file__).parents[1] / "lean",
    multiple_select=True,
)

"""Bind the same world, image receipts and source verdicts to Lean."""

from math import dist
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_016_arcade_tile.case import CASE
from spatial_benchmark.dataset.cases.case_016_arcade_tile.layout import (
    FILM,
    LETTERS,
    exact_answer,
    geometry as authored,
    world_name,
)
from spatial_benchmark.dataset.cases.case_016_arcade_tile.verification.evidence import (
    source,
)
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import interval, theorem
from spatial_benchmark.verification.recipe import Recipe

TURNS = ("zero", "north", "west", "south")


def check_geometry(geometry: Record, rendered: Record) -> list[str]:
    if geometry != authored() or rendered["authored_layout"] != geometry:
        raise ValueError(
            "The private frozen tiles or the evaluated rendering refer to different worlds."
        )
    if not (
        0
        < geometry["plate_half_width"]
        <= geometry["recess_half_width"]
        < geometry["ear_tip"]
        <= geometry["pocket_tip"]
        < geometry["board_half_mm"]
        and 0
        < geometry["ear_half_width"]
        <= geometry["pocket_half_width"]
        < geometry["plate_half_width"]
        and 0 < geometry["post_radius"] < geometry["hole_radius"]
    ):
        raise ValueError(
            "The actual ears, pockets and clearance holes must realize the quarter-turn fit model."
        )
    for world in geometry["worlds"].values():
        if exact_answer(world) != (world["quarter_turn"], world["answer"]):
            raise ValueError(
                "An archived verdict differs from the exact forward-ray geometry."
            )

    rows = {
        (row["variant"], row["view"]): row for row in rendered["captures_inspected"]
    }
    required = {
        (capture.variant, capture.view.id)
        for capture in CASE.captures(rendered["stage"])
    }
    if set(rows) != required or len(rows) != len(rendered["captures_inspected"]):
        raise ValueError(
            "The fixed source and omission camera receipts are incomplete."
        )
    for (variant, view), row in rows.items():
        role = view % 10
        state = world_name(variant, view)
        found = row["findings"]
        if (
            found["world"] != state
            or found["original"] != role
            or found["answer"] != geometry["worlds"][state]["answer"]
            or found["projection"] != "ORTHO"
            or abs(found["ortho_width_m"] - FILM[role][0]) > 1e-5
            or dist(found["camera_normal"], (0, 0, -1)) > 1e-6
            or row["camera"]["matrix_world"]
            != rows["base", role]["camera"]["matrix_world"]
        ):
            raise ValueError(
                "The archived observations no longer use the validated overhead chart or world."
            )
        if role == 1 and (
            any(found["hits"][f"bore_{i}"] != "Packing foam" for i in (1, 2))
            or any(
                found["hits"][f"ear_{i}"] != "Single solid bronze tile" for i in (1, 2)
            )
        ):
            raise ValueError("A detached outline lost a visible through-bore or ear.")
        if role == 2 and (
            found["all_disks_outside_margin_px"] <= 8
            or found["hits"]["post"] != "Seat locating post"
            or any(found["hits"][f"pocket_{i}"] != "Sunken well floor" for i in (1, 2))
            or any(
                not hit.startswith("Neutral felt disk protector")
                for hit in found["disk_protector_hits"]
            )
        ):
            raise ValueError(
                "The uncovered view must distinguish both pocket mouths and the upright post without disk information."
            )
        if role == 3 and (
            found["cover_plan_margin_mm"] < 20
            or set(found["concealed_mesh_hits"]) != {"Opaque protection board"}
            or any(found["hits"][p] != f"Ceramic disk {p}" for p in LETTERS)
        ):
            raise ValueError(
                "The covered court must conceal the hardware while showing all four ceramic markers."
            )
        if role in (2, 3) and (
            found["hits"]["triangle"] != "Single triangular brass inlay"
            or any(found["hits"][f"dot_{i}"] != f"Pale round inlay {i}" for i in (1, 2))
        ):
            raise ValueError(
                "The matched permanent inlays are required in both court photographs."
            )
    return [
        "Rendered ray witnesses distinguish two solid ears, two actual open bores, two floor pockets and one raised locator post.",
        "All native overhead cameras share fixed optical charts across corresponding variants, with no height parallax.",
        "The uncovered-seat crop excludes all four physically shielded disks, and the court board and apron conceal the variable recess geometry.",
        "Two asymmetric inlay types appear in both floor views, and all four labeled ceramic centers are directly visible in the court.",
    ]


def record(*parts: object) -> str:
    return "⟨" + ", ".join(str(part) for part in parts) + "⟩"


def lean_point(p: list[int]) -> str:
    return f"({p[0]}, {p[1]})"


def turn_list(numbers: list[int]) -> str:
    return "[" + ", ".join(f".{TURNS[n]}" for n in numbers) + "]"


def world_term(layout: Record, world: Record) -> str:
    q, _ = exact_answer(world)
    choices = " ".join(
        f"| .{p.lower()} => {lean_point(marker)}"
        for p, marker in zip(LETTERS, world["markers"], strict=True)
    )
    holes = "[" + ", ".join(map(lean_point, world["holes"])) + "]"
    return record(
        str(world["tile_axis"] == "ns").lower(),
        holes,
        str(world["pocket_axis"] == "ns").lower(),
        lean_point(world["post"]),
        layout["hole_radius"] - layout["post_radius"],
        f".{TURNS[q]}",
        f"(fun {choices})",
        layout["marker_radius"],
    )


def option_term(world: str, letter: str, answer: str) -> str:
    yes = f"Passes {world} .{letter.lower()}"
    return yes if letter == answer else f"¬ ({yes})"


def all_claims(world: str, answer: str) -> str:
    return " ∧ ".join(option_term(world, letter, answer) for letter in LETTERS)


def world_proofs(layout: Record, answers: dict[str, str], _source: Record) -> list[str]:
    output = ["open TileArcade"]
    names = {
        "base": "arcade_base",
        "omit-1": "arcade_base_omit_1",
        "omit-2": "arcade_twin",
        "omit-3": "arcade_base_omit_3",
    }
    for state, world in layout["worlds"].items():
        turn, answer = exact_answer(world)
        stem = names[state]
        identifier = f"{stem}_world"
        output.append(f"def {identifier} : World := {world_term(layout, world)}")
        output.append(
            theorem(
                f"{stem}_exact_seats", f"exactTurns {identifier} = [.{TURNS[turn]}]"
            )
        )
        exact = [f"{stem}_world_option_{p.lower()}" for p in LETTERS]
        for name, letter in zip(exact, LETTERS, strict=True):
            output.append(theorem(name, option_term(identifier, letter, answer)))
        output.append(
            theorem(f"{stem}_gt", all_claims(identifier, answer), record(*exact))
        )

    for i in range(1, 4):
        alt = names[f"omit-{i}"] + "_world"
        equalities = [
            f"{sig} {alt} = {sig} arcade_base_world"
            for j, sig in enumerate(("First", "Second", "Third"), 1)
            if j != i
        ]
        output.append(theorem(f"arcade_omit_{i}_retains", " ∧ ".join(equalities)))
    if any(
        answers[variant] != exact_answer(layout["worlds"][world_name(variant, 1)])[1]
        for variant in ("base", "twin")
    ):
        raise ValueError("The checked label must match its rendered keyed arrangement.")
    return output


def reading_term(observed: Record) -> str:
    choices = []
    for letter, values in observed["bands"].items():
        bands = record(
            *(interval(values[key]) for key in ("forward", "lateral", "radius"))
        )
        choices.append(f"| .{letter.lower()} => {bands}")
    return record(
        turn_list(observed["ears"]),
        turn_list(observed["bores"]),
        f"(fun {' '.join(choices)})",
    )


def source_proofs(
    options: dict[str, str], answers: dict[str, str], evidence: Record
) -> list[str]:
    if options != CASE.options:
        raise ValueError(
            "Answer semantics must preserve the four inspected ceramic colors."
        )
    output = []
    for variant, answer in answers.items():
        reading = evidence["readings"][variant]
        if reading["answer"] != answer:
            raise ValueError(
                "The raw-derived ray intervals disagree with exact checked world truth."
            )
        stem = f"arcade_{variant}"
        observed, world = f"{stem}_seen", f"{stem}_world"
        output.extend(
            (
                f"def {observed} : Evidence := {reading_term(reading)}",
                theorem(
                    f"{stem}_fit_from_both_cues",
                    f"sourceTurns {observed} = [.{TURNS[reading['turn']]}]",
                ),
                theorem(
                    f"{stem}_consistency",
                    f"Admissible {observed} {world}",
                    "by\n  refine ⟨by decide, by decide, ?_⟩\n  intro p\n  cases p <;> simp only [SpatialProofs.Interval.Contains] <;> decide",
                ),
                theorem(
                    f"{stem}_source_has_witness",
                    f"∃ w : World, Admissible {observed} w",
                    record(world, f"{stem}_consistency"),
                ),
                theorem(
                    f"{stem}_source_pose",
                    f"∀ w : World, Admissible {observed} w → w.installed = .{TURNS[reading['turn']]}",
                    f"fun _ compatible => sourceUniqueSeat compatible {stem}_fit_from_both_cues",
                ),
            )
        )
        for letter in LETTERS:
            name = option_name(stem, letter)
            affirmative = letter == answer
            pred = "SourceHit" if affirmative else "SourceMiss"
            method = "sourceVerifiesHit" if affirmative else "sourceVerifiesMiss"
            output.append(
                theorem(
                    f"{name}_bound", f"{pred} ({observed}.marker .{letter.lower()})"
                )
            )
            output.append(
                theorem(
                    name,
                    f"∀ w : World, Admissible {observed} w → {option_term('w', letter, answer)}",
                    f"fun _ h => {method} h {name}_bound",
                )
            )
        proofs = record(*(f"{option_name(stem, p)} w h" for p in LETTERS))
        output.append(
            theorem(
                f"{stem}_source",
                f"∀ w : World, Admissible {observed} w → {all_claims('w', answer)}",
                f"fun w h => {proofs}",
            )
        )
    return output


def labels(world: Record) -> dict[str, str]:
    return {
        variant: exact_answer(
            world["authored_layout"]["worlds"][world_name(variant, 1)]
        )[1]
        for variant in ("base", "twin")
    }


RECIPE = Recipe(
    CASE.query,
    "arcade",
    source,
    world_proofs,
    check_geometry,
    labels,
    option_proofs=source_proofs,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
)

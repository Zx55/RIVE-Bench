"""Check the glass reflection, registered pole, and absolute sign-height ranking."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import interval, theorem
from spatial_benchmark.verification.recipe import Recipe

from ..layout import OPTIONS, PRIVATE, QUERY, STATES, geometry, role_for
from .rgb import source

PREFIX = "bicyclecourt"
LETTERS = "ABCD"


def item(letter: str) -> str:
    return "." + letter.lower()


def pack(parts: list[str]) -> str:
    return "⟨" + ", ".join(parts) + "⟩"


def table(name: str, type_name: str, values: list[str]) -> str:
    return f"def {name} : Mark → {type_name}\n" + "\n".join(
        f"  | {item(letter)} => {value}"
        for letter, value in zip(LETTERS, values, strict=True)
    )


def labels(world: Record) -> dict[str, str]:
    return {
        name: case["answer"]
        for name, case in world["authored_layout"]["states"].items()
    }


def check_geometry(layout: Record, rendered: Record) -> list[str]:
    if (
        layout != geometry()
        or layout != rendered["authored_layout"]
        or rendered["stage"] != "dressed"
    ):
        raise ValueError(
            "The two reflected depths must share the checked dressed court."
        )
    found = {(c["variant"], c["view"]): c for c in rendered["captures"]}
    required = {(world, role) for world in STATES for role in (1, 2, 3, 4)} | {
        ("base", role) for role in PRIVATE
    }
    if len(found) != len(rendered["captures"]) or set(found) != required:
        raise ValueError(
            "The reflection and both source-omission worlds need every camera."
        )
    for (variant, identifier), capture in found.items():
        role, state = role_for(variant, identifier)
        projection = "ORTHO" if role == 3 else "PERSP"
        if (
            capture["role"],
            capture["state"],
            capture["device"],
            capture["camera_type"],
        ) != (role, state, "CPU", projection):
            raise ValueError(
                "Differing court layouts or projection stages were combined."
            )
        tip = capture["direct_tip"]
        if tip["in_frame"] and (tip["object"] or "").startswith("Red pennant "):
            raise ValueError("An eligible source exposes the real pennant directly.")
        if role == 1:
            reflection = capture["reflection"]
            if reflection["first_hit"] != "Storefront reflection pane" or not (
                reflection["last_hit"] or ""
            ).startswith("Red pennant "):
                raise ValueError(
                    "The reflected witness must hit the native glass and cloth."
                )
        if role == 2 and not capture["tether_ray"]["in_frame"]:
            raise ValueError(
                "The clamp-on-pole registration is outside the lower original."
            )
    if (
        found["base", 1]["reflected_tip_pixel"]
        != found["twin", 1]["reflected_tip_pixel"]
    ):
        raise ValueError(
            "The mirror alias must share the entire red-tip image location."
        )
    return [
        "Each glass view has a native ray to the finite polished pane and a second leg from the pane to the real pennant.",
        "Both true pennant heights put the point at the same reflected screen position. Neither true pennant appears in the direct originals.",
        "The lower registration reveals the post at the correct depth. The painted bands carry a common absolute elevation into the sign frame.",
        "The side elevation and the public ranking both use the four lower sign edges, independent of the plinth heights.",
    ]


def world_terms(layout: Record, answers: dict[str, str], _source: Record) -> list[str]:
    statements = ["open BicycleCourt"]
    for name, row in (layout["states"] | layout["controls"]).items():
        stem = f"{PREFIX}_{name.replace('-', '_')}"
        lower = f"{stem}_bottoms"
        world = f"{stem}_world"
        side = "true" if row["pole"] == "far" else "false"
        picked = row["answer"]
        if name in answers and picked != answers[name]:
            raise ValueError("The exact sign choice and archived label do not agree.")
        statements.append(
            table(lower, "Int", [str(row["sign_bottoms_mm"][k]) for k in LETTERS])
        )
        statements.append(
            f"def {world} : BicycleCourt.World := ⟨{side}, {row['depth_mm']}, {row['tip_mm']}, {lower}⟩"
        )
        statements.append(theorem(f"{stem}_reflection", f"reflects {world}"))
        terms, witness = [], []
        for letter in LETTERS:
            opt = f"worldOption {world} {item(letter)}"
            claim = f"({opt})" if picked == letter else f"(¬ ({opt}))"
            proof = f"{stem}_world_option_{letter.lower()}"
            statements.append(theorem(proof, claim))
            terms.append(claim)
            witness.append(proof)
        statements.append(theorem(f"{stem}_gt", " ∧ ".join(terms), pack(witness)))
    statements.append(
        theorem(
            f"{PREFIX}_same_tip_ray",
            f"sameReflection {PREFIX}_base_world {PREFIX}_twin_world",
        )
    )
    return statements


def winner_script(stem: str, picked: str, above: list[str]) -> str:
    record = stem + "_readings"
    script = [
        "by",
        "  intro w seen",
        f"  refine ⟨signBelow {record} w {item(picked)} seen (by decide), ?_⟩",
        "  intro other accepted",
        "  cases other",
    ]
    for letter in LETTERS:
        if letter == picked:
            script.append("  · omega")
        elif letter in above:
            script.extend(
                [
                    f"  · have higher := signAbove {record} w {item(letter)} seen (by decide)",
                    "    omega",
                ]
            )
        else:
            script.append(
                f"  · exact Int.le_of_lt (signOrder {record} w {item(letter)} {item(picked)} seen (by decide))"
            )
    return "\n".join(script)


def source_terms(
    options: dict[str, str], answers: dict[str, str], report: Record
) -> list[str]:
    if options != OPTIONS:
        raise ValueError("The sign-bottom proofs refer to the four visible colors.")
    statements = []
    for variant, seen in report["variants"].items():
        stem = f"{PREFIX}_{variant}"
        boundaries = f"{stem}_observed_bottoms"
        record = f"{stem}_readings"
        nominal = f"{stem}_nominal"
        picked = answers[variant]
        side = "true" if seen["pole"] == "far" else "false"
        tip_bands = [interval(seen["tip_bands"][k]) for k in ("near", "far")]
        statements.append(
            table(
                boundaries,
                "Interval",
                [interval(seen["sign_heights"][k]) for k in LETTERS],
            )
        )
        statements.append(
            f"def {record} : Evidence := " + pack([side, *tip_bands, boundaries])
        )
        statements.append(
            f"def {nominal} : PhotoWorld := ⟨{side}, {seen['true_tip']}, {stem}_bottoms⟩"
        )
        statements.append(
            theorem(
                f"{stem}_compatible",
                f"Admits {record} {nominal}",
                "by\n  refine ⟨rfl, ?_, ?_⟩\n  · unfold Interval.Contains; decide\n  · intro sign; cases sign <;> unfold Interval.Contains <;> decide",
            )
        )
        statements.append(
            theorem(
                f"{stem}_inhabited",
                f"∃ w, Admits {record} w",
                f"⟨{nominal}, {stem}_compatible⟩",
            )
        )
        claims, apply = [], []
        for letter in LETTERS:
            opt = f"option w {item(letter)}"
            name = option_name(stem, letter)
            if letter == picked:
                claim = f"({opt})"
                proof = winner_script(stem, picked, seen["above"])
            elif letter in seen["above"]:
                claim = f"(¬ ({opt}))"
                proof = f"fun w h => aboveFails {record} w {item(letter)} h (by decide)"
            else:
                claim = f"(¬ ({opt}))"
                proof = f"fun w h => lowerFails {record} w {item(letter)} {item(picked)} h (by decide) (by decide)"
            statements.append(theorem(name, f"∀ w, Admits {record} w → {claim}", proof))
            claims.append(claim)
            apply.append(f"{name} w h")
        statements.append(
            theorem(
                f"{stem}_source",
                f"∀ w, Admits {record} w → " + " ∧ ".join(claims),
                "fun w h => " + pack(apply),
            )
        )
    return statements


RECIPE = Recipe(
    QUERY,
    PREFIX,
    source,
    world_terms,
    check_geometry,
    labels,
    option_proofs=source_terms,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
)

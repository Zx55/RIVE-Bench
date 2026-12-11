"""Case proof recipe from retained originals and archived geometric worlds."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.packets.originals import image_path, original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.recipe import Recipe

from spatial_benchmark.dataset.cases.case_048_mooring_pull.layout import (
    CORE,
    QUERY,
    STATES,
    geometry,
)
from .measure import read_blobs
from .physical import physical_world
from .metrics import LETTERS, certified, check_witness, world_values

PREFIX = "mooring_pull"


def geometry_checks(layout: Record, render: Record) -> list[str]:
    if (
        layout != geometry()
        or render["authored_layout"] != layout
        or render["stage"] != "dressed"
    ):
        raise ValueError("Unapproved fixture geometry or stage.")
    for row in render["captures"]:
        data = row["findings"]
        if (
            not data["used_cpu_cycles"]
            or data["geometry"] != layout["worlds"][row["state"]]
        ):
            raise ValueError(
                "A final frame does not match the authored poised fixture."
            )
        if data["camera_type"] != ("ORTHO" if row["role"] == 4 else "PERSP"):
            raise ValueError(
                "The photographed bearing chart does not match its source premise."
            )
    for node in layout["worlds"].values():
        physical_world(node)
    return [
        "A positive unit rope force aligns with the straight horizontal approach to its own first tangent guide.",
        "Guide elbows redirect the two loaded lines separately. Each dye-coded hanging leg ends in its own equal-weight block count.",
        "The lateral curtain foot was moved clear of the alternative red approach. The covered third ray and its fixed ring datum remain concealed and obstacle-free.",
        "All replacement anchor positions are drawn in the same plan frame of the stationary collar, with the temporary divider removed.",
    ]


def labels(render: Record) -> dict[str, str]:
    return {
        v: world_values(render["authored_layout"]["worlds"][s])["answer"]
        for v, s in STATES.items()
    }


def source(root: Path, layout: Record, _render: Record) -> Record:
    rows = {}
    for variant, records in original_images(root).items():
        if tuple(row["view"] for row in records) != CORE:
            raise ValueError(
                "The proof needs the four reviewed original roles in their order."
            )
        paths = {row["view"]: image_path(root, row["path"]) for row in records}
        facts = read_blobs(paths, variant)
        guard = certified(facts)
        world = world_values(layout["worlds"][STATES[variant]])
        check_witness(facts, world)
        if world["answer"] != guard["answer"]:
            raise ValueError("The source and concrete world disagree.")
        rows[variant] = facts | {"guard": guard}
    return {
        "readings": rows,
        "assumptions": [
            "The red transverse inlay and teal longitudinal inlay label signed transverse sides of the same floor chart. The fixed collar plate and forward cover lip bind the axis and origin.",
            "The centerlines of straight level runs preserve their direction under planar back-projection onto the tiled support. Positive Y points from the cover toward the guide lanes.",
            "Colored vertical drops identify the corresponding loaded line without relying on which tower lies to screen left. All blocks have equal weight.",
            "The ring-side copper cap locates the same planar center in the near-downward photo. The equal orthogonal grout spacings and parallel joints supply the isotropic signed chart.",
        ],
    }


def integer(value: int) -> str:
    return str(value) if value >= 0 else f"({value})"


def pair(a: str, b: str) -> str:
    return f"⟨{a}, {b}⟩"


def vector(values: list[int] | list[list[int]]) -> str:
    if isinstance(values[0], int):
        return pair(*map(integer, values))
    return pair(*(pair(*map(integer, band)) for band in values))


def case_pairs(values: Record) -> str:
    by_letter = [pair(*(vector(ray) for ray in values[letter])) for letter in LETTERS]
    return "(fun i => #v[" + ", ".join(by_letter) + "].get i)"


def world_term(world: Record) -> str:
    return (
        f"⟨{world['scale']}, {vector(world['red'])}, {vector(world['teal'])}, "
        f"{world['weights']['red']}, {world['weights']['teal']}, {case_pairs(world['pairs'])}⟩"
    )


def source_term(row: Record) -> str:
    return (
        f"⟨{vector(row['ropes']['red'])}, {vector(row['ropes']['teal'])}, "
        f"{row['weights']['red']}, {row['weights']['teal']}, {case_pairs(row['pairs'])}⟩"
    )


def conjunction(items: list[str]) -> str:
    return " ∧ ".join(f"({item})" for item in items)


def verdicts(world: str, answer: str) -> list[str]:
    return [
        (("" if letter in answer else "¬ ") + f"{world}.accepts {i}")
        for i, letter in enumerate(LETTERS)
    ]


def theorem(name: str, signature: str, proof: str) -> str:
    return f"theorem {name} : {signature} := by\n{proof}\n#print axioms {name}"


def verdict_proof(lemma: str, index: int) -> str:
    bits = (
        " (by decide) (by decide) (by decide)"
        if lemma == "acceptsFromBands"
        else " (by decide)"
    )
    return f"{lemma} h {index}{bits}"


def proofs(layout: Record, archived: dict[str, str], report: Record) -> list[str]:
    commands = [
        "open Mooring",
        "#print axioms Mooring.originalNetZero",
        "#print axioms Mooring.optionMeansBalance",
    ]
    for variant, state in STATES.items():
        name = f"{PREFIX}_{variant}"
        w, b = f"{name}_world", f"{name}_bands"
        facts = report["readings"][variant]
        world = world_values(layout["worlds"][state])
        commands.extend(
            (
                f"def {w} : World := {world_term(world)}",
                f"def {b} : Source := {source_term(facts)}",
                theorem(
                    f"{name}_gt",
                    conjunction(
                        [
                            f"{w}.realizable",
                            f"{w}.unitApproaches",
                            *verdicts(w, archived[variant]),
                        ]
                    ),
                    "  decide",
                ),
                theorem(
                    f"{name}_exists",
                    f"{w}.satisfies {b}",
                    (
                        "  refine ⟨by decide, by decide, by decide, by decide, by decide, ?_⟩\n"
                        "  intro j\n"
                        "  have hj : j = 0 ∨ j = 1 ∨ j = 2 ∨ j = 3 := by omega\n"
                        "  rcases hj with h | h | h | h <;> subst j <;> decide"
                    ),
                ),
            )
        )
        items = ["allRealizable h (by decide) (by decide) (by decide)"]
        for i, letter in enumerate(LETTERS):
            items.append(verdict_proof(facts["guard"]["verdicts"][letter]["lemma"], i))
        commands.append(
            theorem(
                f"{name}_source",
                f"∀ w : World, w.satisfies {b} → "
                + conjunction(["w.realizable", *verdicts("w", archived[variant])]),
                "  intro w h\n  exact ⟨" + ", ".join(items) + "⟩",
            )
        )
    for role in CORE:
        name = f"{PREFIX}_omit_{role}"
        world = world_values(layout["worlds"][f"omit_{role}"])
        w = f"{name}_world"
        commands.extend(
            (
                f"def {w} : World := {world_term(world)}",
                theorem(
                    f"{name}_possible",
                    conjunction(
                        [
                            f"{w}.realizable",
                            f"{w}.unitApproaches",
                            *verdicts(w, world["answer"]),
                        ]
                    ),
                    "  decide",
                ),
                theorem(
                    f"{name}_retains",
                    f"Retains {role} {PREFIX}_base_world {w}",
                    "  decide",
                ),
            )
        )
        for i, label in enumerate(LETTERS):
            if label in world["answer"]:
                commands.append(
                    theorem(
                        f"{name}_positive_{label.lower()}",
                        balance_term(w, i),
                        f"  exact (optionMeansBalance {w} {i} (by decide)).mp (by decide)",
                    )
                )
    return commands


def balance_term(w: str, i: int) -> str:
    return (
        f"PositiveBalance ({w}.cleats {i}).leftRay ({w}.cleats {i}).rightRay {w}.result"
    )


def option_proofs(
    _options: Record, answers: dict[str, str], measured: Record
) -> list[str]:
    rows = []
    for variant, answer in answers.items():
        prefix = f"{PREFIX}_{variant}"
        facts = measured["readings"][variant]["guard"]["verdicts"]
        for i, letter in enumerate(LETTERS):
            yes = letter in answer
            proof = verdict_proof(facts[letter]["lemma"], i)
            bridge = f"optionMeansBalance w {i} (orderedInAll h {i} (by decide))"
            predicate = balance_term("w", i)
            statement = predicate if yes else f"¬ ({predicate})"
            body = (
                f"  exact ({bridge}).mp ({proof})"
                if yes
                else f"  exact fun balance => ({proof}) (({bridge}).mpr balance)"
            )
            rows.append(
                theorem(
                    option_name(prefix, letter),
                    f"∀ w : World, w.satisfies {prefix}_bands → {statement}",
                    f"  intro w h\n{body}",
                )
            )
    return rows


RECIPE = Recipe(
    query=QUERY,
    prefix=PREFIX,
    source=source,
    proofs=proofs,
    check_geometry=geometry_checks,
    labels=labels,
    option_proofs=option_proofs,
    lean_sources=Path(__file__).resolve().parent.parent / "lean",
    multiple_select=True,
)

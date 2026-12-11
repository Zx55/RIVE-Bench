"""Kernel-check exact and source-derived catch cart verdicts."""

from pathlib import Path
from typing import Callable

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_012_stage_lighting.case import CASE
from spatial_benchmark.dataset.cases.case_012_stage_lighting.layout import (
    LETTERS,
    SOURCE_IDS,
    answer,
    carts,
    state,
)
from spatial_benchmark.dataset.cases.case_012_stage_lighting.verification.evidence import (
    source,
)
from spatial_benchmark.dataset.packets.originals import VARIANTS
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import interval, theorem
from spatial_benchmark.verification.recipe import Recipe

PREFIX = "lighting"


def check_geometry(geometry: Record, world: Record) -> list[str]:
    if geometry != CASE.layout() or world["authored_layout"] != geometry:
        raise ValueError("Rendered and frozen workshop geometry differ.")
    if not world["real_specular_bounce_and_physical_cast_shadow"]:
        raise ValueError(
            "Require a real reflection and cast shadow by the hanging disk."
        )
    if world["capture_controls"] != {
        str(i): {"answer": answer(state("base", i)), "state": state("base", i)}
        for i in SOURCE_IDS
    }:
        raise ValueError(
            "The receipt and the geometry disagree on the omission worlds."
        )
    mapped = {
        (row["variant"], row["view"]): row["findings"]
        for row in world["captures_inspected"]
    }
    if set(mapped) != {(v, i) for v in VARIANTS for i in SOURCE_IDS}:
        raise ValueError("The camera receipt must cover all six images in both worlds.")
    for variant in VARIANTS:
        for view in SOURCE_IDS:
            support = mapped[(variant, view)]
            if support["world"] != state(variant)["name"] or support["view"] != view:
                raise ValueError("The receipt specifies the wrong world or camera.")
            hood = support["direct_disk_corner_blockers"]
            blocked = (
                view == 1
                and len(hood) == 4
                and len(set(hood)) == 1
                and hood[0].startswith("Hood ")
            )
            if not support["direct_disk_excluded_by_frustum"] and not blocked:
                raise ValueError("A source original can see the disk directly.")
            if view in (1, 2):
                witnesses = support["ray_witnesses"]
                expected = (
                    ("First-surface", "Hanging red")
                    if view == 1
                    else ("Hanging red", "White photo")
                )
                if len(witnesses) != 5 or any(
                    not (a.startswith(expected[0]) and b.startswith(expected[1]))
                    for a, b in witnesses
                ):
                    raise ValueError(
                        "An evaluated optical path misses its required mesh."
                    )
    return [
        "physical first-surface pane, fixed hood and finite reflected disk ray witnesses",
        "evaluated hard lamp to disk and disk to the actual shadow receiver plane",
        "full direct disk box outside each camera frustum or physically blocked by the hood",
        "exact authored centres and four labelled swept tray opening regions",
    ]


def term(value: float, scale: int = 1000) -> str:
    scaled = value * scale
    integer = round(scaled)
    if abs(scaled - integer) > 1e-6:
        raise ValueError(f"World coordinate {value} is off the exact proof grid.")
    return str(integer)


def mapping(name: str, value_type: str, generate: Callable[[str], str]) -> str:
    arms = "\n".join(f"  | .{p.lower()} => {generate(p)}" for p in LETTERS)
    return f"def {name} : Route → {value_type}\n{arms}"


def exact_world(name: str, world: Record) -> list[str]:
    by_route = {cart.label: cart.bounds() for cart in carts(world)}

    def encode_tray(p: str) -> str:
        return "⟨" + ", ".join(term(edge) for edge in by_route[p]) + "⟩"

    p = [
        world["disk_x"],
        world["disk_y"],
        world["radius"],
        world["mirror"],
        world["lamp"],
    ]
    coords = ", ".join(
        term(value, scale)
        for value, scale in zip(p, (1000, 1000, 1000000, 1000, 1000), strict=True)
    )
    return [
        mapping(f"{name}_trays", "Tray", encode_tray),
        f"def {name}_world : World := ⟨{coords}, {name}_trays⟩",
    ]


def propositions(world: str, selected: str) -> list[str]:
    return [
        f"Eligible {world} .{p.lower()}"
        if p in selected
        else f"¬ Eligible {world} .{p.lower()}"
        for p in LETTERS
    ]


def world_proofs(geometry: Record, answers: dict[str, str], seen: Record) -> list[str]:
    statements = ["open LightingLab"]
    for variant in VARIANTS:
        exact = state(variant)
        prefix = f"{PREFIX}_{variant}"
        world = f"{prefix}_world"
        selected = answer(exact)
        if selected != answers[variant]:
            raise ValueError("Exact geometry and archived cart answers differ.")
        statements.extend(exact_world(prefix, exact))
        statements.append(theorem(f"{prefix}_reflection", f"SameReflection {world}"))
        statements.append(theorem(f"{prefix}_shadow", f"SameShadow {world}"))
        options = propositions(world, selected)
        names = []
        for letter, verdict in zip(LETTERS, options, strict=True):
            name = option_name(f"{prefix}_exact", letter)
            statements.append(theorem(name, verdict))
            names.append(name)
        statements.append(
            theorem(f"{prefix}_gt", " ∧ ".join(options), "⟨" + ", ".join(names) + "⟩")
        )

    for i in SOURCE_IDS:
        exact = state("base", i)
        prefix = f"{PREFIX}_omit{i}"
        world = f"{prefix}_world"
        statements.extend(exact_world(prefix, exact))
        if i != 1:
            statements.append(
                theorem(f"{prefix}_retained_reflection", f"SameReflection {world}")
            )
        if i != 2:
            statements.append(
                theorem(f"{prefix}_retained_shadow", f"SameShadow {world}")
            )
        statements.append(
            theorem(
                f"{prefix}_verdicts", " ∧ ".join(propositions(world, answer(exact)))
            )
        )
    return statements


def option_proofs(
    options: dict[str, str], answers: dict[str, str], seen: Record
) -> list[str]:
    if options != CASE.options:
        raise ValueError("Source verdicts must map to the four named carts.")
    out = []
    for variant in VARIANTS:
        prefix = f"{PREFIX}_{variant}"
        metrology = seen["metrology"][variant]
        band = f"{prefix}_evidence"
        tray_intervals = metrology["trays"]

        def encode(p: str) -> str:
            return (
                "⟨"
                + ", ".join(
                    interval(tray_intervals[p][edge])
                    for edge in ("left", "right", "rear")
                )
                + "⟩"
            )

        out += [
            mapping(f"{prefix}_seen_trays", "TrayBounds", encode),
            f"def {band} : Evidence := ⟨{interval(metrology['reflection'])}, "
            f"{interval(metrology['shadow'])}, {prefix}_seen_trays⟩",
            theorem(
                f"{prefix}_world_conforms",
                f"Admissible {band} {prefix}_world",
                "by\n  constructor\n  · unfold Interval.Contains; decide\n  · unfold Interval.Contains; decide"
                "\n  · intro p; cases p <;> unfold TrayConsistent Interval.Contains <;> decide",
            ),
        ]
        names = []
        decisions = propositions("w", answers[variant])
        for letter, decision in zip(LETTERS, decisions, strict=True):
            name = option_name(prefix, letter)
            rule, witness = (
                ("succeeds", "Accept")
                if letter in answers[variant]
                else ("fails", "Reject")
            )
            out.extend(
                [
                    theorem(f"{name}_bounds", f"{witness} {band} .{letter.lower()}"),
                    theorem(
                        name,
                        f"∀ w : World, Admissible {band} w → {decision}",
                        f"by intro w seen; exact {rule} seen {name}_bounds",
                    ),
                ]
            )
            names.append(f"{name} w seen")

        out.append(
            theorem(
                f"{prefix}_source",
                f"∀ w : World, Admissible {band} w → " + " ∧ ".join(decisions),
                "by intro w seen; exact ⟨" + ", ".join(names) + "⟩",
            )
        )

    return out


RECIPE = Recipe(
    query=CASE.query,
    prefix=PREFIX,
    source=source,
    proofs=world_proofs,
    check_geometry=check_geometry,
    option_proofs=option_proofs,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
    multiple_select=True,
)

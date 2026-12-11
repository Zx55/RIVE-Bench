"""Audit the connected layout, bind the RGB reader, and emit Lean verdicts."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_008_arts_center.case import CASE
from spatial_benchmark.dataset.cases.case_008_arts_center.layout import (
    OPTIONS,
    RISE_MM,
    SOURCE,
    WORLDS,
    geometry as authored,
    role_and_world,
)
from spatial_benchmark.dataset.cases.case_008_arts_center.verification.evidence import (
    source,
)
from spatial_benchmark.dataset.packets.originals import VARIANTS
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import interval, theorem
from spatial_benchmark.verification.recipe import Recipe

PREFIX = "arts_center"
STATE = {"base": "base", "twin": "omit_3", **{f"omit_{i}": f"omit_{i}" for i in SOURCE}}


def check_geometry(layout: Record, rendered: Record) -> list[str]:
    if layout != authored() or rendered["authored_layout"] != layout:
        raise ValueError(
            "The evaluated building no longer agrees with the scene layout"
        )
    if rendered["stage"] != "dressed":
        raise ValueError("Use the reviewed dressed survey and its controls")
    rows = rendered["captures"]
    indexed = {(row["variant"], row["view"]): row for row in rows}
    expected = {(v.variant, v.view.id) for v in CASE.captures("dressed")}
    if indexed.keys() != expected or len(rows) != len(expected):
        raise ValueError("A required physical capture is missing or duplicated")
    for (variant, view), row in indexed.items():
        role, key = role_and_world(variant, view)
        world = WORLDS[key]
        marks = row["findings"]
        actual = marks["dimensions"]
        required = [world.approach, sum(world.split), world.return_rises, 5, 3, 3][
            role - 1
        ]
        landings = [
            world.approach,
            world.approach + world.split[0],
            world.approach + world.split[1],
            world.path()[-1],
        ]
        if (
            marks["role"] != role
            or marks["world"] != key
            or marks["answer"] != world.answer()
            or len(marks["source_witnesses"]) != required
            or marks["camera_type"] != ("PERSP" if role <= 3 else "ORTHO")
            or marks["size"]
            != [1320 if role == 2 else 1450, 905 if role <= 3 else 1010]
            or actual["datum_and_start_top_mm"] != [0, 0]
            or actual["landings_mm"] != [v * RISE_MM for v in landings]
            or actual["window_sill_mm"] != [v * RISE_MM for v in world.sills]
            or actual["exterior_floor_mm"]
            != [a * RISE_MM for a, b in world.terrace_bounds]
            or actual["exterior_soffit_mm"]
            != [b * RISE_MM for a, b in world.terrace_bounds]
            or any(
                value != RISE_MM for run in actual["rise_mm"].values() for value in run
            )
            or len(actual["connectors"]) != 3
            or any(
                v["maximum_floor_error_mm"] > 8.0 or v["sample_count"] < 63
                for v in actual["connectors"]
            )
        ):
            raise ValueError(f"A bounded structural witness differs in {row['path']}.")
    return [
        "Each original's physical witnesses have first-hit visibility, and all three connectors are sampled against their level support slabs.",
        "The authored brick course and uniform evaluated risers are 180 mm. The lower floor and continuous exterior red seam agree at zero.",
        "Evaluated landings, protruding sills, and both floor and soffit planes agree with exact scene heights.",
        "Square-on exterior wall surveys use no vertical perspective correction for protruding edges.",
    ]


def labels(rendered: Record) -> dict[str, str]:
    return {
        variant: rendered["authored_layout"]["worlds"][STATE[variant]]["answer"]
        for variant in VARIANTS
    }


def record(*fields: object) -> str:
    return "⟨" + ", ".join(map(str, fields)) + "⟩"


def arm(cases: dict[str, object]) -> str:
    return (
        "(fun "
        + " ".join(f"| .{key.lower()} => {value}" for key, value in cases.items())
        + ")"
    )


def route_term(
    approach: int, left: int, right: int, branch: int, return_run: int
) -> list[object]:
    return [approach, left, right, "true" if branch else "false", return_run]


def exact_term(world: Record) -> str:
    fields = route_term(
        world["approach"], *world["split"], world["branch"], world["return_rises"]
    )
    floor, canopy = ([r[i] * RISE_MM for r in world["terrace_bounds"]] for i in (0, 1))
    return record(
        *fields,
        arm(dict(zip(("low", "high"), floor, strict=True))),
        arm(dict(zip(("low", "high"), canopy, strict=True))),
        arm(
            {
                letter: v * RISE_MM
                for letter, v in zip(OPTIONS, world["sills"], strict=True)
            }
        ),
    )


def seen_term(seen: Record) -> str:
    fields = route_term(
        len(seen["approach_nosing_boxes"]),
        *(len(x) for x in seen["split_nosing_boxes"]),
        seen["matched_branch_index"],
        len(seen["return_nosing_boxes"]),
    )
    floor = arm(
        {
            label: interval(v)
            for label, v in zip(("low", "high"), seen["floor_mm"], strict=True)
        }
    )
    canopy = arm(
        {
            label: interval(v)
            for label, v in zip(("low", "high"), seen["canopy_mm"], strict=True)
        }
    )
    sills = arm({label: interval(v) for label, v in seen["sill_mm"].items()})
    return record(*fields, floor, canopy, sills)


def joined(model: str, answer: str) -> str:
    return " ∧ ".join(
        f"{'¬ ' if label not in answer else ''}accepts {model} .{label.lower()}"
        for label in OPTIONS
    )


def stem_and_bay(key: str, index: int) -> tuple[str, str]:
    return f"{PREFIX}_{key}", (".high" if index else ".low")


def world_proofs(
    layout: Record, archived: dict[str, str], evidence: Record
) -> list[str]:
    result = [
        "open ArtsCenter",
        *(
            f"#print axioms ArtsCenter.{name}"
            for name in (
                "courseTransfer",
                "excludeBay",
                "register",
                "positive",
                "negativeHigh",
                "negativeLow",
            )
        ),
    ]
    for key, world_key in STATE.items():
        world = layout["worlds"][world_key]
        observation = evidence["readings"][key]
        answer = world["answer"]
        if (
            observation["answer"] != answer
            or archived.get(key, answer) != answer
            or observation["exit_index"] != world["exit_index"]
        ):
            raise ValueError("The exact and RGB classifications differ")
        stem, bay = stem_and_bay(key, world["exit_index"])
        model = f"{stem}_world"
        result += [
            f"def {model} : World := {exact_term(world)}",
            theorem(f"{stem}_reached", f"reaches {model} {bay}"),
            theorem(
                f"{stem}_no_other",
                f"∀ b, b ≠ {bay} → ¬ reaches {model} b",
                "by\n  intro b h\n  cases b <;> first | contradiction | decide",
            ),
        ]
        calls = []
        for letter in OPTIONS:
            pick = f".{letter.lower()}"
            name = f"{stem}_exact_{letter.lower()}"
            proposition = f"accepts {model} {pick}"
            body = (
                record(bay, f"{stem}_reached", "by decide")
                if letter in answer
                else (f"exactExcluded {model} {bay} {pick} {stem}_no_other (by decide)")
            )
            result.append(
                theorem(
                    name, proposition if letter in answer else f"¬ {proposition}", body
                )
            )
            calls.append(name)
        result.append(theorem(f"{stem}_gt", joined(model, answer), record(*calls)))
    base = layout["worlds"]["base"]["answer"]
    for i in SOURCE:
        stem = f"{PREFIX}_omit_{i}"
        answer = layout["worlds"][f"omit_{i}"]["answer"]
        changed = next(v for v in OPTIONS if (v in answer) != (v in base))
        a, b = ("base", f"omit_{i}") if changed in base else (f"omit_{i}", "base")
        pick = f".{changed.lower()}"
        result.append(
            theorem(
                f"{stem}_changes_option",
                f"accepts {PREFIX}_{a}_world {pick} ∧ ¬ accepts {PREFIX}_{b}_world {pick}",
                record(
                    f"{PREFIX}_{a}_exact_{changed.lower()}",
                    f"{PREFIX}_{b}_exact_{changed.lower()}",
                ),
            )
        )
    return result


def source_proofs(
    options: dict[str, str], _archived: dict[str, str], evidence: Record
) -> list[str]:
    if options != OPTIONS:
        raise ValueError("All four shelf labels must remain explicit")
    result = []
    for key in STATE:
        read = evidence["readings"][key]
        answer = read["answer"]
        stem, bay = stem_and_bay(key, read["exit_index"])
        seen, model = f"{stem}_evidence", f"{stem}_world"
        result += [
            f"def {seen} : Seen := {seen_term(read)}",
            theorem(
                f"{stem}_admits",
                f"Admits {seen} {model}",
                "by\n  refine ⟨rfl, rfl, rfl, rfl, rfl, ?_, ?_, ?_, ?_⟩\n"
                "  · intro b; cases b <;> decide\n  · intro b; cases b <;> decide\n"
                f"  · intro p; cases p <;> decide\n  · exact ⟨{bay}, {stem}_reached⟩",
            ),
            theorem(
                f"{stem}_has_world",
                f"∃ w : World, Admits {seen} w",
                record(model, f"{stem}_admits"),
            ),
            theorem(
                f"{stem}_source_bay",
                f"∀ w : World, Admits {seen} w → reaches w {bay} ∧ ∀ b, b ≠ {bay} → ¬ reaches w b",
                f"by\n  intro w obs\n  apply register {seen} w obs {bay}\n"
                "  intro b different\n  cases b <;> first | contradiction | decide",
            ),
        ]
        calls = []
        for letter in options:
            name = option_name(stem, letter)
            pick = f".{letter.lower()}"
            verdict = read["options"][letter]["side"]
            prefix = f"{seen} w obs {bay} {pick}"
            selected = f"({stem}_source_bay w obs)"
            if verdict == "inside":
                proof = f"positive {prefix} {selected}.1 (by decide) (by decide)"
            else:
                lemma = "negativeHigh" if verdict == "above" else "negativeLow"
                proof = f"{lemma} {prefix} {selected}.2 (by decide)"
            result.append(
                theorem(
                    name,
                    f"∀ w : World, Admits {seen} w → {'¬ ' if verdict != 'inside' else ''}accepts w {pick}",
                    f"fun w obs => {proof}",
                )
            )
            calls.append(f"{name} w obs")
        result.append(
            theorem(
                f"{stem}_source",
                f"∀ w : World, Admits {seen} w → {joined('w', answer)}",
                f"fun w obs => {record(*calls)}",
            )
        )
    return result


RECIPE = Recipe(
    CASE.query,
    PREFIX,
    source,
    world_proofs,
    check_geometry,
    labels,
    option_proofs=source_proofs,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
    multiple_select=True,
)

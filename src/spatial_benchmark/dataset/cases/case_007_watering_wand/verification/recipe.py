"""Tie the authored world and native source reach verdicts to the Lean kernel."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_007_watering_wand.case import CASE
from spatial_benchmark.dataset.cases.case_007_watering_wand.layout import (
    OPTIONS,
    QUERY,
    WORLDS,
    decode,
    geometry,
    mirror_hit,
    option_answers,
)
from spatial_benchmark.dataset.cases.case_007_watering_wand.verification.evidence import (
    FOCUS,
    source,
)
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import interval, point, theorem
from spatial_benchmark.verification.recipe import Recipe

PREFIX = "watering_wand"
STATES = {"base": "base", "twin": "omit5", **{f"omit{i}": f"omit{i}" for i in FOCUS}}


def check_geometry(authored: Record, render: Record) -> list[str]:
    if (
        authored != geometry()
        or render["authored_layout"] != authored
        or render["stage"] != "dressed"
    ):
        raise ValueError(
            "The dressed optical receipts must match the frozen case world."
        )
    index = {
        (record["variant"], record["view"]): record for record in render["captures"]
    }
    required = {
        (capture.variant, capture.view.id) for capture in CASE.captures("dressed")
    }
    if index.keys() != required or len(index) != len(render["captures"]):
        raise ValueError(
            "The exact source and optical intervention pool is incomplete."
        )

    for (variant, identifier), row in index.items():
        role, state, covered = decode(variant, identifier)
        actual = row["findings"]
        world = WORLDS[state]
        if (actual["role"], actual["world"], actual["covered"], actual["answer"]) != (
            role,
            state,
            covered,
            option_answers(world),
        ):
            raise ValueError(
                f"A final physical configuration changed at {row['path']}."
            )
        details = actual["evidence"]
        if role < 3:
            expected = (
                [f"Mirror {role} opaque cover", "Absorbed"]
                if covered
                else [f"Mirror {role} reflecting face", "Violet ceramic clasp"]
            )
            plan_hit = mirror_hit(world.tag, world.hoods[role - 1])
            if (
                details["finite_hits"] != [expected] * 9
                or any(
                    abs(a - b) > 5e-5
                    for a, b in zip(details["central_face_xyz"], plan_hit, strict=True)
                )
                or details["all_tethers_clear_at_mesh"] != dict.fromkeys(OPTIONS, True)
            ):
                raise ValueError(
                    f"The actual returned rays or cable path changed at {row['path']}."
                )
        elif role < 5:
            if set(details) != {
                "grid lower",
                "grid upper",
                "mirror line",
                "foot",
                "aim",
            }:
                raise ValueError(
                    f"Missing visible physical calibration marks in {row['path']}."
                )
        elif set(details) != {
            "grid lower",
            "grid upper",
            "gauge low",
            "gauge high",
            *(f"eye {key}" for key in OPTIONS),
        }:
            raise ValueError(
                "A socket chart or meter witness is missing from the inspected capture."
            )
    return [
        "Nine evaluated native camera rays use the intended finite, planar mirror and reach the physical violet ceramic bead in that order.",
        "Both independent matte covers intercept the corresponding reflection. No direct bead projection enters either original optical field.",
        "All four center tether segments clear the installed physical mount geometry, exempting their own small clasp and eye endpoints.",
        "Actual evaluated orthographic surveys first-hit their visible calibration marks, mirror stripe, and four physical eye centers.",
    ]


def labels(_render: Record) -> dict[str, str]:
    return {name: option_answers(WORLDS[STATES[name]]) for name in ("base", "twin")}


def term(*values: object) -> str:
    return "⟨" + ", ".join(map(str, values)) + "⟩"


def exactly(values: list[float]) -> str:
    return point([round(v * 1000) for v in values])


def arms(values: dict[str, str]) -> str:
    return (
        "(fun "
        + " ".join(f"| .{k.lower()} => {value}" for k, value in values.items())
        + ")"
    )


def region(bands: list[list[int]]) -> str:
    return term(*(interval(band) for band in bands))


def predicates(name: str, answer: str) -> list[str]:
    return [
        f"reach {name} .{key.lower()}"
        if key in answer
        else f"¬ reach {name} .{key.lower()}"
        for key in OPTIONS
    ]


def world_proofs(
    authored: Record, archived: dict[str, str], _source: Record
) -> list[str]:
    out = ["open WateringWand", "#print axioms WateringWand.distanceBound"]
    for state, key in STATES.items():
        world = authored["worlds"][key]
        ans = world["answer"]
        if state in archived and ans != archived[state]:
            raise ValueError("The archived label is not the checked scene option set.")
        stem = f"{PREFIX}_{state}"
        model = f"{stem}_world"
        eyes = arms(
            {
                tag: exactly(eye)
                for tag, eye in zip(OPTIONS, world["sockets"], strict=True)
            }
        )
        out.append(
            f"def {model} : World := {term(exactly(world['tag']), round(world['tether'] * 1000), eyes)}"
        )
        claims = predicates(model, ans)
        out.append(theorem(f"{stem}_gt", " ∧ ".join(claims), "by unfold reach; decide"))
        for key, claim in zip(OPTIONS, claims, strict=True):
            out.append(
                theorem(
                    f"{stem}_world_option_{key.lower()}",
                    claim,
                    "by unfold reach; decide",
                )
            )
    for role, key in FOCUS.items():
        control = f"{PREFIX}_omit{role}"
        base = f"{PREFIX}_base"
        k = key.lower()
        out.append(
            theorem(
                f"{control}_changes_option",
                f"reach {control}_world .{k} ∧ ¬ reach {base}_world .{k}",
                term(f"{control}_world_option_{k}", f"{base}_world_option_{k}"),
            )
        )
    return out


def option_proofs(
    options: dict[str, str], archived: dict[str, str], source_receipt: Record
) -> list[str]:
    if options != OPTIONS:
        raise ValueError(
            "The source certificate addresses the original four labeled eyes."
        )
    out = []
    for state in STATES:
        observed = source_receipt["readings"][state]
        data = observed["lean"]
        prefix = f"{PREFIX}_{state}"
        evidence = f"{prefix}_evidence"
        target = f"{prefix}_target"
        model = f"{prefix}_world"
        planes = "[" + ", ".join(term(*row) for row in data["planes"]) + "]"
        eye_bounds = arms({key: region(value) for key, value in data["eyes"].items()})
        out += [
            f"def {evidence} : Evidence := {term(planes, interval(data['length']), eye_bounds)}",
            f"def {target} : Region := {region(data['target'])}",
            theorem(
                f"{prefix}_compatible",
                f"admits {evidence} {model}",
                f"by\n  refine ⟨?_, ?_, ?_⟩\n  · simp [allPlanes, within, {evidence}, {model}] <;> decide\n  · unfold In\n    decide\n  · intro pick\n    cases pick <;> unfold inside In <;> decide",
            ),
            theorem(
                f"{prefix}_some_world",
                f"∃ w : World, admits {evidence} w",
                term(model, f"{prefix}_compatible"),
            ),
            theorem(
                f"{prefix}_located",
                f"∀ w : World, admits {evidence} w → inside {target} w.bead",
                f"by\n  intro w h\n  have rays := h.1\n  simp [{evidence}, allPlanes, within] at rays\n"
                f"  rcases rays with ⟨a, b, c, d, e, f, g, h⟩\n  unfold inside In\n"
                f"  dsimp [{target}]\n  refine ⟨⟨?_, ?_⟩, ⟨?_, ?_⟩, ⟨?_, ?_⟩⟩ <;> omega",
            ),
        ]
        resolved = {key: datum["outcome"] for key, datum in observed["choices"].items()}
        if state in archived:
            expected = {
                key: "yes" if key in archived[state] else "no" for key in options
            }
            if resolved != expected:
                raise ValueError(
                    "An original source option is unresolved or conflicts with the exact answer."
                )
        proofs = []
        for key, verdict in resolved.items():
            if verdict == "unresolved":
                continue
            atom = f"reach w .{key.lower()}"
            rule = "supported" if verdict == "yes" else "rejected"
            claim = atom if verdict == "yes" else f"¬ ({atom})"
            method = f"fun w h => {rule} {evidence} {target} w h ({prefix}_located w h) .{key.lower()} (by decide)"
            name = option_name(prefix, key)
            proofs.append(name)
            out.append(
                theorem(name, f"∀ w : World, admits {evidence} w → {claim}", method)
            )
        if state in archived:
            claim = " ∧ ".join(predicates("w", archived[state]))
            out.append(
                theorem(
                    f"{prefix}_source",
                    f"∀ w : World, admits {evidence} w → {claim}",
                    "fun w h => " + term(*(f"{name} w h" for name in proofs)),
                )
            )
    return out


RECIPE = Recipe(
    QUERY,
    PREFIX,
    source,
    world_proofs,
    check_geometry,
    labels,
    option_proofs,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
    multiple_select=True,
)

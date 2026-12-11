"""Serialize all exact and source-conditioned case verdicts into Lean."""

from collections.abc import Sequence

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_020_plinth_service_rack.model import CHOICES
from spatial_benchmark.verification.lean.terms import interval, theorem

WORLD_NAMES = {
    "base": "plinth_base",
    "omit-1": "plinth_omit_1",
    "omit-2": "plinth_twin",
    "omit-3": "plinth_omit_3",
    "omit-4": "plinth_omit_4",
}
FIELDS = ("topSignature", "lowerSignature", "plateSignature", "gaugeSignature")


def record(*parts: object) -> str:
    return "⟨" + ", ".join(str(part) for part in parts) + "⟩"


def number(value: int) -> str:
    return f"({value})" if value < 0 else str(value)


def lean_point(coords: Sequence[int]) -> str:
    return f"({number(coords[0])}, {number(coords[1])})"


def pair_set(patterns: Sequence[int], pegs: Record) -> str:
    terms = [
        "(" + ", ".join(map(lean_point, pegs["patterns"][i])) + ")" for i in patterns
    ]
    return "[" + ", ".join(terms) + "]"


def world_term(world: Record, pegs: Record) -> str:
    return record(
        *world["top"],
        world["lower"],
        pair_set(world["shoes"], pegs),
        pair_set(world["gauges"], pegs),
        (pegs["socket_radius"] - pegs["pin_radius"]) ** 2,
        pegs["projection"],
        pegs["depth"],
    )


def option_claim(world: str, i: int, answer: str) -> str:
    positive = f"Seats {world} {i}"
    return positive if CHOICES[i] == answer else f"¬ ({positive})"


def world_proofs(layout: Record, answers: dict[str, str], _source: Record) -> list[str]:
    if answers != {"base": "C", "twin": "A"}:
        raise ValueError(
            "The released and controlled rack states must retain their reviewed answers."
        )
    output = ["open PlinthRack"]
    for key, state in layout["worlds"].items():
        stem = WORLD_NAMES[key]
        world = f"{stem}_world"
        correct = state["answer"]
        output.append(f"def {world} : World := {world_term(state, layout['pegs'])}")
        output.append(
            theorem(f"{stem}_reached", f"reached {world} = some {state['reached']}")
        )
        claims = [option_claim(world, i, correct) for i in range(4)]
        names = [f"{stem}_world_option_{opt.lower()}" for opt in CHOICES]
        output.extend(theorem(n, c) for n, c in zip(names, claims, strict=True))
        output.append(theorem(f"{stem}_gt", " ∧ ".join(claims), record(*names)))
        if key != "base":
            omitted = int(key[-1])
            kept = [
                f"{field} w = {field} plinth_base_world"
                for j, field in enumerate(FIELDS, 1)
                if j != omitted
            ]
            agree = " ∧ ".join(kept)
            output.extend(
                (
                    theorem(
                        f"plinth_omit_{omitted}_retains", f"(fun w => {agree}) {world}"
                    ),
                    theorem(
                        f"plinth_omit_{omitted}_ambiguous",
                        f"OptionsUnderdetermined (fun w => {agree}) [fun w => Seats w {CHOICES.index(answers['base'])}]",
                        f"by\n  refine ⟨plinth_base_world, {world}, by decide, plinth_omit_{omitted}_retains, (fun w => Seats w {CHOICES.index(answers['base'])}), List.mem_singleton.mpr rfl, ?_⟩\n  decide",
                    ),
                )
            )
    return output


def gap_term(reading: Record) -> str:
    rows = [row for image in reading["images"][:2] for row in image["contacts"]]
    return record(*(interval(item["interval_mm"]) for item in rows))


def fit_term(reading: Record) -> str:
    return record(
        interval([val**2 for val in reading["mismatch_mm"]]),
        interval([val**2 for val in reading["clearance_mm"]]),
    )


def source_claims(stem: str, readings: Record) -> list[str]:
    world = f"{stem}_world"
    condition = f"{stem}_profile"
    answer = readings["answer"]
    contact_rows = [
        row for image in readings["images"][:2] for row in image["contacts"]
    ]
    heights = [
        limit if row["seated"] else limit - gap
        for (limit, gap), row in zip(
            [(1710, 170)] * 2 + [(621, 164)] * 4, contact_rows, strict=True
        )
    ]
    left, right, a, b, d, t = heights
    output = [
        f"def {condition} : ContactReading := {gap_term(readings)}",
        theorem(
            f"{stem}_profile_consistency",
            f"ContactAdmissible {condition} {world}",
            "by\n  exact ⟨by decide, by decide, _, _, _, _, rfl, by decide, by decide, by decide, by decide⟩",
        ),
        theorem(
            f"{stem}_seen_contact_chain",
            f"∀ (w : World), ContactAdmissible {condition} w → reached w = some {readings['reached']}",
            f"""by
  intro w h
  rcases h with ⟨hl, hr, a, b, d, t, feet, ha, hb, hd, ht⟩
  change w.topLeft ∈ [{left}] at hl
  change w.topRight ∈ [{right}] at hr
  change a ∈ [{a}] at ha
  change b ∈ [{b}] at hb
  change d ∈ [{d}] at hd
  change t ∈ [{t}] at ht
  simp only [List.mem_singleton] at hl hr ha hb hd ht
  simp [reached, tray, pedestal, hl, hr, feet, ha, hb, hd, ht]""",
        ),
    ]
    source_options = []
    fit_readings = []
    for i, letter in enumerate(CHOICES):
        lowered = letter.lower()
        region = f"{stem}_fit_{lowered}"
        fit_readings.append(f"FitAdmissible {region} w {i}")
        name = f"{stem}_option_{lowered}"
        source_options.append(f"{name} w h{i}")
        proof = "seesFit" if letter == answer else "seesMiss"
        output.extend(
            (
                f"def {region} : FitReading := {fit_term(readings['options'][letter])}",
                theorem(
                    f"{stem}_fit_consistency_{lowered}",
                    f"FitAdmissible {region} {world} {i}",
                    "by\n  refine ⟨_, rfl, ?_, ?_, by decide⟩ <;> simp only [Interval.Contains] <;> decide",
                ),
                theorem(
                    name,
                    f"∀ (w : World), FitAdmissible {region} w {i} → {option_claim('w', i, answer)}",
                    f"fun _ h => {proof} h (by decide)",
                ),
            )
        )
    outcome = " ∧ ".join(
        [f"reached w = some {readings['reached']}"]
        + [option_claim("w", i, answer) for i in range(4)]
    )
    fit_condition = " → ".join(fit_readings)
    output.append(
        theorem(
            f"{stem}_source",
            f"∀ (w : World), ContactAdmissible {condition} w → {fit_condition} → {outcome}",
            "fun w profile h0 h1 h2 h3 => "
            + record(f"{stem}_seen_contact_chain w profile", *source_options),
        )
    )
    return output


def source_proofs(
    options: dict[str, str], answers: dict[str, str], source: Record
) -> list[str]:
    if options != {letter: f"Gauge {letter}" for letter in CHOICES}:
        raise ValueError("Keep the physical letter on each of the four gauges.")
    if any(source["readings"][key]["answer"] != val for key, val in answers.items()):
        raise ValueError(
            "Independent interval labels and audited exact geometry disagree."
        )
    states = {"base": source["readings"]["base"], **source["omission_worlds"]}
    if source["readings"]["twin"]["answer"] != states["omit-2"]["answer"]:
        raise ValueError(
            "The selected control and omitted image must use the same square-shoe world."
        )
    result = []
    for name, row in states.items():
        result.extend(
            source_claims(
                WORLD_NAMES[name],
                source["readings"]["twin"] if name == "omit-2" else row,
            )
        )
    return result

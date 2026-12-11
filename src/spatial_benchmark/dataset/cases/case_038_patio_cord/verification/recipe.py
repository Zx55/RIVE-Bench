"""Bind finite casting geometry and check every continuous option in Lean."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_038_patio_cord.case import CASE
from spatial_benchmark.dataset.cases.case_038_patio_cord.layout import (
    OPTIONS,
    STATES,
    answer,
    geometry,
    role_world,
)
from spatial_benchmark.dataset.cases.case_038_patio_cord.verification.evidence import (
    source,
)
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import interval, theorem
from spatial_benchmark.verification.recipe import Recipe

NAMES = {
    "base": "cord_base",
    "omit_1": "cord_twin",
    "omit_2": "cord_omit2",
    "omit_3": "cord_omit3",
}


def check_geometry(layout: Record, world: Record) -> list[str]:
    if layout != geometry() or world["layout"] != layout:
        raise ValueError("The scene has stale courtyard geometry.")
    if world["answers"] != {key: answer(value) for key, value in STATES.items()}:
        raise ValueError("The final floor incidence differs from the exact segment.")
    rows = {(row["variant"], row["view"]): row for row in world["captures"]}
    expected = {
        (capture.variant, capture.view.id) for capture in CASE.captures(world["stage"])
    }
    if set(rows) != expected or len(rows) != len(world["captures"]):
        raise ValueError("A camera inspection is missing or duplicated.")
    for (variant, view), row in rows.items():
        role, state = role_world(variant, view)
        checked = row["findings"]
        if checked["state"] != state or checked["role"] != role:
            raise ValueError("The identified photographic role changed.")
        if (
            row["camera"]["matrix_world"]
            != rows["base", role]["camera"]["matrix_world"]
        ):
            raise ValueError("An alternate uses a different camera.")
        if len(checked["anchors_px"]) != 8:
            raise ValueError("Registered ground chart is incomplete.")
        if role == 3:
            if (
                set(checked["tile_marks_px"]) != set(OPTIONS)
                or not checked["active_hardware_removed"]
            ):
                raise ValueError("The independent query chart lost its isolation.")
        elif (
            checked["hardware_outside_px"] <= 40
            or len(checked["tag_shadow_receipts"]) != role
        ):
            raise ValueError(
                "The source exposes target hardware or misses the required optical tag."
            )
        elif any(
            len(shadow["caster_hits"]) != 5 for shadow in checked["tag_shadow_receipts"]
        ):
            raise ValueError("A finite mesh casting witness is missing.")
    return [
        "Same-elevation native directional light and one coplanar floor receiver in both active camera roles.",
        "Five independent backward ray hits attest each finite tagged shadow, with casting hardware outside both direct cue frusta.",
        "Physical label chart uses the same independently checked floor frame after clearing the rig.",
        "All control camera matrices match their primary roles and native captures bind exact image hashes.",
    ]


def vector(values: list[int]) -> str:
    return f"⟨{values[0]}, {values[1]}⟩"


def patch(values: list[list[int]]) -> str:
    return f"⟨{interval(values[0])}, {interval(values[1])}⟩"


def tiles(values: list[list[int]]) -> str:
    terms = [vector([axis * 1000 for axis in mark]) for mark in values]
    expression = terms[-1]
    for k in (2, 1, 0):
        expression = f"if i = {k} then {terms[k]} else {expression}"
    return f"(fun i => {expression})"


def world_term(post: list[int], entry: Record) -> str:
    values = [
        vector(values)
        for values in (
            post,
            entry["shift_millitiles"],
            entry["low_millitiles"],
            entry["high_millitiles"],
        )
    ]
    return "⟨" + ", ".join((*values, tiles(entry["marks_tiles"]))) + "⟩"


def observed_term(entry: Record) -> str:
    observations = [
        patch(entry[key]) for key in ("foot", "cap", "low_shadow", "high_shadow")
    ]
    return (
        "⟨"
        + ", ".join((*observations, tiles([entry["marks"][k]["at"] for k in OPTIONS])))
        + "⟩"
    )


def proposition(world: str, scale: str, index: int, crosses: bool) -> str:
    basic = f"Above {scale} {world} {index}"
    return basic if crosses else f"¬ ({basic})"


def refusal(entry: Record, world: str, scale: str, index: int) -> tuple[str, str]:
    coord = "xy"[entry["axis"]]
    branch = "hx" if coord == "x" else "hy"
    reject = "missesBelow" if entry["side"] < 0 else "missesAbove"
    expression = f"{reject} d n ({world}.tile {index}).{coord} {scale} {world}.low.{coord} {world}.high.{coord} hp"
    return expression, branch


def exact_proofs(layout: Record, frozen: dict[str, str], evidence: Record) -> list[str]:
    if frozen != {"base": "C", "twin": "A"}:
        raise ValueError("Archived exact labels differ from the case contract.")
    script = ["open CordPatio"]
    for state, name in NAMES.items():
        scene, obs = layout["worlds"][state], evidence["readings"][state]
        w = f"{name}_world"
        script.append(
            f"def {w} : World := {world_term(layout['post_millitiles'], scene)}"
        )
        for i, letter in enumerate(OPTIONS):
            entry = obs["options"][letter]
            if entry["crosses"]:
                proof = f"by refine ⟨100, {entry['witness']}, ?_, ?_, ?_⟩ <;> decide"
            else:
                check, branch = refusal(entry, w, "1", i)
                proof = f"by\n  rintro ⟨d, n, hp, hx, hy⟩\n  exact {check} (by decide) (by decide) {branch}"
            script.append(
                theorem(
                    f"{name}_exact_{letter.lower()}",
                    proposition(w, "1", i, entry["crosses"]),
                    proof,
                )
            )
        correct = scene["answer"]
        script.append(
            theorem(
                f"{name}_gt",
                proposition(w, "1", list(OPTIONS).index(correct), True),
                f"{name}_exact_{correct.lower()}",
            )
        )
    script.extend(
        [
            theorem(
                "cord_twin_matched_round_shadow",
                "projected cord_twin_world.low cord_twin_world.shift 3 = projected cord_base_world.low cord_base_world.shift 3",
            ),
            theorem(
                "cord_twin_matched_triangle_shadow",
                "projected cord_twin_world.high cord_twin_world.shift 5 = projected cord_base_world.high cord_base_world.shift 5",
            ),
            theorem(
                "cord_twin_matched_light_elevation",
                "cord_twin_world.shift.x * cord_twin_world.shift.x + cord_twin_world.shift.y * cord_twin_world.shift.y = cord_base_world.shift.x * cord_base_world.shift.x + cord_base_world.shift.y * cord_base_world.shift.y",
            ),
            theorem(
                "cord_omit2_matched_post_shadow",
                "projected cord_omit2_world.post cord_omit2_world.shift 2 = projected cord_base_world.post cord_base_world.shift 2",
            ),
            theorem(
                "cord_base_reverses_shadow_axis",
                "(projected cord_base_world.high cord_base_world.shift 5).x < (projected cord_base_world.low cord_base_world.shift 3).x ∧ cord_base_world.low.x < cord_base_world.high.x",
            ),
        ]
    )
    return script


def actual_proofs(
    options: Record, _answers: dict[str, str], evidence: Record
) -> list[str]:
    if options != OPTIONS:
        raise ValueError("The available marked tiles changed.")
    script = []
    for state, name in NAMES.items():
        entry = evidence["readings"][state]
        e = f"{name}_evidence"
        w = f"{name}_world"
        script.append(f"def {e} : Observed := {observed_term(entry)}")
        script.append(theorem(f"{name}_fits", f"FitsAt {e} 1 {w}"))
        script.append(
            theorem(
                f"{name}_compatible",
                f"∃ w : World, FitsAt {e} 1 w",
                f"⟨{w}, {name}_fits⟩",
            )
        )
        kernel = f"∀ (s : Int) (w : World), 0 < s → FitsAt {e} s w → "
        for i, letter in enumerate(OPTIONS):
            verdict = entry["options"][letter]
            claim = kernel + proposition("w", "s", i, verdict["crosses"])
            prefix = (
                f"by\n  intro s w hs seen\n  rcases seen with ⟨foot, cap, low, high, tile⟩\n"
                f"  have picked := tile ({i} : Fin 4)\n"
                f"  simp only [{e}, contains, projected] at foot cap low high\n"
            )
            if verdict["crosses"]:
                body = (
                    f"  refine ⟨100, {verdict['witness']}, by decide, ?_, ?_⟩\n"
                    f"  all_goals rw [picked]; simp [{e}, StrictAxis, mix, scaleVec]; omega"
                )
            else:
                check, branch = refusal(verdict, "w", "s", i)
                body = (
                    f"  rintro ⟨d, n, hp, hx, hy⟩\n  apply {check} ?_ ?_ {branch}\n"
                    f"  all_goals rw [picked]; simp [{e}, scaleVec]; omega"
                )
            script.append(theorem(option_name(name, letter), claim, prefix + body))
        winner = list(OPTIONS).index(entry["answer"])
        script.append(
            theorem(
                f"{name}_source",
                kernel + proposition("w", "s", winner, True),
                option_name(name, entry["answer"]),
            )
        )
    return script


def labels(world: Record) -> dict[str, str]:
    return {"base": world["answers"]["base"], "twin": world["answers"]["omit_1"]}


RECIPE = Recipe(
    CASE.query,
    "cord",
    source,
    exact_proofs,
    check_geometry,
    labels,
    option_proofs=actual_proofs,
    lean_sources=Path(__file__).parents[1] / "lean",
)

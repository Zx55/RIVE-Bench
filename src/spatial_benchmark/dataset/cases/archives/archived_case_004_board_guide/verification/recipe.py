"""Bind native RGB boxes, exact world geometry and all aperture choices in Lean."""

from collections.abc import Sequence
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.archives.archived_case_004_board_guide.case import (
    CASE,
)
from spatial_benchmark.dataset.cases.archives.archived_case_004_board_guide.layout import (
    EXPECTED,
    FILMS,
    OPTIONS,
    WORLDS,
    geometry,
    role_world,
    validate_world,
)
from spatial_benchmark.dataset.cases.archives.archived_case_004_board_guide.verification.evidence import (
    RATIO,
    UNIT,
    source,
)
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import interval, theorem
from spatial_benchmark.verification.recipe import Recipe

NAMES = {
    "base": "boards_base",
    "omit_1": "boards_twin",
    "omit_2": "boards_omit2",
    "omit_3": "boards_omit3",
}


def check_geometry(layout: Record, world: Record) -> list[str]:
    if layout != geometry() or world["layout"] != layout:
        raise ValueError("The native rack differs from the frozen geometry.")
    if world["answers"] != EXPECTED or world["nominal_clearances_mm"] != {
        item.name: validate_world(item) for item in WORLDS
    }:
        raise ValueError("The archived exact outcomes differ from the authored rack.")
    rows = {(row["variant"], row["view"]): row for row in world["captures"]}
    needed = {(cap.variant, cap.view.id) for cap in CASE.captures(world["stage"])}
    if set(rows) != needed or len(rows) != len(world["captures"]):
        raise ValueError("The control and original captures are missing or duplicated.")
    for (variant, view), row in rows.items():
        role, state = role_world(variant, view)
        checked = row["findings"]
        if checked["state"] != state.name or checked["role"] != role:
            raise ValueError("Native photo roles differ from the frozen camera pool.")
        if (
            row["camera"]["matrix_world"]
            != rows["base", role]["camera"]["matrix_world"]
        ):
            raise ValueError("A completion changed the physical camera pose.")
        if checked["projection_mm"] != [list(s) for s in FILMS[role]]:
            raise ValueError("Guide scale or straight-on alignment changed.")
        if role < 3:
            if (
                checked["excluded_board_minimum_px"] <= 120
                or not checked["customer_lip_washers_visible"]
            ):
                raise ValueError(
                    "A nonparticipating board or the shared lip enters the wrong cue."
                )
        elif (
            not checked["pin_to_dimple_passage_ray_clear"]
            or any(
                rays != ["Guide lower rail"] * 6
                for rays in checked["guide_apertures_at_both_faces"].values()
            )
            or set(checked["guide_apertures_at_both_faces"]) != set(OPTIONS)
        ):
            raise ValueError("The native thick-guide clearance changed.")
    return [
        "All participating seat slots occupy parallel, separated slabs and support the globally signed cue at each native T junction.",
        "Physical camera rays at the lateral cue samples hit the corresponding opaque boards and miss the inactive board throughout its bounding volume.",
        "Each open guide channel reaches the same low rail at three positions on each physical face.",
        "Both source and completion cameras share exact role transforms and their native RGBs bind the measured interval evidence.",
    ]


def function(terms: Sequence[str]) -> str:
    result = terms[-1]
    for i in reversed(range(len(terms) - 1)):
        result = f"if i = {i} then {terms[i]} else {result}"
    return f"(fun i => {result})"


def millimeters(values: Sequence[int]) -> str:
    return function([str(value * UNIT) for value in values])


def bands(values: Sequence[list[int]]) -> str:
    return function([interval(value) for value in values])


def world_term(layout: Record, scene: Record) -> str:
    seats = [scene["front_to_back"].index(name) for name in ("teal", "walnut", "beech")]
    lower, upper = zip(
        *(scene["openings_mm"][letter] for letter in OPTIONS), strict=True
    )
    values = [
        "⟨" + ", ".join(map(str, seats)) + "⟩",
        *(str(v * UNIT) for v in layout["pin_mm"]),
        millimeters([layout["dimple_x_mm"]] * 3),
        millimeters(layout["grooves_mm"]),
        *(str(v * UNIT) for v in layout["guide_x_mm"]),
        millimeters(lower),
        millimeters(upper),
    ]
    return "⟨" + ", ".join(values) + "⟩"


def observed_term(entry: Record) -> str:
    plan = entry["plan"]
    dim_xs, dim_ys = zip(*plan["dimples"], strict=True)
    lower, upper = zip(*(plan["apertures"][letter] for letter in OPTIONS), strict=True)
    values = [
        str(entry["signs"][0]["winner"] == "teal").lower(),
        str(entry["signs"][1]["winner"] == "beech").lower(),
        *(interval(band) for band in plan["pin"]),
        bands(dim_xs),
        bands(dim_ys),
        *(interval(band) for band in plan["faces"]),
        bands(lower),
        bands(upper),
    ]
    return "⟨" + ", ".join(values) + "⟩"


def proposition(world: str, index: int, through: bool) -> str:
    does = f"Traverses {world} {index}"
    return does if through else f"¬ ({does})"


def exact_proofs(
    layout: Record, frozen: dict[str, str], _evidence: Record
) -> list[str]:
    if frozen != {"base": "D", "twin": "B"}:
        raise ValueError("The selected exact labels differ from the fixture.")
    script = ["open BoardGuide"]
    for state, name in NAMES.items():
        scene = layout["worlds"][state]
        w = f"{name}_world"
        script.append(f"def {w} : World := {world_term(layout, scene)}")
        for i, letter in enumerate(OPTIONS):
            yes = letter == scene["answer"]
            script.append(
                theorem(
                    f"{name}_exact_{letter.lower()}",
                    proposition(w, i, yes),
                    f"by rw [crossesFaces {w} {i} (by decide) (by decide)]; decide",
                )
            )
        i = list(OPTIONS).index(scene["answer"])
        script.append(
            theorem(
                f"{name}_gt",
                proposition(w, i, True),
                f"{name}_exact_{scene['answer'].lower()}",
            )
        )
    grooves = layout["grooves_mm"]
    thick = layout["board_thickness_mm"]
    clauses = [
        f"({left} : Int) + {thick} < {right}"
        for left, right in zip(grooves, grooves[1:])
    ]
    script.append(theorem("boards_parallel_slabs_separated", " ∧ ".join(clauses)))
    invariants = {
        "omitted1_retained_right": "RightCue boards_base_world.seat false ∧ RightCue boards_twin_world.seat false",
        "omitted2_retained_left": "LeftCue boards_base_world.seat true ∧ LeftCue boards_omit2_world.seat true",
        "omitted3_retained_order": "LeftCue boards_omit3_world.seat true ∧ RightCue boards_omit3_world.seat false",
        "omitted1_retained_map": "SameMarks boards_base_world boards_twin_world ∧ SameGuide boards_base_world boards_twin_world",
        "omitted2_retained_map": "SameMarks boards_base_world boards_omit2_world ∧ SameGuide boards_base_world boards_omit2_world",
        "omitted3_retained_marks": "SameMarks boards_base_world boards_omit3_world",
    }
    script.extend(
        theorem(f"boards_{tag}", statement) for tag, statement in invariants.items()
    )
    return script


def prefix(e: str, entry: Record, i: int) -> str:
    rank = entry["rank"]
    lemma = ("walnutNear", "walnutMiddle", "walnutFar")[rank]
    premises = " w.seat left right" + ("" if rank == 1 else " distinct")
    return (
        "by\n"
        "  intro s w hs seen\n"
        "  rcases seen with ⟨distinct, left, right, px, py, dim, fx, gx, floors, ceilings⟩\n"
        f"  have rank : w.seat.walnut = ({rank} : Fin 3) := {lemma}{premises}\n"
        f"  obtain ⟨dx, dy⟩ := dim ({rank} : Fin 3)\n"
        f"  have floorEdge := floors ({i} : Fin 4)\n"
        f"  have ceilingEdge := ceilings ({i} : Fin 4)\n"
        f"  simp (config := {{decide := true}}) [{e}, Contains] at px py dx dy fx gx floorEdge ceilingEdge\n"
        f"  have dpos : 0 < run w := by unfold run; rw [rank]; omega\n"
        f"  have riseLo : s * ({entry['delta_y'][0]}) ≤ rise w := by unfold rise; rw [rank]; omega\n"
        f"  have riseHi : rise w ≤ s * ({entry['delta_y'][1]}) := by unfold rise; rw [rank]; omega\n"
        "  have risePos : 0 ≤ rise w := by omega\n"
        "  have ordered : w.firstFace ≤ w.secondFace := by omega\n"
        f"  rw [crossesFaces w {i} ordered risePos]\n"
    )


def envelope(entry: Record, j: int, side: str) -> str:
    x = f"w.{('firstFace', 'secondFace')[j]}"
    t, q, y, rise = (
        entry["ratios"][j],
        entry["crossings_y"][j],
        entry["pin_y"],
        entry["delta_y"],
    )
    k = 0 if side == "lo" else 1
    alpha, cross, pin, offset = t[k], q[k], y[k], rise[k]
    formula = [f"({alpha})*run w", f"{RATIO}*({x}-w.pinX)"]
    span = [f"run w*(s*({cross}))", f"height w {x}"]
    if k == 1:
        formula.reverse()
        span.reverse()
    bound = "lowerEnvelope" if k == 0 else "upperEnvelope"
    pin_range = f"s*({pin}) ≤ w.pinY" if k == 0 else f"w.pinY ≤ s*({pin})"
    sign = "Lo" if k == 0 else "Hi"
    return (
        f"  have n{j}{side} : 0 ≤ {x}-w.pinX := by omega\n"
        f"  have tau{j}{side} : {' ≤ '.join(formula)} := by unfold run; rw [rank]; omega\n"
        f"  have p{j}{side} : {pin_range} := by omega\n"
        f"  have {side}{j} : {' ≤ '.join(span)} :=\n"
        f"    {bound} {RATIO} s (run w) ({x}-w.pinX) w.pinY (rise w) ({pin}) ({offset}) ({alpha}) ({cross})\n"
        f"      (by decide) hs dpos n{j}{side} (by decide) p{j}{side} rise{sign} tau{j}{side} (by decide)\n"
    )


def affirm(entry: Record, i: int) -> str:
    script = ""
    for j in (0, 1):
        for side in ("lo", "hi"):
            script += envelope(entry, j, side)
        clo, chi = entry["crossings_y"][j]
        script += (
            f"  have lower{j} : w.lower {i} < s*({clo}) := by omega\n"
            f"  have upper{j} : s*({chi}) < w.upper {i} := by omega\n"
            f"  have pass{j} : OpenAt w w.{('firstFace', 'secondFace')[j]} {i} :=\n"
            f"    ⟨Int.lt_of_lt_of_le (Int.mul_lt_mul_of_pos_left lower{j} dpos) lo{j},\n"
            f"      Int.lt_of_le_of_lt hi{j} (Int.mul_lt_mul_of_pos_left upper{j} dpos)⟩\n"
        )
    return script + "  exact ⟨pass0, pass1⟩"


def deny(entry: Record, i: int, decision: Record) -> str:
    j = decision["face"]
    below = decision["side"] == "below"
    side = "hi" if below else "lo"
    cross = entry["crossings_y"][j][int(below)]
    edge = f"w.{('lower' if below else 'upper')} {i}"
    comparison = [f"s*({cross})", edge]
    if not below:
        comparison.reverse()
    proj = f"pass.{j + 1}.{1 if below else 2}"
    return (
        envelope(entry, j, side)
        + f"  have edge : {' < '.join(comparison)} := by omega\n"
        "  have contrad := Int.mul_lt_mul_of_pos_left edge dpos\n"
        "  intro pass\n"
        + (
            f"  exact (Int.not_lt.mpr (Int.le_of_lt (Int.lt_of_le_of_lt hi{j} contrad))) {proj}"
            if below
            else f"  exact (Int.not_lt.mpr (Int.le_of_lt (Int.lt_of_lt_of_le contrad lo{j}))) {proj}"
        )
    )


def option_proofs(
    options: Record, _answers: dict[str, str], evidence: Record
) -> list[str]:
    if options != OPTIONS:
        raise ValueError("The set of marked guide openings changed.")
    script = []
    for state, name in NAMES.items():
        entry = evidence["readings"][state]
        e, w = f"{name}_evidence", f"{name}_world"
        script.append(f"def {e} : Observed := {observed_term(entry)}")
        script.append(theorem(f"{name}_fits", f"FitsAt {e} 1 {w}", "by decide"))
        script.append(
            theorem(
                f"{name}_compatible",
                f"∃ w : World, FitsAt {e} 1 w",
                f"⟨{w}, {name}_fits⟩",
            )
        )
        kernel = f"∀ (s : Int) (w : World), 0 < s → FitsAt {e} s w → "
        for i, letter in enumerate(options):
            decision = entry["options"][letter]
            proof = affirm(entry, i) if decision["passes"] else deny(entry, i, decision)
            script.append(
                theorem(
                    option_name(name, letter),
                    kernel + proposition("w", i, decision["passes"]),
                    prefix(e, entry, i) + proof,
                )
            )
        winner = entry["answer"]
        script.append(
            theorem(
                f"{name}_source",
                kernel + proposition("w", list(OPTIONS).index(winner), True),
                option_name(name, winner),
            )
        )
    return script


def labels(world: Record) -> dict[str, str]:
    return {"base": world["answers"]["base"], "twin": world["answers"]["omit_1"]}


RECIPE = Recipe(
    CASE.query,
    "boards",
    source,
    exact_proofs,
    check_geometry,
    labels,
    option_proofs=option_proofs,
    lean_sources=Path(__file__).parents[1] / "lean",
)

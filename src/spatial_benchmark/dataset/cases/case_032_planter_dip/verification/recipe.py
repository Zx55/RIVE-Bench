"""Bind calibrated closed observations and exact physical controls to Lean."""

from collections.abc import Sequence
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_032_planter_dip.layout import (
    CAMERAS,
    OPTIONS,
    QUERY,
    SHAPE,
    SOURCE,
    STONE_FRONT,
    STONE_LEFT,
    TANK_HEIGHT,
    WORLDS,
    geometry,
    role_world,
)
from spatial_benchmark.dataset.cases.case_032_planter_dip.verification.evidence import (
    UNIT,
    source,
)
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import interval, theorem
from spatial_benchmark.verification.recipe import Recipe


def labels(world: Record) -> dict[str, str]:
    return {"base": world["answers"]["base"], "twin": world["answers"]["without_3"]}


def check_geometry(layout: Record, world: Record) -> list[str]:
    if world["layout"] != layout or layout != geometry():
        raise ValueError("The capture receipt has the wrong displacement assembly.")
    if world["answers"] != {item.name: item.answer for item in WORLDS}:
        raise ValueError("The world receipt and the checked nearest socket disagree.")
    rows = {(entry["variant"], entry["view"]): entry for entry in world["captures"]}
    public = {(variant, role) for variant in ("base", "twin") for role in SOURCE}
    private = {
        ("base", 10 * i + role) for i in range(1, len(WORLDS)) for role in SOURCE
    }
    if set(rows) != public | private or len(rows) != len(world["captures"]):
        raise ValueError(
            "All six completions must be fully rendered in the same source roles."
        )
    for (variant, view), row in rows.items():
        role, state = role_world(variant, view)
        marks = row["findings"]
        witness = {
            1: "continuous_inner_edges",
            2: "through_flush_window",
            3: "through_flush_window",
            4: "only_perpendicular_front_face",
            5: "four_socket_centers_and_stop_face",
        }[role]
        if (
            marks["world"] != state.name
            or marks["role"] != role
            or list(marks["shape_wh"]) != list(SHAPE)
            or marks["camera_span_mm"] != CAMERAS[role][2]
            or marks[witness] is not True
            or row["camera"]["matrix_world"]
            != rows["base", role]["camera"]["matrix_world"]
        ):
            raise ValueError(f"Camera and feature witness changed in {variant} {view}.")
        if role == 3 and marks["clear_margin_mm"] != state.after - state.face_height:
            raise ValueError(
                "The rendered stone does not agree with the model's submersion."
            )
    if (
        rows["base", 2]["camera"]["matrix_world"]
        != rows["base", 3]["camera"]["matrix_world"]
    ):
        raise ValueError(
            "Before and after do not share the same vertical camera chart."
        )
    return [
        "The empty overhead view exposes all four straight inner lip edges plus two orthogonal metric scales.",
        "Central rays sample air and water on either side of the wet boundary through a flush glass window. The native liquid is a manifold body with the correct conserved volume and a real cavity around the fully submerged stone.",
        "Only the perpendicular face of the sealed solid is visible in its frontal survey, with the two coordinated rulers exposed.",
        "The plane-aligned setup board has four physically recessed and visible openings and a continuous fence face. The renderer checks all selected centers.",
        "All six physical worlds use the same surveyed camera charts and have separate rendered exposures in all five original roles.",
    ]


def name(index: int) -> str:
    if index == 0:
        return "dip_base"
    if index == 3:
        return "dip_twin"
    return f"dip_omit{index}"


def select_values(symbol: str, typ: str, values: Sequence[str]) -> str:
    body = "\n  ".join(f"| {i} => {value}" for i, value in enumerate(values))
    return f"def {symbol} (i : Fin 4) : {typ} :=\n  match i with\n  {body}"


def tuple_term(values: Sequence[object]) -> str:
    return "⟨" + ", ".join(map(str, values)) + "⟩"


def exact_proofs(
    layout: Record, archived: dict[str, str], _observations: Record
) -> list[str]:
    if archived != {"base": WORLDS[0].answer, "twin": WORLDS[3].answer}:
        raise ValueError("The archived exact verdict changed.")
    outputs = ["open PlanterDip"]
    for i, world in enumerate(WORLDS):
        symbol = name(i)
        fields = layout["worlds"][world.name]
        length, depth = fields["tank_inside_spans_mm"]
        before, after = fields["water_levels_mm"]
        width, height = fields["paver_front_dimensions_mm"]
        readings = [length, depth, after - before, width, height]
        v = fields["checks"]["paver_volume_mm3"]
        thickness, denominator = fields["checks"]["stone_depth_mm"]
        pads = fields["socket_center_offsets_mm"]
        prediction = list(OPTIONS).index(fields["answer"])
        outputs.extend(
            [
                f"def {symbol}_world : Reading := {tuple_term([value * UNIT for value in readings])}",
                select_values(
                    f"{symbol}_worldPads", "Int", [str(value * UNIT) for value in pads]
                ),
                theorem(
                    f"{symbol}_gt",
                    f"closest {symbol}_world {symbol}_worldPads {prediction}",
                ),
                theorem(
                    f"{symbol}_conservation_and_fit",
                    f"({length} : Int) * {depth} * {before} = {length} * {depth} * {after} - {v} ∧ "
                    f"{v} * {denominator} = {width} * {height} * {thickness} ∧ 0 < ({denominator} : Int) ∧ "
                    f"{STONE_LEFT + width} < ({length} : Int) ∧ {STONE_FRONT * denominator} + {thickness} < ({depth * denominator} : Int) ∧ "
                    f"{height} < ({after} : Int) ∧ {after} < ({TANK_HEIGHT} : Int)",
                ),
            ]
        )
        for j, letter in enumerate(OPTIONS):
            truth = "" if j == prediction else "¬ "
            outputs.append(
                theorem(
                    f"{symbol}_exact_{letter.lower()}",
                    f"{truth}closest {symbol}_world {symbol}_worldPads {j}",
                )
            )
        if i:
            outputs.append(preservation(i, layout))
    return outputs


def physical_tuple(world: Record, role: int) -> list[int]:
    return (
        world["tank_inside_spans_mm"],
        world["water_levels_mm"][:1],
        world["water_levels_mm"][1:],
        world["paver_front_dimensions_mm"],
        world["socket_center_offsets_mm"],
    )[role - 1]


def preservation(index: int, layout: Record) -> str:
    base = layout["worlds"]["base"]
    changed = layout["worlds"][WORLDS[index].name]
    comparisons = []
    for role in SOURCE:
        a = physical_tuple(base, role)
        b = physical_tuple(changed, role)
        comparison = "≠" if role == index else "="
        comparisons.append(f"(({a} : List Int) {comparison} ({b} : List Int))")
    return theorem(f"{name(index)}_single_role_change", " ∧ ".join(comparisons))


def option_proofs(
    options: Record, _archived: dict[str, str], evidence: Record
) -> list[str]:
    if options != OPTIONS:
        raise ValueError("All four named socket comparisons need separate proofs.")
    outputs = []
    for i, world in enumerate(WORLDS):
        report = evidence["states"][world.name]["reading"]
        symbol = name(i)
        yes = list(OPTIONS).index(report["answer"])
        inputs = report["readings_in_1000ths_mm"]
        pads = report["socket_bands_in_1000ths_mm"]
        sourceTerm = tuple_term([interval(bounds) for bounds in inputs])
        clauses = (
            f"∀ (r : Reading) (p : Fin 4 → Int), observed {symbol}_input r → "
            f"(∀ i, contains ({symbol}_pads i) (p i)) → "
        )
        outputs.extend(
            [
                f"def {symbol}_input : SourceBand := {sourceTerm}",
                select_values(
                    f"{symbol}_pads",
                    "PlanterDip.Band",
                    [interval(bounds) for bounds in pads],
                ),
                theorem(
                    f"{symbol}_compatible",
                    f"observed {symbol}_input {symbol}_world ∧ "
                    f"(∀ i : Fin 4, contains ({symbol}_pads i) ({symbol}_worldPads i))",
                ),
                theorem(f"{symbol}_nonnegative", f"nonnegative {symbol}_input"),
                theorem(
                    f"{symbol}_positive_pads", f"∀ i : Fin 4, 0 ≤ ({symbol}_pads i).lo"
                ),
                theorem(
                    f"{symbol}_robust",
                    f"∀ i : Fin 4, ({yes} : Fin 4) ≠ i → "
                    f"robustNear (volumeBand {symbol}_input) (faceBand {symbol}_input) "
                    f"({symbol}_pads {yes}) ({symbol}_pads i)",
                ),
                theorem(
                    f"{symbol}_source",
                    f"{clauses}closest r p {yes}",
                    f"by intro r p h hp; exact sourceDecision {symbol}_nonnegative h hp "
                    f"{symbol}_positive_pads {symbol}_robust",
                ),
            ]
        )
        for j, letter in enumerate(OPTIONS):
            truth = "" if j == yes else "¬ "
            proof = (
                f"{symbol}_source"
                if j == yes
                else (
                    f"by intro r p h hp; exact rejectOther ({symbol}_source r p h hp) (by decide)"
                )
            )
            outputs.append(
                theorem(
                    option_name(symbol, letter),
                    f"{clauses}{truth}closest r p {j}",
                    proof,
                )
            )
    return outputs


RECIPE = Recipe(
    QUERY,
    "dip",
    source,
    exact_proofs,
    check_geometry,
    labels,
    option_proofs=option_proofs,
    lean_sources=Path(__file__).resolve().parent.parent / "lean",
)

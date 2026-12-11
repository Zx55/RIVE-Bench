"""Bind evaluated Blender geometry and original-source intervals to one Lean instance."""

from fractions import Fraction
from itertools import product
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_019_courtyard_shadow.case import CASE
from spatial_benchmark.dataset.cases.case_019_courtyard_shadow.layout import (
    answer,
    landing,
)
from spatial_benchmark.dataset.cases.case_019_courtyard_shadow.verification.evidence import (
    source,
)
from spatial_benchmark.dataset.packets.originals import VARIANTS
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import interval, point, theorem
from spatial_benchmark.verification.recipe import Recipe

PREFIX = "courtyard_shadow"


def center(box: list[list[int]]) -> list[Fraction]:
    return [Fraction(lo + hi, 2) for lo, hi in zip(*box, strict=True)]


def check_geometry(layout: Record, world: Record) -> list[str]:
    if layout != CASE.layout() or layout != world["authored_layout"]:
        raise ValueError(
            "The authored, rendered, and certified courtyard layouts must agree."
        )
    if len(world["source_capture_checks"]) < 6 or not all(
        capture["direct_ring_excluded"]
        for capture in world["source_capture_checks"].values()
    ):
        raise ValueError("The original captures must conceal the installed ring.")
    for variant, state in layout["states"].items():
        bounds = world["rendered_geometry"][variant]
        if (
            bounds["solar_displacement_mm_per_m"] != state["d"]
            or bounds["screen_box"] != layout["screen_box"]
        ):
            raise ValueError(
                "The sunlight direction or screen differs from the evaluated scene."
            )
        if (
            center(bounds["ring_box"]) != state["ring"]
            or center(bounds["spare_box"])[-1] != state["ring"][-1]
        ):
            raise ValueError(
                "The evaluated rig and installed ring must have the same authored height."
            )
        if (
            bounds["post_box"][1][2] != layout["post_height"]
            or center(bounds["post_box"])[:2] != layout["post_base"]
        ):
            raise ValueError(
                "The evaluated survey post differs from its authored datum."
            )
        for x, box in zip(layout["anchor_x"], bounds["anchor_boxes"], strict=True):
            if center(box)[:2] != [x, state["anchor_y"]]:
                raise ValueError(
                    "An evaluated anchor differs from the query coordinates."
                )
        y, half = state["drain_y"], layout["drain_half"]
        for (left, right), box in zip(
            state["plates"], bounds["plate_boxes"], strict=True
        ):
            if box != [[left, y - half, -18], [right, y + half, 0]]:
                raise ValueError(
                    "An evaluated plate does not span exactly the authored drain patch."
                )
        ray = bounds["mesh_shadow_checks"]
        if (
            ray["rim"] != ["Installed suspended ring"] * 2
            or ray["hole"] is not None
            or ray["screen"] != "Continuous privacy screen"
            or ray["post"] != "Reference top cap"
        ):
            raise ValueError(
                "The ring rim, hole, screen, and post ray witnesses did not check."
            )
        if answer(layout, state) != world["answers"][variant]:
            raise ValueError(
                "The archived label differs from the exact crossing verdict."
            )
    return [
        "matching layout, evaluated sun, and continuous screen",
        "evaluated ring and spare height, metre post, four anchors and full-width cover plates",
        "physical sunlight occlusion by ring rim, open center, screen and reference-post cap",
        "evaluated source frusta exclude the installed ring",
        "exact finite-drain crossing verdicts",
    ]


def labels(world: Record) -> dict[str, str]:
    return {variant: world["answers"][variant] for variant in VARIANTS}


def finite(strings: list[str]) -> str:
    expr = strings[-1]
    for i in range(len(strings) - 2, -1, -1):
        expr = f"if i.val = {i} then {strings[i]} else {expr}"
    return f"(fun i => {expr})"


def literal(world: str, i: int, covered: bool) -> str:
    predicate = f"option {world} {i}"
    return predicate if covered else f"¬ ({predicate})"


def all_verdicts(world: str, letters: str) -> str:
    return " ∧ ".join(
        literal(world, i, letter in letters) for i, letter in enumerate("ABCD")
    )


def world_expr(layout: Record, state: Record) -> str:
    x, y, h = state["ring"]
    shadow = [int(v) for v in landing([x, y], h, state["d"])]
    drain, half = state["drain_y"], layout["drain_half"]
    return (
        f"⟨{point([x, y])}, {point(state['d'])}, {point(shadow)}, {h}, "
        f"{drain - half}, {drain + half}, {state['anchor_y']}, "
        f"{finite(list(map(str, layout['anchor_x'])))}, {finite(list(map(interval, state['plates'])))}⟩"
    )


def world_proofs(
    layout: Record, archived: dict[str, str], observed: Record
) -> list[str]:
    result = ["open Courtyard"]
    for variant, state in layout["states"].items():
        name = f"{PREFIX}_{variant}"
        actual = answer(layout, state)
        if archived[variant] != actual:
            raise ValueError("The frozen answer is inconsistent with the query proof.")
        result.append(f"def {name}_world : World := {world_expr(layout, state)}")
        result.append(theorem(f"{name}_world_shadow", f"SunProjection {name}_world"))
        result.append(theorem(f"{name}_gt", all_verdicts(f"{name}_world", actual)))
    for index, state in layout["controls"].items():
        name = f"{PREFIX}_omit_{index}"
        control = answer(layout, state)
        if control == archived["base"]:
            raise ValueError(f"Leave-one-out world {index} must change an answer.")
        result.append(f"def {name}_world : World := {world_expr(layout, state)}")
        result.append(
            theorem(f"{name}_different_gt", all_verdicts(f"{name}_world", control))
        )
    return result


def observation_expr(bounds: Record) -> str:
    fields = [
        interval(bounds[key])
        for key in (
            "castX",
            "castY",
            "driftX",
            "driftY",
            "height",
            "south",
            "north",
            "anchorY",
        )
    ]
    fields.extend(
        finite(list(map(interval, bounds[key])))
        for key in ("anchorX", "lowEdge", "highEdge")
    )
    return "⟨" + ", ".join(fields) + "⟩"


def transfer(b: Record, axis: str) -> tuple[tuple[int, int], tuple[int, int]]:
    values = [
        1000 * s - h * d
        for s, h, d in product(b[f"cast{axis}"], b["height"], b[f"drift{axis}"])
    ]
    lo, hi = min(values), max(values)
    return (lo, hi), ((lo - 1000) // 1000, -(-(hi + 1000) // 1000))


def target_proof(prefix: str, b: Record) -> tuple[str, list[tuple[int, int]]]:
    lx, tx = transfer(b, "X")
    ly, ty = transfer(b, "Y")
    obs = f"{prefix}_obs"
    result = f"""def {prefix}_tx : Band := {interval(tx)}
def {prefix}_ty : Band := {interval(ty)}

theorem {prefix}_target (w : World) (fit : Fits w {obs}) :
    {prefix}_tx.Holds w.target.x ∧ {prefix}_ty.Holds w.target.y := by
  obtain ⟨projection, castX, castY, driftX, driftY, height, _⟩ := fit
  exact ⟨targetIn (by decide : CornerTransfer {obs}.castX {obs}.height {obs}.driftX {interval(lx)})
      castX height driftX projection.1 (by decide) (by decide),
    targetIn (by decide : CornerTransfer {obs}.castY {obs}.height {obs}.driftY {interval(ly)})
      castY height driftY projection.2 (by decide) (by decide)⟩"""
    return result, [tx, ty]


def strict_sign(
    bounds: Record,
    target: list[tuple[int, int]],
    anchor: int,
    y: str,
    edge: str,
    p: int,
    sign: int,
) -> bool:
    tested = product(
        *target,
        bounds["anchorX"][anchor],
        bounds["anchorY"],
        bounds[y],
        bounds[edge][p],
    )
    return all(
        sign * ((x - e) * (ay - r) + (a - e) * (r - ty)) > 0
        for x, ty, a, ay, r, e in tested
    )


def sign_term(
    prefix: str, anchor: int, depth: str, edge: str, plate: int, sign: int
) -> str:
    obs = f"{prefix}_obs"
    ref_edge = "lower" if edge == "lowEdge" else "upper"
    return (
        f"signIn (by decide : CornerSign {prefix}_tx {prefix}_ty ({obs}.anchorX {anchor}) "
        f"{obs}.anchorY {obs}.{depth} ({obs}.{edge} {plate}) ({sign})) "
        f"target.1 target.2 (anchorX {anchor}) anchorY {depth} ({ref_edge} {plate})"
    )


def positive_proof(prefix: str, anchor: int, plate: int) -> str:
    result = [
        f"  apply coverage w {anchor} {plate}",
        "  · exact alongOfBands target.2 south north anchorY (by decide) (by decide) (by decide)",
    ]
    for y in ("south", "north"):
        result.extend(
            [
                "  · constructor",
                f"    · simpa using {sign_term(prefix, anchor, y, 'lowEdge', plate, 1)}",
                f"    · have sign := {sign_term(prefix, anchor, y, 'highEdge', plate, -1)}",
                "      rw [Int.neg_mul, Int.one_mul] at sign",
                "      omega",
            ]
        )
    return "\n".join(result)


def negative_proof(
    prefix: str, anchor: int, bounds: Record, target: list[tuple[int, int]]
) -> str:
    result = [f"  apply excludeEach w {anchor}"]
    for plate in range(2):
        blockers = [
            (depth, edge, sign)
            for depth in ("south", "north")
            for edge, sign in (("lowEdge", -1), ("highEdge", 1))
            if strict_sign(bounds, target, anchor, depth, edge, plate, sign)
        ]
        if not blockers:
            raise ValueError(
                f"Source intervals do not exclude anchor {anchor + 1} from plate {plate + 1}."
            )
        depth, edge, sign = blockers[0]
        hypothesis = "covered.1" if depth == "south" else "covered.2"
        witness = f"{hypothesis}.1" if edge == "lowEdge" else f"{hypothesis}.2"
        result.extend(
            [
                "  · intro covered",
                f"    have sign := {sign_term(prefix, anchor, depth, edge, plate, sign)}",
                f"    have conflict := {witness}",
            ]
        )
        result.append(
            "    rw [Int.neg_mul, Int.one_mul] at sign"
            if sign == -1
            else "    rw [Int.one_mul] at sign"
        )
        result.append("    omega")
    return "\n".join(result)


def option_proofs(
    options: dict[str, str], answers: dict[str, str], observed: Record
) -> list[str]:
    if options != CASE.options:
        raise ValueError(
            "The options no longer match the four visible numbered anchors."
        )
    result = []
    for variant in VARIANTS:
        b = observed["observed_mm"][variant]
        prefix = f"{PREFIX}_{variant}"
        obs, world = f"{prefix}_obs", f"{prefix}_world"
        result.append(f"def {obs} : Observations := {observation_expr(b)}")
        result.append(
            theorem(
                f"{prefix}_source_has_witness",
                f"∃ w : World, Fits w {obs}",
                f"⟨{world}, by decide⟩",
            )
        )
        tgt, band = target_proof(prefix, b)
        result.append(tgt)
        common = (
            f"  have target := {prefix}_target w fit\n"
            "  obtain ⟨_, _, _, _, _, _, south, north, anchorY, anchorX, lower, upper⟩ := fit\n"
        )
        verdicts = []
        for i, letter in enumerate("ABCD"):
            matches = letter in answers[variant]
            if matches:
                plates = [
                    p
                    for p in range(2)
                    if all(
                        strict_sign(b, band, i, y, edge, p, sign)
                        for y in ("south", "north")
                        for edge, sign in (("lowEdge", 1), ("highEdge", -1))
                    )
                ]
                if not plates:
                    raise ValueError(
                        f"Source intervals do not guarantee full coverage for anchor {i + 1}."
                    )
                proof = positive_proof(prefix, i, plates[0])
            else:
                proof = negative_proof(prefix, i, b, band)
            name = option_name(prefix, letter)
            verdicts.append(f"{name} w fit")
            result.append(
                f"theorem {name} (w : World) (fit : Fits w {obs}) : {literal('w', i, matches)} := by\n"
                f"{common}{proof}\n#print axioms {name}"
            )
        result.append(
            theorem(
                f"{prefix}_source",
                f"∀ w, Fits w {obs} → {all_verdicts('w', answers[variant])}",
                f"fun w fit => ⟨{', '.join(verdicts)}⟩",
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
    option_proofs=option_proofs,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
    multiple_select=True,
)

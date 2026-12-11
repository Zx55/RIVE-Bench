"""Produce all option, world, source-interval and matched-omission certificates."""

from math import dist
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_035_bakery_transfer.case import CASE
from spatial_benchmark.dataset.cases.case_035_bakery_transfer.layout import (
    DROP_RADIUS,
    EXPECTED,
    FILM,
    OPTIONS,
    geometry as authored,
    world_name,
)
from spatial_benchmark.dataset.cases.case_035_bakery_transfer.verification.evidence import (
    source,
)
from spatial_benchmark.dataset.packets.originals import VARIANTS
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe

NAMES = {
    "base": "bakery_base",
    "omit_2": "bakery_twin",
    "omit_1": "bakery_omit_1",
    "omit_3": "bakery_omit_3",
}
EDGES = ("left", "right", "near", "far")


def check_geometry(geometry: Record, rendered: Record) -> list[str]:
    if geometry != authored() or rendered["authored_layout"] != geometry:
        raise ValueError(
            "The frozen case and inspected meshes use different metric geometry."
        )
    rows = {
        (row["variant"], row["view"]): row for row in rendered["captures_inspected"]
    }
    required = {(cap.variant, cap.view.id) for cap in CASE.captures(rendered["stage"])}
    if set(rows) != required or len(rows) != len(rendered["captures_inspected"]):
        raise ValueError(
            "Missing or duplicate original or matched control render receipts."
        )
    for (variant, view), row in rows.items():
        role = view % 10
        state = world_name(variant, view)
        found = row["findings"]
        spec = geometry["worlds"][state]
        span = FILM[role][1]
        if (
            found["world"] != state
            or found["original"] != role
            or found["answer"] != spec["answer"]
            or found["projection"] != "ORTHO"
            or abs(found["orthographic_width_m"] - span) > 1e-5
            or dist(found["camera_normal"], (0, 0, -1)) > 1e-6
            or row["camera"]["matrix_world"]
            != rows["base", role]["camera"]["matrix_world"]
        ):
            raise ValueError(
                "A capture no longer represents the fixed geometric variant and optical chart."
            )
        if role == 2:
            for i, (x, y) in enumerate(spec["discharge"], 1):
                (color,) = [
                    m["label"]
                    for m in spec["mouths"]
                    if m["left"] + DROP_RADIUS < x < m["right"] - DROP_RADIUS
                    and m["near"] + DROP_RADIUS < y < m["far"] - DROP_RADIUS
                ]
                grid = found["gate_visibility"][str(i)]
                if (
                    grid["closed_top_hits"] != [f"Opaque gate shutter {i}"] * 9
                    or grid["open_grid_hits"] != [f"Tub {color} bottom"] * 9
                ):
                    raise ValueError(
                        "A realized shutter or vertical source-to-tub mesh sweep failed."
                    )
        if role == 3 and set(found["tub_mouths"]) != set(OPTIONS):
            raise ValueError(
                "The lifted receiver view no longer exposes all four distinct mouths."
            )

    if any(
        state["minimum_guide_gap_mm"] <= 24 for state in geometry["worlds"].values()
    ):
        raise ValueError(
            "The divider thickness may overlap neighboring guide envelopes."
        )
    if (
        rows["base", 2]["camera"]["matrix_world"]
        == rows["base", 3]["camera"]["matrix_world"]
    ):
        raise ValueError(
            "The receiver photograph must use its independently registered chart."
        )
    return [
        "All four guide centerlines interpolate monotonically on one deck and then remain laterally fixed. Their enclosures also remain disjoint after allowing for the physical dividers.",
        "All four gate lips exactly overlap opaque shutters in the closed views and the open round aperture has room for the entire test piece.",
        "The actual evaluated open meshes pass nine vertical samples per gate to the identified tub floor. The continuous swept bounding boxes also miss every fixed support.",
        "An asymmetric rail and four independent bolts identify the two separately framed orthographic receiver charts. The shutters and terminal plate are removed only in the photographed service pose.",
    ]


def record(*values: object) -> str:
    return "⟨" + ", ".join(str(v) for v in values) + "⟩"


def arms(terms: dict[str, str]) -> str:
    return (
        "(fun "
        + " ".join(f"| .{letter.lower()} => {term}" for letter, term in terms.items())
        + ")"
    )


def world_term(value: Record) -> str:
    gates = "[" + ", ".join(record(*p) for p in value["discharge"]) + "]"
    mouths = {
        mouth["label"]: record(*(mouth[key] for key in EDGES))
        for mouth in value["mouths"]
    }
    return record(value["marked_intake"], gates, arms(mouths), value["drop_radius_mm"])


def box(lo: list[int], hi: list[int]) -> str:
    return record(*(record(a, b) for a, b in zip(lo, hi, strict=True)))


def affirmative_term(world: str, letter: str, answer: str) -> str:
    term = f"Passes {world} .{letter.lower()}"
    return term if letter == answer else f"¬ {term}"


def all_options(world: str, answer: str) -> str:
    return " ∧ ".join(affirmative_term(world, letter, answer) for letter in OPTIONS)


def exact_proofs(
    layout: Record, answers: dict[str, str], _evidence: Record
) -> list[str]:
    if answers != {"base": EXPECTED["base"], "twin": EXPECTED["omit_2"]}:
        raise ValueError(
            "The frozen pair of geometric queries did not produce their checked labels."
        )
    supports = (
        "["
        + ", ".join(box(lo, hi) for lo, hi in layout["fixed_support_boxes_mm"])
        + "]"
    )
    output = [
        "open BakeryTransfer",
        f"def fixedSupports : List Block := {supports}",
        theorem(
            "bakery_order_from_disjoint_same_deck",
            "∀ (a b c d : Int), 0 ≤ a → a < b → b < c → c < d → d ≤ 3 → a = 0 ∧ b = 1 ∧ c = 2 ∧ d = 3",
            "orderedFourRanks",
        ),
    ]
    for key, data in layout["worlds"].items():
        stem = NAMES[key]
        name = f"{stem}_world"
        answer = data["answer"]
        output.append(f"def {name} : World := {world_term(data)}")
        output.append(
            theorem(
                f"{stem}_fixed_support_volume",
                f"{name}.gates.all (fun p => clearFromSupports fixedSupports (fullSweep p {DROP_RADIUS} "
                f"{layout['gate_z_mm']} {layout['mouth_rim_z_mm']})) = true",
            )
        )
        output.append(
            theorem(
                f"{stem}_open_gate_full_piece",
                f"({DROP_RADIUS} : Int) < {layout['gate_radius_mm']}",
            )
        )
        identifiers = [f"{stem}_world_option_{letter.lower()}" for letter in OPTIONS]
        output.extend(
            theorem(identifier, affirmative_term(name, letter, answer))
            for identifier, letter in zip(identifiers, OPTIONS, strict=True)
        )
        output.append(
            theorem(f"{stem}_gt", all_options(name, answer), record(*identifiers))
        )

    for role, left in {
        1: ("gates", "mouths"),
        2: ("markedIntake", "mouths"),
        3: ("markedIntake", "gates"),
    }.items():
        candidate = f"{NAMES[f'omit_{role}']}_world"
        equalities = []
        for field in left:
            if field == "mouths":
                equalities.append(
                    " ∧ ".join(
                        f"({candidate}.mouths .{p.lower()} = bakery_base_world.mouths .{p.lower()})"
                        for p in OPTIONS
                    )
                )
            else:
                equalities.append(f"{candidate}.{field} = bakery_base_world.{field}")
        output.append(
            theorem(
                f"bakery_omit_{role}_retains_other_world_features",
                " ∧ ".join(equalities),
            )
        )
    return output


def evidence_term(value: Record) -> str:
    point = record(*(record(*band) for band in value["selected_gate_xy_bands_mm"]))
    mouths = {
        letter: record(*(record(*bound) for bound in values))
        for letter, values in value["mouth_edge_bands_mm_left_right_near_far"].items()
    }
    return record(value["rank_zero_based_from_green"], point, arms(mouths), DROP_RADIUS)


def option_bound(name: str, letter: str, answer: str, observed: str) -> str:
    affirmative = letter == answer
    predicate = "clearedMouth" if affirmative else "¬ clearedMouth"
    return theorem(
        f"{name}_bound",
        f"∀ (p : BakeryTransfer.Point) (m : Mouth), ContainsPoint {observed}.gate p → "
        f"ContainsMouth ({observed}.mouths .{letter.lower()}) m → {predicate} m p {observed}.radius",
        f"by\n  intro p m hp hm\n  change ContainsPoint {observed}.gate p at hp\n"
        f"  simp only [{observed}, ContainsPoint, ContainsMouth, In, clearedMouth] at *\n  omega",
    )


def source_proofs(
    options: dict[str, str], answers: dict[str, str], evidence: Record
) -> list[str]:
    if options != OPTIONS:
        raise ValueError("The four option names must match the actual tub colors.")
    output = []
    for key, stem in NAMES.items():
        evidence_key = "twin" if key == "omit_2" else key
        reading = evidence["readings"][evidence_key]
        answer = EXPECTED[key]
        if reading["answer"] != answer or (
            evidence_key in VARIANTS and answers[evidence_key] != answer
        ):
            raise ValueError("Raw source bounds and exact ground truth do not agree.")
        observed = f"{stem}_seen"
        w = f"{stem}_world"
        output.extend(
            (
                f"def {observed} : Evidence := {evidence_term(reading)}",
                theorem(
                    f"{stem}_consistency",
                    f"Admissible {observed} {w}",
                    "by\n  refine ⟨by decide, by decide, by decide, ?_⟩\n  intro pick\n  cases pick <;> decide",
                ),
                theorem(
                    f"{stem}_source_has_world",
                    f"∃ w : World, Admissible {observed} w",
                    record(w, f"{stem}_consistency"),
                ),
            )
        )
        options_proved = []
        for letter in OPTIONS:
            name = option_name(stem, letter)
            options_proved.append(f"{name} w h")
            output.append(option_bound(name, letter, answer, observed))
            method = "verifiedOption" if letter == answer else "rejectedOption"
            output.append(
                theorem(
                    name,
                    f"∀ w : World, Admissible {observed} w → {affirmative_term('w', letter, answer)}",
                    f"fun _ h => {method} h {name}_bound",
                )
            )
        output.append(
            theorem(
                f"{stem}_source",
                f"∀ w : World, Admissible {observed} w → {all_options('w', answer)}",
                f"fun w h => {record(*options_proved)}",
            )
        )
    return output


def labels(world: Record) -> dict[str, str]:
    return {
        variant: world["authored_layout"]["worlds"][world_name(variant, 1)]["answer"]
        for variant in VARIANTS
    }


RECIPE = Recipe(
    CASE.query,
    "bakery",
    source,
    exact_proofs,
    check_geometry,
    labels,
    option_proofs=source_proofs,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
)

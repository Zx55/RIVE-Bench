"""Check world geometry and signed evidence of the laddered gravity route."""

from __future__ import annotations

from pathlib import Path

from PIL import Image

from spatial_benchmark.dataset.artifacts import read_json
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_034_gravity_test_stand.case import CASE
from spatial_benchmark.dataset.cases.case_034_gravity_test_stand.layout import (
    CONTROLS,
    FRAME,
    STATES,
    cups,
    deck_z,
    disposition,
)
from spatial_benchmark.dataset.cases.case_034_gravity_test_stand.verification.evidence import (
    READERS,
    SLOTS,
)
from spatial_benchmark.dataset.packets.originals import VARIANTS, original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import millimetres, theorem
from spatial_benchmark.verification.recipe import Recipe

LETTERS = "ABCD"
PUBLIC_PREMISES = (
    "The fixed handle, bolted sleeve and feeder chassis move as one rigid frame.",
    "A ball released through the sleeve drops straight onto the deck and rolls within the lane it lands in.",
)
VISIBLE_CUES = {
    1: ("sleeve_rim", "cap", "handle", "frame_0", "frame_1"),
    2: ("handle", "dock_l_front", "dock_l_back", "dock_r_front", "dock_r_back"),
    3: (
        "deck_l",
        "deck_r",
        "deck_centre_l",
        "deck_centre_r",
        *(f"mouth_{slot}" for slot in SLOTS),
    ),
    4: (
        *(f"tip_rim_{slot}" for slot in SLOTS),
        *(f"label_{letter}" for letter in LETTERS),
    ),
}


def label_map(world: Record) -> dict[str, str]:
    return {name: world["answers"][name] for name in VARIANTS}


def check_geometry(geometry: Record, world: Record) -> list[str]:
    if geometry != CASE.layout() or world["authored_layout"] != geometry:
        raise ValueError("The evaluated equipment and archived geometry differ.")
    expected = {key: disposition(state)["answer"] for key, state in STATES.items()}
    if expected != world["answers"]:
        raise ValueError(
            "The archived cup verdicts do not match the rigid poses and deck."
        )
    captures = world["captures_inspected"]
    shots = {(item["variant"], item["view"]): item for item in captures}
    if len(shots) != len(captures) or set(shots) != {
        (name, view) for name in VARIANTS for view in (*range(1, 5), *CONTROLS)
    }:
        raise ValueError(
            "Expected source views and all three separately rendered controls."
        )
    for (variant, view), row in shots.items():
        source = row["findings"]
        state_name, photo = CONTROLS.get(view, (variant, view))
        state = STATES[state_name]
        sign = int(state["low_end_sign"])
        continuous = source["continuous_lane"]
        if (
            source["state"] != state_name
            or source["photograph"] != photo
            or source["route"] != disposition(state)
            or continuous["z_start_m"] != deck_z(-FRAME["deck_end"], sign)
            or continuous["z_stop_m"] != deck_z(FRAME["deck_end"], sign)
            or continuous["x_start_m"] >= continuous["x_stop_m"]
            or continuous["cross_slope"] != 0
            or continuous["separate_chute_drop_m"] <= 0
        ):
            raise ValueError(
                f"Render did not attest the routed geometry in {variant}/{view}."
            )
        marks = source["projection_marks"]
        missing = [name for name in VISIBLE_CUES[photo] if not marks[name]["visible"]]
        if missing:
            raise ValueError(f"Missing camera support in {variant}/{view}: {missing}")
        if photo == 2 and marks["sleeve_rim"]["visible"]:
            raise ValueError(
                f"The covered original leaks the red drop sleeve in {variant}/{view}."
            )
    return [
        "fixed sleeve transport and exact signed deck-end routing",
        "continuous longitudinal incline, level transverse track and four separate chute envelopes",
        "evaluated Blender ray support for the visible key, guide edges, chute mouths, outlet rims and cup labels",
        "all four matched alternate worlds have corresponding RGB captures",
    ]


def source(root: Path, geometry: Record, world: Record) -> Record:
    observations = read_json(root / "observations.json")
    if observations["premises"] != list(PUBLIC_PREMISES):
        raise ValueError("Public motion and rigid attachment premises changed.")
    captured = {
        (row["variant"], row["view"]): row for row in world["captures_inspected"]
    }
    abstracts = {}
    for variant, images in original_images(root).items():
        if [entry["view"] for entry in images] != [1, 2, 3, 4]:
            raise ValueError("Use the four originals in the reviewed order.")
        measured = {}
        for image, frame, read in zip(
            images, observations["frames"][variant], READERS, strict=True
        ):
            shot = captured[(variant, image["view"])]
            if (
                image["sha256"] != frame["sha256"]
                or image["sha256"] != shot["sha256"]
                or image["view"] != frame["view"]
            ):
                raise ValueError(
                    "An annotation must bind the exact original and capture receipt."
                )
            with Image.open(root / image["path"]) as picture:
                if list(picture.size) != shot["findings"]["native_size_px"]:
                    raise ValueError(
                        "Original raster dimensions differ from the capture."
                    )
                measured |= read(frame, picture.convert("RGB"))
        abstracts[variant] = measured
    return observations | {"visual_relations": abstracts}


def receiver_term(slots: dict[str, str]) -> str:
    return "⟨" + ", ".join(f".{slots[key].lower()}" for key in SLOTS) + "⟩"


def bool_term(value: bool) -> str:
    return "true" if value else "false"


def option_claim(world: str, letter: str, chosen: str) -> str:
    claim = f"option {world} .{letter.lower()}"
    return claim if letter == chosen else f"¬ ({claim})"


def world_proofs(
    geometry: Record, answers: dict[str, str], evidence: Record
) -> list[str]:
    dimensions = geometry["frame"]
    deck_length = millimetres(dimensions["deck_end"])
    deck_width = millimetres(dimensions["deck_half_width"])
    drive = [
        deck_length,
        deck_width,
        13,
        22,
        45,
        18,
        792,
        1095,
        32,
        598,
        1203,
        60,
        64,
        180,
        607,
        356,
        93,
    ]
    lines = [
        "open GravityStand",
        "def gravity_guide : Guide := ⟨" + ", ".join(map(str, drive)) + "⟩",
        "#print axioms GravityStand.fallsRight",
        "#print axioms GravityStand.fallsLeft",
    ]
    for name, state in STATES.items():
        prefix = f"gravity_{name}"
        world = f"{prefix}_world"
        direction = int(state["low_end_sign"])
        left, right = (
            millimetres(round(deck_z(sign * dimensions["deck_end"], direction), 3))
            for sign in (-1, 1)
        )
        mount = [millimetres(state[axis]) for axis in ("sleeve_u", "sleeve_v")]
        heading = bool_term(state["feeder_quarter_turns"] == 1)
        exact = disposition(state)["answer"]
        if name in VARIANTS and exact != answers[name]:
            raise ValueError(f"Authored answer differs for {name}.")
        lines.append(
            f"def {world} : World := ⟨{mount[0]}, {mount[1]}, {heading}, "
            f"{left}, {right}, {receiver_term(cups(state))}⟩"
        )
        lines.append(
            theorem(
                f"{prefix}_guide_clearance", f"guideClearance gravity_guide {world}"
            )
        )
        comparison = "<" if direction == 1 else ">"
        lemma = "fallsRight" if direction == 1 else "fallsLeft"
        lines.append(
            theorem(
                f"{prefix}_whole_lane_monotone",
                f"∀ a b : Int, a < b → heightNumerator {world} {deck_length} b "
                f"{comparison} heightNumerator {world} {deck_length} a",
                f"fun _ _ h => {lemma} {world} h (by decide)",
            )
        )
        propositions = [option_claim(world, letter, exact) for letter in LETTERS]
        for letter, proposition in zip(LETTERS, propositions, strict=True):
            lines.append(
                theorem(f"{prefix}_world_option_{letter.lower()}", proposition)
            )
        gt = f"{prefix}_gt" if name in VARIANTS else f"{prefix}_control"
        lines.append(theorem(gt, " ∧ ".join(propositions)))
    return lines


def source_proofs(
    options: dict[str, str], answers: dict[str, str], evidence: Record
) -> list[str]:
    if options != CASE.options:
        raise ValueError("The public options differ from the four cup predicates.")
    lines = []
    for variant in VARIANTS:
        name = f"gravity_{variant}"
        relations = evidence["visual_relations"][variant]
        label = answers[variant]
        world = f"{name}_world"
        source_name = f"{name}_originals"
        bits = [
            bool_term(relations[key])
            for key in ("toward_handle", "handle_far", "low_right")
        ]
        lines.extend(
            [
                f"def {source_name} : Evidence := ⟨{', '.join(bits)}, {receiver_term(relations['receivers'])}⟩",
                theorem(f"{name}_world_conforms", f"Admissible {source_name} {world}"),
                theorem(
                    f"{name}_source_has_witness",
                    f"∃ w : World, Admissible {source_name} w",
                    f"⟨{world}, {name}_world_conforms⟩",
                ),
            ]
        )
        claims, terms = [], []
        for letter in LETTERS:
            proposition = option_claim("w", letter, label)
            lemma = "optionTrue" if letter == label else "optionFalse"
            term = option_name(name, letter)
            statement = f"theorem {term} (w : World) (h : Admissible {source_name} w) : {proposition}"
            lines.append(
                f"{statement} :=\n  GravityStand.{lemma} h (by decide)\n#print axioms {term}"
            )
            claims.append(proposition)
            terms.append(f"{term} w h")
        lines.append(
            theorem(
                f"{name}_source",
                f"∀ w : World, Admissible {source_name} w → " + " ∧ ".join(claims),
                f"fun w h => ⟨{', '.join(terms)}⟩",
            )
        )
    return lines


RECIPE = Recipe(
    CASE.query,
    "gravity",
    source,
    world_proofs,
    check_geometry,
    label_map,
    option_proofs=source_proofs,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
)

"""Bind the reviewed doorway and floor measurements to the sweep certificate."""

from pathlib import Path

from spatial_benchmark.dataset.artifacts import read_json, sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.packets.originals import original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe

from spatial_benchmark.dataset.cases.case_070_laundry_door_swing.layout import (
    OPTIONS,
    QUERY,
    SOURCE,
    geometry,
)

OBJECTS = ("wicker_hamper", "oak_stool", "coat_stand")
LANDMARKS = {
    1: ("washer_window", "upper_panel"),
    3: (
        "laundry_hinge",
        "laundry_lower_tip",
        "laundry_upper_panel",
        "linen_upper_panel",
        "oak_stool_witness",
        "wicker_hamper_witness",
        "coat_stand_witness",
    ),
}
ANSWERS = {"base": "B", "twin": "D", "rooms": "A"}


def labels(_world: Record) -> dict[str, str]:
    return {variant: ANSWERS[variant] for variant in ("base", "twin")}


def check_geometry(layout: Record, world: Record) -> list[str]:
    if (
        layout != geometry()
        or world["authored_layout"] != layout
        or world["stage"] != "dressed"
    ):
        raise ValueError("The assessed scene does not match the dressed hallway.")
    captures = {(row["variant"], row["view"]): row for row in world["captures"]}
    expected = {("base", n) for n in (1, 2, 3, 4, 11, 12, 13)} | {
        ("twin", n) for n in (1, 2, 3)
    }
    if set(captures) != expected or len(captures) != len(world["captures"]):
        raise ValueError("The candidate pool is missing a base or control capture.")

    for (variant, index), row in captures.items():
        captured = row["findings"]
        role = index % 10
        state = (
            "rooms" if index > 10 else ("clear_stool" if variant == "twin" else "base")
        )
        rays = captured["rays"]
        if (
            captured["role"] != role
            or captured["world"] != state
            or captured["device"] != "CPU"
        ):
            raise ValueError(f"Wrong state in {variant}/{index}.")
        if role == 1:
            panel = "Linen moving leaf" if index == 11 else "Laundry moving leaf"
            matches = {"washer_window": "Front-loading washer", "upper_panel": panel}
        elif role == 2:
            matches = {
                "hamper_lid": "Wicker hamper",
                "lower_panel": "Linen moving leaf",
            }
            if captured["projections"]["upper_panel_bottom"][1] >= 0:
                raise ValueError(
                    "The extra exposes the identifying upper panel of the other leaf."
                )
        elif role == 3:
            matches = {
                "laundry_upper_panel": "Laundry moving leaf",
                "linen_upper_panel": "Linen moving leaf",
                "oak_stool_witness": "Oak stool",
                "wicker_hamper_witness": "Wicker hamper",
                "coat_stand_witness": "Coat stand",
            }
        else:
            matches = {}
        if any(rays.get(key) != value for key, value in matches.items()):
            raise ValueError(f"Occluded visual witness in {variant}/{index}: {rays}.")

    for role in (1, 2, 3):
        if captures["base", role]["camera"] != captures["twin", role]["camera"]:
            raise ValueError("The clearance control moved the camera.")

    return [
        "Both room captures expose the appliance and that room's own upper door panel.",
        "The wide hallway shot exposes both distinct panels and each queried obstacle.",
        "The supplemental close-up sees the linen-room lower panel with the hamper, outside the frame of its upper panel.",
        "The same metric hall geometry and fixed cameras serve the swept-contact and clear-stool comparisons.",
        "Casing and hinge plates west of each pivot are behind the hinge axis. The leaf and latch-side handle stay short of the opposite jamb while opening from 27 degrees.",
        "The header and threshold are vertically separated from the leaf. The wall shelf, art, entry fixtures, and soft runner are outside the sweep in plan; the washer, shelf, and toiletries are behind the doorway wall.",
    ]


def source(root: Path, _layout: Record, world: Record) -> Record:
    path = root / "observations.json"
    evidence = read_json(path)
    if evidence["inputs_sha256"] != sha((root / "inputs.json").read_bytes()):
        raise ValueError("The source measurements refer to a changed input manifest.")
    images = original_images(root)
    captures = {(c["variant"], c["view"]): c for c in world["captures"]}
    for variant, rows in images.items():
        if tuple(row["view"] for row in rows) != SOURCE:
            raise ValueError(
                "The smallest source packet requires the washer and hall photographs."
            )
        marks = evidence["variants"][variant]
        if marks["room_has_glazed_leaf"] is not True:
            raise ValueError("The observed washer belongs to the glazed leaf.")
        for row in rows:
            view = row["view"]
            feature = marks["views"][str(view)]
            capture = captures[variant, view]
            if feature["sha256"] != row["sha256"] or row["sha256"] != capture["sha256"]:
                raise ValueError("A measured source lost its exact RGB binding.")
            for witness in LANDMARKS[view]:
                measured = feature["pixels"][witness]
                projected = capture["findings"]["projections"][witness]
                if (
                    max(abs(a - b) for a, b in zip(measured, projected, strict=True))
                    > 27
                ):
                    raise ValueError(
                        f"The reviewed pixel {witness} moved outside its uncertainty."
                    )
    return evidence


def mm(value: float) -> int:
    return round(value * 1000)


def term(items: list[object]) -> str:
    return "⟨" + ", ".join(map(str, items)) + "⟩"


def world_term(layout: Record, state: str) -> str:
    door = layout["doors"]["linen" if state == "rooms" else "laundry"]
    hx, hy = door["hinge"]
    glazed = "false" if state == "rooms" else "true"
    initial = "true" if door["open_degrees"] < 45 else "false"
    leaf = term([glazed, initial, mm(door["width"]), 970, 100])
    objects = []
    for name in OBJECTS:
        obj = layout["furniture"][name]
        x, y = (
            layout["control_stool_axis"]
            if name == "oak_stool" and state == "twin"
            else obj["axis"]
        )
        objects.append(term([mm(x - hx), mm(hy - y), mm(obj["radius"])]))
    return term([leaf, *objects])


def name(state: str) -> str:
    return f"laundry_{state}"


def proofs(layout: Record, archived: dict[str, str], _evidence: Record) -> list[str]:
    if archived != labels({}):
        raise ValueError("The archived verdict does not match the geometry.")
    results = ["open LaundrySweep"]
    for variant, key in ANSWERS.items():
        tag = name(variant)
        correct = list(OPTIONS).index(key)
        results += [
            f"def {tag}_world : World := {world_term(layout, variant)}",
            theorem(f"{tag}_gt", f"Verdict (exactHits {tag}_world) {correct}"),
            theorem(
                f"{tag}_motion_consistent",
                f"Motion {tag}_world (exactHits {tag}_world)",
                "by unfold Motion ContactLaws exactHits; decide",
            ),
        ]
        for i, letter in enumerate(OPTIONS):
            negate = "" if correct == i else "¬ "
            results.append(
                theorem(
                    f"{tag}_exact_{letter.lower()}",
                    f"{negate}Verdict (exactHits {tag}_world) {i}",
                )
            )
    results += [
        theorem(
            "laundry_static_clearance",
            "(866 : Int) < 948 ∧ (-40 : Int) < -39 ∧ (2040 : Int) < 2045 ∧ "
            "(16 : Int) < 33 ∧ (970 : Int) < 1370 ∧ (970 : Int) < 2150 ∧ "
            "(-20 : Int) < 640",
        ),
        theorem(
            "laundry_room_swap",
            "laundry_base_world.door.glazed ≠ laundry_rooms_world.door.glazed ∧ "
            "Verdict (exactHits laundry_base_world) 1 ∧ Verdict (exactHits laundry_rooms_world) 0",
        ),
        theorem(
            "laundry_stool_moves",
            "laundry_base_world.door.glazed = laundry_twin_world.door.glazed ∧ "
            "Verdict (exactHits laundry_base_world) 1 ∧ Verdict (exactHits laundry_twin_world) 3",
        ),
    ]
    return results


def source_term(marks: Record) -> str:
    b = marks["bands"]
    quantities = [term(b[key]) for key in ("leaf_length", "reach_cap", "west_cap")]
    for key in OBJECTS:
        quantities.append(term([term(b[key][n]) for n in ("x", "y", "r")]))
    return term(["true", *quantities])


def option_proofs(
    options: Record, archived: dict[str, str], evidence: Record
) -> list[str]:
    if options != OPTIONS:
        raise ValueError("The four geometric outcomes need their established wordings.")
    results = []
    for variant, answer in archived.items():
        tag = name(variant)
        correct = list(options).index(answer)
        stool_band = "InteriorBand" if answer == "B" else "ForwardBand"
        lemma = "sourceStool" if answer == "B" else "sourceEmpty"
        results += [
            f"def {tag}_evidence : Source := {source_term(evidence['variants'][variant])}",
            theorem(f"{tag}_compatible", f"Admits {tag}_evidence {tag}_world"),
            theorem(
                f"{tag}_hamper_clear", f"EastBand {tag}_evidence {tag}_evidence.hamper"
            ),
            theorem(
                f"{tag}_stool_geometry",
                f"{stool_band} {tag}_evidence {tag}_evidence.stool",
            ),
            theorem(
                f"{tag}_stand_clear", f"WestBand {tag}_evidence {tag}_evidence.stand"
            ),
        ]
        args = f"∀ (w : World) (h : Hits), Admits {tag}_evidence w → Motion w h → "
        claim = f"Verdict h {correct}"
        source_proof = (
            f"by intro w h seen motion; exact {lemma} seen motion "
            f"{tag}_hamper_clear {tag}_stool_geometry {tag}_stand_clear"
        )
        results.append(theorem(f"{tag}_source", args + claim, source_proof))
        for i, letter in enumerate(options):
            if i == correct:
                proof = f"{tag}_source"
                verdict = claim
            else:
                verdict = f"¬ Verdict h {i}"
                if correct == 1:
                    if i == 3:
                        conflict = "rejected.2.1 accepted.1"
                    elif i == 0:
                        conflict = "accepted.2.1 rejected.1"
                    else:
                        conflict = "accepted.2.2 rejected.1"
                else:
                    index = {0: "1", 1: "2.1", 2: "2.2"}[i]
                    conflict = f"accepted.{index} rejected.1"
                proof = (
                    "by intro w h seen motion rejected; "
                    f"have accepted := {tag}_source w h seen motion; exact {conflict}"
                )
            results.append(theorem(option_name(tag, letter), args + verdict, proof))
    return results


RECIPE = Recipe(
    QUERY,
    "laundry",
    source,
    proofs,
    check_geometry,
    labels,
    option_proofs=option_proofs,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
)

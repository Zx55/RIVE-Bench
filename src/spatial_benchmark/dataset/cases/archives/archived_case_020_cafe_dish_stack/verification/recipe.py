"""Bind the observed support depth and the final height judgement."""

from pathlib import Path

from spatial_benchmark.dataset.artifacts import read_json
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.packets.originals import VARIANTS, original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.recipe import Recipe

from ..layout import CARRIER_X, LABELS, OPTIONS, QUERY, STATES
from .measure import measure


PREFIX = "cafe_stack"


def labels(world: Record) -> dict[str, str]:
    return {variant: LABELS[world["capture_states"][variant]] for variant in VARIANTS}


def pair(one: list[int], two: list[int]) -> list[int]:
    return [*one, *two]


def inside(child: list[int], parent: list[int]) -> bool:
    return parent[0] <= child[0] and child[1] <= parent[1]


def check_geometry(geometry: Record, world: Record) -> list[str]:
    if geometry != world["authored_layout"] or STATES != world["capture_states"]:
        raise ValueError(
            "The staged contact geometry does not match the renderer receipt."
        )

    cx = round(CARRIER_X * 1000)
    for variant in VARIANTS:
        evaluated = world["evaluated_geometry"][variant]
        settings = geometry["worlds"][STATES[variant]]
        feet = [
            box
            for name, box in evaluated.items()
            if name.startswith("Solid foot runner")
        ]
        body = [
            box for name, box in evaluated.items() if name.startswith("Dish carrier")
        ]
        deck = evaluated["Preparation deck"][2][1]
        ledge = evaluated["Continuous clean service ledge"][2][1]

        if sorted(foot[1] for foot in feet) != settings["feet"]:
            raise ValueError(
                "The inverted carrier does not preserve the grip-indexed runner coordinates."
            )
        if (
            max(foot[2][1] for foot in feet) - deck != geometry["carrier_height"]
            or ledge != geometry["ledge"]
        ):
            raise ValueError(
                "An evaluated overall height differs from the typed world."
            )
        if min(obstacle[2][0] for obstacle in body) != deck:
            raise ValueError("The inverted rim must sit flush on the packing deck.")
        inner = geometry["rail_inner"]
        if any(not inside(box[0], [cx - inner, cx + inner]) for box in body):
            raise ValueError(
                "The carrier body can catch a side pad during the deep descent."
            )
        if (
            max(box[1][1] for box in body) >= 265
            or min(box[1][0] for box in body) <= -265
        ):
            raise ValueError("The carrier body can catch the front or rear rim.")

        for basket in settings["baskets"].values():
            x = basket["x"]
            lip = [
                box
                for name, box in evaluated.items()
                if name.startswith("Colored basket upper lip")
                and abs(sum(box[0]) / 2 - x) < 10
            ]
            floors = [
                box
                for name, box in evaluated.items()
                if name.startswith("Lower support floor")
                and abs(sum(box[0]) / 2 - x) < 10
            ]
            if (
                len(lip) != 2
                or len(floors) != 1
                or any(box[2][1] != basket["rim"] for box in lip)
                or floors[0][2][1] != basket["floor"]
            ):
                raise ValueError(
                    "A basket's evaluated rim or well floor disagrees with its layout."
                )

            grip_top = evaluated["Red aisle grip"][2][1]
            grip_low_after_nesting = (
                deck
                + geometry["carrier_height"]
                - grip_top
                - (basket["rim"] - basket["floor"])
            )
            if grip_low_after_nesting <= 0:
                raise ValueError(
                    "The external grip may contact the receiver rim during nesting."
                )

            inserts = [
                box
                for name, box in evaluated.items()
                if name.startswith("Molded seat pad") and abs(sum(box[0]) / 2 - x) < 415
            ]
            fits_deep = all(
                inside(foot, aperture)
                for foot, aperture in zip(
                    settings["feet"],
                    (basket["near_slot"], basket["far_slot"]),
                    strict=True,
                )
            )
            for side in (-1, 1):
                pads = sorted(
                    (box for box in inserts if (sum(box[0]) / 2 - x) * side > 0),
                    key=lambda box: box[1][0],
                )
                if len(pads) != 3 or any(pad[2][1] != basket["rim"] for pad in pads):
                    raise ValueError(
                        "All three segments of a side pad must share the same support level."
                    )
                expected_slots = (basket["near_slot"], basket["far_slot"])
                seen_slots = (
                    [pads[0][1][1], pads[1][1][0]],
                    [pads[1][1][1], pads[2][1][0]],
                )
                if seen_slots != expected_slots:
                    raise ValueError(
                        "A rendered slot has different edges than the formal plan."
                    )

                for foot in feet:
                    centered = [v - cx + x for v in foot[0]]
                    if not inside(centered, floors[0][0]) or not inside(
                        foot[1], floors[0][1]
                    ):
                        raise ValueError(
                            "An aligned foot is unsupported on the well floor."
                        )
                    if not fits_deep:
                        bearing = [pad for pad in pads if inside(foot[1], pad[1])]
                        if not bearing or max(centered[0], bearing[0][0][0]) >= min(
                            centered[1], bearing[0][0][1]
                        ):
                            raise ValueError(
                                "The shallow seat must support both ends of both feet."
                            )

    return [
        "The grip frame and the two physical runners match the centered alignment.",
        "Rim, floor and slot dimensions agree with the actual meshes. The narrower body and high grip clear the side rails and rims while nesting.",
        "The high seat carries four solid runner ends on coplanar pads, and the deep seat puts both runners on the lower floor.",
    ]


def within_bands(feet: list[list[int]], slots: list[list[int]]) -> bool:
    return all(
        slots[index][1] <= feet[index][0]
        if index % 2 == 0
        else feet[index][1] <= slots[index][0]
        for index in range(4)
    )


def validate_branch(bands: Record, letter: str, answer: str) -> Record:
    feet = bands["feet"]
    site = bands["baskets"][letter]
    slots = site["slots"]
    deep = within_bands(feet, slots)
    if not deep and not (feet[1][1] < slots[0][0] or slots[1][1] < feet[0][0]):
        raise ValueError(
            f"The marked slot geometry leaves the seat height for {letter} unresolved."
        )

    support = site["floor"] if deep else site["rim"]
    top = [support[0] + bands["carrier"][0], support[1] + bands["carrier"][1]]
    uncertainty = (
        top[0] - bands["ledge"][1] if letter == answer else bands["ledge"][0] - top[1]
    )
    if uncertainty <= 0:
        raise ValueError(
            f"The marked height intervals for {letter} do not imply the checked verdict."
        )
    return {
        "support": "floor" if deep else "rim",
        "support_mm": support,
        "top_mm": top,
        "clearance_mm": uncertainty,
    }


def source(root: Path, geometry: Record, world: Record) -> Record:
    observed = read_json(root / "private/observations.json")
    records = original_images(root)
    captures = {(row["variant"], row["view"]): row for row in world["captures"]}
    results = {}
    for variant in VARIANTS:
        images = records[variant]
        if [row["view"] for row in images] != [1, 3, 4]:
            raise ValueError(
                "The sufficient subset uses the carrier underside, receiver plan and aisle height view."
            )
        marks = observed[variant]
        for row in images:
            capture = captures[variant, row["view"]]
            if (
                row["sha256"] != capture["sha256"]
                or row["sha256"] != marks["image_sha256"][str(row["view"])]
            ):
                raise ValueError(
                    "The observation marks do not bind the selected photograph."
                )

        bands = measure(marks)
        settings = geometry["worlds"][STATES[variant]]
        limits = [*bands["feet"], bands["ledge"], bands["carrier"]]
        expected = [
            *pair(*settings["feet"]),
            geometry["ledge"],
            geometry["carrier_height"],
        ]
        for letter, basket in settings["baskets"].items():
            observed_site = bands["baskets"][letter]
            limits.extend(
                (*observed_site["slots"], observed_site["rim"], observed_site["floor"])
            )
            expected.extend(
                (
                    *pair(basket["near_slot"], basket["far_slot"]),
                    basket["rim"],
                    basket["floor"],
                )
            )
        if any(
            not bounds[0] <= value <= bounds[1]
            for bounds, value in zip(limits, expected, strict=True)
        ):
            raise ValueError(
                f"The rendered dimensions of the {variant} fixture are outside the hand-marked bands."
            )
        verdicts = {
            letter: validate_branch(bands, letter, settings["answer"])
            for letter in OPTIONS
        }
        results[variant] = {"marks": marks, "bands_mm": bands, "stack_guards": verdicts}
    return results | {
        "model": "Centered level lowering with the red grip away from the ledge. The two overhead scales come from the shared widths in the front view. A 1.5-pixel mark radius propagates independently through scale, seating and height. The finished top adds the shared carrier height band to its registered support level."
    }


def row(values: list[str]) -> str:
    return "⟨" + ", ".join(values) + "⟩"


def by_site(values: list[str]) -> str:
    return (
        "fun k => "
        + " ".join(
            f"if k = {index} then {state} else"
            for index, state in enumerate(values[:-1])
        )
        + " "
        + values[-1]
    )


def world_term(geometry: Record, stage: str) -> str:
    state = geometry["worlds"][stage]
    bodies = []
    for item in state["baskets"].values():
        slots = row([str(value) for value in pair(item["near_slot"], item["far_slot"])])
        bodies.append(row([slots, str(item["rim"]), str(item["floor"])]))
    return row(
        [
            row([str(value) for value in pair(*state["feet"])]),
            by_site(bodies),
            str(geometry["carrier_height"]),
            str(geometry["ledge"]),
        ]
    )


def observed_term(bands: Record) -> str:
    def span(values: list[int]) -> str:
        return row([str(value) for value in values])

    bodies = [
        row(
            [
                row([span(slot) for slot in item["slots"]]),
                span(item["rim"]),
                span(item["floor"]),
            ]
        )
        for item in bands["baskets"].values()
    ]
    return row(
        [
            row([span(foot) for foot in bands["feet"]]),
            by_site(bodies),
            span(bands["carrier"]),
            span(bands["ledge"]),
        ]
    )


def all_verdicts(world: str, answer: str) -> str:
    return " ∧ ".join(
        ("" if letter == answer else "¬ ") + f"Overtops {world} {index}"
        for index, letter in enumerate(OPTIONS)
    )


def proof_text(
    geometry: Record, answers: dict[str, str], evidence: Record
) -> list[str]:
    output = ["open CafeStack"]
    for variant in VARIANTS:
        name = f"{PREFIX}_{variant}"
        world, observed = f"{name}_world", f"{name}_evidence"
        bands = evidence[variant]["bands_mm"]
        output.append(f"def {world} : World := {world_term(geometry, STATES[variant])}")
        output.append(f"def {observed} : Observation := {observed_term(bands)}")
        output.append(
            f"theorem {name}_gt : {all_verdicts(world, answers[variant])} := by decide\n#print axioms {name}_gt"
        )
        output.append(
            f"theorem {name}_observes : Admits {observed} {world} := by\n  unfold Admits SlotsFit HeightsFit PairFits Interval.Contains\n  decide\n#print axioms {name}_observes"
        )

        for index, letter in enumerate(OPTIONS):
            accepted = letter == answers[variant]
            theorem = option_name(name, letter)
            if evidence[variant]["stack_guards"][letter]["support"] == "floor":
                support = "nested"
            else:
                support = "raised"
            margin = "aboveFromBounds" if accepted else "belowFromBounds"
            output.append(
                f"theorem {theorem} (w : World) (seen : Admits {observed} w) : {'' if accepted else '¬ '}Overtops w {index} := by\n"
                f"  exact {margin} seen ({support} (k := {index}) seen (by decide)) (by decide)\n#print axioms {theorem}"
            )
        result = row([f"{option_name(name, letter)} w seen" for letter in OPTIONS])
        output.append(
            f"theorem {name}_source (w : World) (seen : Admits {observed} w) : {all_verdicts('w', answers[variant])} := {result}\n#print axioms {name}_source"
        )

    for role in ("feet", "receivers", "height"):
        stage = f"without_{role}"
        name = f"{PREFIX}_omission_{role}"
        world = f"{name}_world"
        base = f"{PREFIX}_base_evidence"
        output.append(f"def {world} : World := {world_term(geometry, stage)}")
        parts = {
            "feet": f"PairFits {base}.feet {world}.feet",
            "receivers": f"SlotsFit {base} {world}",
            "height": f"HeightsFit {base} {world}",
        }
        shared = " ∧ ".join(value for key, value in parts.items() if key != role)
        output.append(
            f"theorem {name} : {shared} ∧ {all_verdicts(world, LABELS[stage])} := by\n  simp only [SlotsFit, HeightsFit, PairFits, Interval.Contains]\n  decide\n#print axioms {name}"
        )
    return output


RECIPE = Recipe(
    query=QUERY,
    prefix=PREFIX,
    source=source,
    proofs=proof_text,
    check_geometry=check_geometry,
    labels=labels,
    lean_sources=Path(__file__).parents[1] / "lean",
)

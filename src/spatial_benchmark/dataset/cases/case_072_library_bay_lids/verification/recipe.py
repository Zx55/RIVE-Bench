"""Bind the photographic evidence to the Lean seam and overlap proof."""

from pathlib import Path

from spatial_benchmark.dataset.artifacts import read_json
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.packets.originals import VARIANTS, original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.recipe import Recipe

from ..layout import DEPTH, LID_BOTTOM, OPTIONS, QUERY, SEAM_HALF_GAP
from .measure import measure


PREFIX = "library_lids"
ITEM_COORDINATES = ("left", "right", "near", "far")


def labels(world: Record) -> dict[str, str]:
    return {
        variant: world["authored_layout"][variant]["answer"] for variant in VARIANTS
    }


def check_geometry(layout: Record, world: Record) -> list[str]:
    if layout != world["authored_layout"]:
        raise ValueError("The world receipt and frozen layout disagree.")
    for variant in VARIANTS:
        actual = world["evaluated_geometry"][variant]
        front, rear = layout[variant]["seam_mm"]
        for face, sign in (("left_lid_mm", -1), ("right_lid_mm", 1)):
            points = actual[face]
            for y, edge in ((0, front), (DEPTH, rear)):
                if [edge + sign * SEAM_HALF_GAP, y, LID_BOTTOM] not in points:
                    raise ValueError(
                        f"The seam edge at {y} disagrees with the evaluated {face}."
                    )
        expected = {
            letter: {axis: bounds[axis] for axis in ("x", "y")}
            for letter, bounds in layout["items"].items()
        }
        if expected != actual["items_mm"]:
            raise ValueError("An evaluated footprint differs from its layout.")
    return [
        "Both evaluated lid outlines match the front and rear seam endpoints and the 24 mm gap.",
        "The evaluated base of each option agrees with its rectangular footprint.",
    ]


def source(root: Path, layout: Record, world: Record) -> Record:
    annotations = read_json(root / "private/observations.json")
    selected = original_images(root)
    captures = {(row["variant"], row["view"]): row for row in world["captures"]}
    facts = {}
    for variant in VARIANTS:
        records = selected[variant]
        if [row["view"] for row in records] != [1, 3]:
            raise ValueError(
                "The sufficient set is the front followed by the rear photograph."
            )

        marks_by_role = annotations[variant]
        for role, row in zip(("front", "rear"), records, strict=True):
            marks = marks_by_role[role]
            capture = captures[variant, row["view"]]
            if row["sha256"] != marks["sha256"] or row["sha256"] != capture["sha256"]:
                raise ValueError(
                    f"The semantic marks and camera receipt do not bind {variant}/{role}."
                )

        bands = measure(marks_by_role["front"], marks_by_role["rear"])
        front, rear = layout[variant]["seam_mm"]
        for role, x in (("front", front), ("rear", rear)):
            low, high = bands[role]
            if not low <= x <= high:
                raise ValueError(
                    f"The reviewed {role} notch does not bracket {x}: {low}, {high}."
                )
        for letter, item in layout["items"].items():
            for coordinate, value in zip(
                ITEM_COORDINATES, (*item["x"], *item["y"]), strict=True
            ):
                low, high = bands["items"][letter][coordinate]
                if not low <= value <= high:
                    raise ValueError(
                        f"{letter} {coordinate} does not bracket {value}: {low}, {high}."
                    )
        facts[variant] = {"annotations": marks_by_role, "bands_mm": bands}

    return {
        "model": "Straight seam between rectangular lid footprints, in a common chart oriented from the tall bookcase and main aisle.",
        "provenance": "Each notch is marked through the vertical lip, below the runner. The four runner corners rectify each image. The near footprint corners come from the aisle view and the far corners come from the reverse view. Fits are conditional on the reviewed coordinate bands, with two-pixel mark perturbations and a 12 mm allowance for hand marking and height parallax.",
        **facts,
    }


def profile_row(item: Record) -> list[int]:
    return [*item["x"], *item["y"]]


def fin_mapping(bodies: list[str]) -> str:
    return (
        "fun k => "
        + " ".join(
            f"if k = {index} then {body} else" for index, body in enumerate(bodies[:-1])
        )
        + " "
        + bodies[-1]
    )


def row(values: list[str]) -> str:
    return "⟨" + ", ".join(values) + "⟩"


def world_term(ends: list[int], items: Record) -> str:
    by_letter = fin_mapping(
        [row([str(v) for v in profile_row(items[letter])]) for letter in OPTIONS]
    )
    return row([*(str(v) for v in ends), by_letter])


def observation_term(bands: Record) -> str:
    def span(bound: list[int]) -> str:
        return row([str(value) for value in bound])

    by_letter = fin_mapping(
        [
            row([span(bands["items"][letter][part]) for part in ITEM_COORDINATES])
            for letter in OPTIONS
        ]
    )
    return row([span(bands["front"]), span(bands["rear"]), by_letter])


def combined_verdict(answer: str, world: str) -> str:
    return " ∧ ".join(
        f"{'' if letter == answer else '¬ '}Bridges {world} {index}"
        for index, letter in enumerate(OPTIONS)
    )


def source_method(bands: Record, letter: str, answer: str) -> str:
    if letter == answer:
        return "bridgesFromBounds"

    def cut_bounds(y: list[int]) -> tuple[int, int]:
        low_front, high_front = bands["front"]
        low_rear, high_rear = bands["rear"]
        return (
            min(low_front * (DEPTH - depth) + low_rear * depth for depth in y),
            max(high_front * (DEPTH - depth) + high_rear * depth for depth in y),
        )

    item = bands["items"][letter]
    near, far = (cut_bounds(item[part]) for part in ("near", "far"))
    if DEPTH * (item["right"][1] + SEAM_HALF_GAP) < min(near[0], far[0]):
        return "entirelyLeft"
    if DEPTH * (item["left"][0] - SEAM_HALF_GAP) > max(near[1], far[1]):
        return "entirelyRight"
    raise ValueError(
        f"Cannot place {letter} fully on one side of the seam from {bands}."
    )


def proof_text(
    layout: Record, answers: dict[str, str], observations: Record
) -> list[str]:
    output = ["open LibraryLids"]
    for variant in VARIANTS:
        name = f"{PREFIX}_{variant}"
        bands = observations[variant]["bands_mm"]
        world = f"{name}_world"
        evidence = f"{name}_evidence"
        world_value = world_term(layout[variant]["seam_mm"], layout["items"])
        output.append(f"def {world} : World := {world_value}")
        output.append(f"def {evidence} : Observation := {observation_term(bands)}")
        formula = combined_verdict(answers[variant], world)
        output.append(
            f"theorem {name}_gt : {formula} := by decide\n#print axioms {name}_gt"
        )
        output.append(
            f"theorem {name}_observes : Admits {evidence} {world} := by\n"
            f"  unfold Admits BodyFits Interval.Contains\n  decide\n#print axioms {name}_observes"
        )
        for index, letter in enumerate(OPTIONS):
            theorem = option_name(name, letter)
            verdict = "" if letter == answers[variant] else "¬ "
            method = source_method(bands, letter, answers[variant])
            output.append(
                f"theorem {theorem} (w : World) (seen : Admits {evidence} w) : {verdict}Bridges w {index} := by\n"
                f"  exact {method} seen (by decide) (by decide)\n#print axioms {theorem}"
            )

        exact = row([f"{option_name(name, letter)} w seen" for letter in OPTIONS])
        formula = combined_verdict(answers[variant], "w")
        output.append(
            f"theorem {name}_source (w : World) (seen : Admits {evidence} w) : {formula} := {exact}\n"
            f"#print axioms {name}_source"
        )

    alternate = layout["without_front"]
    original = f"{PREFIX}_base_evidence"
    for omitted, seen_side, alternate_world, answer in (
        ("front", "rear", "library_lids_no_front_world", alternate["answer"]),
        ("rear", "front", "library_lids_twin_world", answers["twin"]),
    ):
        if omitted == "front":
            w_term = world_term(alternate["seam_mm"], layout["items"])
            output.append(f"def {alternate_world} : World := {w_term}")
        statement = combined_verdict(answer, alternate_world)
        name = f"{PREFIX}_omission_{omitted}"
        output.append(
            f"theorem {name} : {original}.{seen_side}.Contains {alternate_world}.{seen_side} ∧\n"
            f"    (∀ k, BodyFits ({original}.item k) ({alternate_world}.item k)) ∧ {statement} := by\n"
            f"  unfold BodyFits Interval.Contains\n  decide\n#print axioms {name}"
        )

    runner_left, runner_right = layout["runner_mm"]["x"]
    for region, center in (
        ("bench", layout["surface_mm"]["width"] // 2),
        ("runner", (runner_left + runner_right) // 2),
    ):
        world = f"{PREFIX}_centered_{region}_world"
        output.append(
            f"def {world} : World := {world_term([center, center], layout['items'])}"
        )
        name = f"{PREFIX}_centered_{region}_prediction"
        output.append(
            f"theorem {name} : {combined_verdict('D', world)} := by decide\n#print axioms {name}"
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

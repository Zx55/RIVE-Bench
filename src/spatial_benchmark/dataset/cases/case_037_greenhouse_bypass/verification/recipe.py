"""Check the rendered pipe geometry and bind the reviewed photo facts to Lean."""

from itertools import combinations
from pathlib import Path

from PIL import Image

from spatial_benchmark.dataset.artifacts import read_json
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_037_greenhouse_bypass.case import CASE
from spatial_benchmark.dataset.cases.case_037_greenhouse_bypass.layout import (
    CROSSINGS,
    OUTLETS,
    retained_paths,
    verdict,
)
from spatial_benchmark.dataset.packets.originals import VARIANTS, original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe

BY_VIEW = {
    1: ("tag", {"IN", "service_spool", "other_spool", "tee", "17", "29"}),
    2: ("c1", {"fitting", "34", "52", "MINT", "south_cap"}),
    3: ("c2", {"overpass", "lower_continuity", "17", "29", "34", "BASIL", "elbow"}),
    4: ("c3", {"fitting", "52", "61", "north_cap", "west_cap"}),
    5: ("c4", {"overpass", "lower_continuity", "61", "CHIVES", "SAGE", "south_cap"}),
}
LEAN_NODES = {
    "IN": "inlet",
    "tee": "tee",
    "H": "header",
    "B": "basil",
    "M": "transfer",
    "Q": "chives",
    "G": "sage",
    "MINT": "mint",
}


def intervals(a: list[int], b: list[int]) -> tuple[list[int], list[int]]:
    return sorted((a[0], b[0])), sorted((a[1], b[1]))


def planar_contacts(geometry: Record) -> dict[frozenset[str], set[tuple[int, int]]]:
    result: dict[frozenset[str], set[tuple[int, int]]] = {}
    for (name, a), (other, b) in combinations(geometry["runs"].items(), 2):
        for first, second in zip(a[:-1], a[1:], strict=True):
            for start, end in zip(b[:-1], b[1:], strict=True):
                ax, ay = intervals(first, second)
                bx, by = intervals(start, end)
                if (ax[0] != ax[1]) == (ay[0] != ay[1]) or (
                    (bx[0] != bx[1]) == (by[0] != by[1])
                ):
                    raise ValueError(
                        "All planned tube segments must be orthogonal and nonzero."
                    )
                left, right = max(ax[0], bx[0]), min(ax[1], bx[1])
                near, far = max(ay[0], by[0]), min(ay[1], by[1])
                if left == right and near == far:
                    result.setdefault(frozenset((name, other)), set()).add((left, near))
                elif left <= right and near <= far:
                    raise ValueError("Parallel pipe spans overlap in plan.")
                else:
                    distance_square = (
                        max(0, left - right) ** 2 + max(0, near - far) ** 2
                    )
                    if distance_square <= (2 * geometry["radius_mm"]) ** 2:
                        raise ValueError(
                            "Undeclared tubes are too close to be disjoint."
                        )
    return result


def world_state(geometry: Record, variant: str) -> list[bool]:
    state = geometry["states"][variant]
    if state["service"] not in ("P", "H"):
        raise ValueError("The tag must mark exactly one of the two removable spools.")
    return [state["service"] == "P", *state["joins"]]


def check_geometry(geometry: Record, world: Record) -> list[str]:
    if geometry != CASE.layout() or geometry != world["authored_layout"]:
        raise ValueError(
            "The authored, rendered, and certified pipe layouts must agree."
        )
    expected = {
        frozenset((part["lower"], part["lateral"])): {tuple(part["center"])}
        for part in geometry["crossings"].values()
    }
    expected[frozenset(("H", "P"))] = {tuple(geometry["tee"])}
    expected[frozenset(("B", "P"))] = {tuple(geometry["runs"]["B"][0])}
    if planar_contacts(geometry) != expected:
        raise ValueError(
            "A projected contact differs from the planned tee, elbow, or crossings."
        )

    axis, high, radius = (geometry[key] for key in ("axis_mm", "over_mm", "radius_mm"))
    for variant in VARIANTS:
        if world["answers"][variant] != verdict(geometry, variant):
            raise ValueError("The archived label differs from the retained pipe graph.")
        for name, joined in zip(
            CROSSINGS, world_state(geometry, variant)[1:], strict=True
        ):
            evaluated = world["crossings"][variant][name]
            elevation = axis if joined else high
            if (
                evaluated["fitting"] is not joined
                or evaluated["axis_mm"] != [axis, elevation]
                or evaluated["vertical_gap_mm"] != elevation - axis - 2 * radius
            ):
                raise ValueError(
                    f"Evaluated Blender crossing differs at {variant} {name}."
                )
    return [
        "same authored, rendered, and certified pipe layout",
        "exact planar intersection inventory with no undeclared close approach",
        "evaluated Blender tube axes, signed surface gaps, and crossing bodies",
        "tagged spool deletion and retained network verdicts",
    ]


def check_box(frame: Record, feature: Record, size: tuple[int, int]) -> None:
    left, top, right, bottom = feature["box"]
    width, height = size
    if not (
        all(type(point) is int for point in feature["box"])
        and 0 <= left < right <= width
        and 0 <= top < bottom <= height
        and feature["review"].strip()
    ):
        raise ValueError(f"Invalid manual pixel region in view {frame['view']}.")


def source(root: Path, geometry: Record, world: Record) -> Record:
    if read_json(root / "inputs.json")["question"] != CASE.question:
        raise ValueError(
            "The question differs from the checked open-pipe and intervention model."
        )
    observations = read_json(root / "observations.json")
    originals = original_images(root)
    states: dict[str, list[bool]] = {}
    for variant, ordered in originals.items():
        reviewed = observations["frames"][variant]
        if len(ordered) != len(reviewed) or [
            image["view"] for image in ordered
        ] != list(BY_VIEW):
            raise ValueError(
                "The source proof requires the five ordered reviewed views."
            )
        state = []
        for image, frame in zip(ordered, reviewed, strict=True):
            cue, features = BY_VIEW[image["view"]]
            if (
                frame["view"] != image["view"]
                or frame["sha256"] != image["sha256"]
                or frame["cue"] != cue
                or set(frame["features"]) != features
                or type(frame["value"]) is not bool
            ):
                raise ValueError(
                    "A source observation does not bind to its reviewed view."
                )
            with Image.open(root / image["path"]) as rgb:
                for feature in frame["features"].values():
                    check_box(frame, feature, rgb.size)
            state.append(frame["value"])
        if state != world_state(geometry, variant):
            raise ValueError("The source observations exclude the rendered world.")
        states[variant] = state

    bridges = observations["registration"]
    if set(bridges) != {"17", "29", "34", "52", "61"}:
        raise ValueError(
            "The cross-view registration must bind all five matching physical clamps."
        )
    for mark, binding in bridges.items():
        if not binding["review"].strip():
            raise ValueError(
                f"The {mark} registration needs an explicit visual justification."
            )
        expected = [view for view, (_, features) in BY_VIEW.items() if mark in features]
        if binding["views"] != expected:
            raise ValueError(f"The {mark} registration refers to an unannotated view.")
    return observations | {"states": states}


def lean_list(nodes: list[str]) -> str:
    return "[" + ", ".join(f".{LEAN_NODES[node]}" for node in nodes) + "]"


def lean_bools(values: list[bool]) -> str:
    return "⟨" + ", ".join(str(value).lower() for value in values) + "⟩"


def literal_for(letter: str, reached: bool, world: str) -> str:
    positive = f"option {world} .{LEAN_NODES[OUTLETS[letter]]}"
    return positive if reached else f"¬ ({positive})"


def world_proofs(
    geometry: Record, answers: dict[str, str], observed: Record
) -> list[str]:
    result = ["open Greenhouse"]
    for variant in geometry["states"]:
        prefix = f"greenhouse_{variant}"
        world = f"{prefix}_world"
        state = world_state(geometry, variant)
        result.append(f"def {world} : World := {lean_bools(state)}")
        for cross, joined in zip(CROSSINGS, state[1:], strict=True):
            axis = geometry["axis_mm"]
            rise = axis if joined else geometry["over_mm"]
            radius = geometry["radius_mm"]
            join = str(joined).lower()
            result.append(
                theorem(
                    f"{prefix}_{cross.lower()}_geometry",
                    f"Supports ⟨{axis}, {rise}, {radius}, {join}⟩ {join}",
                    "by unfold Supports; decide",
                )
            )

        paths = retained_paths(geometry, variant)
        cut = lean_list(list(paths))
        facts = []
        for letter, node in OUTLETS.items():
            consequence = f"{prefix}_world_option_{letter.lower()}"
            facts.append(consequence)
            if node in paths:
                witness = f"route {world} {lean_list(paths[node])} (by decide)"
            else:
                witness = f"blocked {world} {cut} .{LEAN_NODES[node]} (by decide) (by decide) (by decide)"
            result.append(
                theorem(consequence, literal_for(letter, node in paths, world), witness)
            )
        answer = verdict(geometry, variant)
        if variant in VARIANTS and answer != answers[variant]:
            raise ValueError(
                "The frozen answer is inconsistent with the world certificates."
            )
        statement = " ∧ ".join(
            literal_for(letter, letter in answer, world) for letter in OUTLETS
        )
        result.append(theorem(f"{prefix}_gt", statement, "⟨" + ", ".join(facts) + "⟩"))

    for omitted, alternative in enumerate(
        ("twin", "omit2", "omit3", "omit4", "omit5"), start=1
    ):
        cue = BY_VIEW[omitted][0]
        world = f"greenhouse_{alternative}_world"
        result.append(
            theorem(
                f"greenhouse_omit_{omitted}_agreement",
                f"agreesExcept .{cue} greenhouse_base_world {world} = true",
            )
        )
        result.append(
            theorem(
                f"greenhouse_omit_{omitted}_change",
                f"readCue greenhouse_base_world .{cue} ≠ readCue {world} .{cue}",
            )
        )
        letter = next(
            iter(
                sorted(
                    set(verdict(geometry, "base")) ^ set(verdict(geometry, alternative))
                )
            )
        )
        if letter in verdict(geometry, "base"):
            true_case, false_case = "base", alternative
        else:
            true_case, false_case = alternative, "base"
        node = LEAN_NODES[OUTLETS[letter]]
        result.append(
            theorem(
                f"greenhouse_omit_{omitted}_option_flip",
                f"¬ (option greenhouse_{true_case}_world .{node} ↔ option greenhouse_{false_case}_world .{node})",
                f"fun agreement => greenhouse_{false_case}_world_option_{letter.lower()} "
                f"(agreement.mp greenhouse_{true_case}_world_option_{letter.lower()})",
            )
        )
    return result


def option_contract(
    options: dict[str, str], answers: dict[str, str], observed: Record
) -> list[str]:
    if options != CASE.options:
        raise ValueError("The four options differ from the checked outlet predicates.")
    result = []
    for variant in VARIANTS:
        prefix = f"greenhouse_{variant}"
        world, clues = f"{prefix}_world", f"{prefix}_clues"
        answer = answers[variant]
        result.append(
            f"def {clues} : World := {lean_bools(observed['states'][variant])}"
        )
        result.append(
            theorem(
                f"{prefix}_source_has_witness",
                f"∃ w : World, Conforms w {clues}",
                f"⟨{world}, by unfold Conforms; decide⟩",
            )
        )
        facts = []
        for letter in OUTLETS:
            name = option_name(prefix, letter)
            facts.append(f"{name} w facts")
            proposition = literal_for(letter, letter in answer, "w")
            certificate = f"{prefix}_world_option_{letter.lower()}"
            result.append(
                f"theorem {name} (w : World) (facts : Conforms w {clues}) : {proposition} := by\n"
                f"  rw [unique w {clues} facts]\n"
                f"  exact {certificate}\n"
                f"#print axioms {name}"
            )
        statement = " ∧ ".join(
            literal_for(letter, letter in answer, "w") for letter in OUTLETS
        )
        result.append(
            theorem(
                f"{prefix}_source",
                f"∀ w, Conforms w {clues} → {statement}",
                "fun w facts => ⟨" + ", ".join(facts) + "⟩",
            )
        )
    return result


def labels(world: Record) -> dict[str, str]:
    return {variant: world["answers"][variant] for variant in VARIANTS}


RECIPE = Recipe(
    CASE.query,
    "greenhouse",
    source,
    world_proofs,
    check_geometry,
    labels,
    option_proofs=option_contract,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
    multiple_select=True,
)

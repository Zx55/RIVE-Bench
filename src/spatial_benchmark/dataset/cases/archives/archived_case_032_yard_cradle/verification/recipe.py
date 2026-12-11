"""Check a complete contact patch and simultaneous keyed pin seating."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe

from ..layout import OPTIONS, PRIVATE, QUERY, STATES, geometry, role_for
from .rgb import source

PREFIX = "yardcradle"
LETTERS = "ABCD"
STACK = f"{PREFIX}_stack"


def pack(fields: list[str]) -> str:
    return "⟨" + ", ".join(fields) + "⟩"


def ints(values: list[int]) -> str:
    return pack(list(map(str, values)))


def stem_for(name: str) -> str:
    return PREFIX + "_" + name.replace("-", "_")


def label(letter: str) -> str:
    return "." + letter.lower()


def make_terms(name: str, row: Record) -> list[str]:
    stem = stem_for(name)
    piece = pack([ints(row["tipped_rect_mm"]), ints(row["tipped_pin_mm"])])
    yaw = "true" if row["yaw_half_turn"] else "false"
    docks = "\n".join(
        f"  | {label(value['option'])} => "
        + pack([ints(value["pad_mm"]), ints(value["socket_mm"])])
        for value in row["bays"]
    )
    return [
        f"def {stem}_part : Part := {piece}",
        f"def {stem}_yaw : Bool := {yaw}",
        f"def {stem}_docks : Bay → Dock\n{docks}",
    ]


def check_geometry(layout: Record, native: Record) -> list[str]:
    if (
        layout != geometry()
        or native["authored_layout"] != layout
        or native["stage"] != "dressed"
    ):
        raise ValueError("The physical docking model and the photographed yard differ.")
    captures = {(row["variant"], row["view"]): row for row in native["captures"]}
    required = {(variant, view) for variant in STATES for view in (1, 2, 3, 4)}
    required |= {("base", view) for view in PRIVATE}
    if len(captures) != len(native["captures"]) or set(captures) != required:
        raise ValueError("A native docking or control capture is missing.")
    for (variant, view), photo in captures.items():
        role, mode = role_for(variant, view)
        projection = "ORTHO" if role in (2, 3) else "PERSP"
        if (photo["role"], photo["state"], photo["device"], photo["camera_type"]) != (
            role,
            mode,
            "CPU",
            projection,
        ):
            raise ValueError(
                "The native docking capture uses a different pose or camera."
            )
        if role == 1:
            for key in ("cross", "clip", "shoe_center", "pin"):
                ray = photo[key]
                if not ray["in_frame"] or not (ray["object"] or "").startswith(
                    "tipped cradle"
                ):
                    raise ValueError("A registered underside feature is occluded.")
        if role in (2, 3):
            if any(
                not ray["in_frame"] or ray["object"] != "Two banded curb caps"
                for ray in photo["curbs"]
            ):
                raise ValueError("Each yard photo needs both registered curb caps.")
        if role == 2 and (
            not photo["shoe_depth_ray"]["in_frame"]
            or not (photo["shoe_depth_ray"]["object"] or "").startswith(
                "lowered cradle"
            )
        ):
            raise ValueError("The loaded photo fails to hide the underside.")
        if role == 3:
            for dock in photo["bays"]:
                for key in ("cross", "rest_interior", "socket"):
                    ray = dock[key]
                    if not ray["in_frame"] or not (ray["object"] or "").startswith(
                        f"Bay {dock['option']} "
                    ):
                        raise ValueError(
                            "A bay register, rest or receiver is outside its photographed plan."
                        )
    return [
        "The clipped corner and centered cross register the underside and lowered photographs. Their common chassis width is 2,400 mm.",
        "The two different curb caps share a 5,500 mm baseline across the lowered and yard photographs. Both top views have a common orientation and orthographic scale registration.",
        "The rest rectangles and receiver offsets are measured from each bay's own cross. The certified coordinate envelope is 20 mm per axis.",
        "When the shoe's bearing face is fully on a rest, the circular pin must enter the socket while the pin shoulder clears its rim. Source proofs allow a four millimeter variation in each circular radius.",
    ]


def labels(native: Record) -> dict[str, str]:
    return {
        name: row["answer"] for name, row in native["authored_layout"]["states"].items()
    }


def world_proofs(layout: Record, answers: dict[str, str], _source: Record) -> list[str]:
    stacked = layout["stacks_mm"]
    widths = [
        stacked[key]
        for key in (
            "shoe_bottom",
            "pin_tip",
            "arm_bottom",
            "rest_top",
            "socket_mouth",
            "socket_floor",
            "pin_radius",
            "socket_radius",
        )
    ]
    proof = [
        "open YardCradle",
        f"def {STACK} : Stack := {ints(widths)}",
        theorem(
            f"{PREFIX}_height_clear",
            f"verticalSeat {STACK}",
            "by unfold verticalSeat; decide",
        ),
    ]
    for name, row in (layout["states"] | layout["controls"]).items():
        stem = stem_for(name)
        world = stem + "_world"
        proof.extend(make_terms(name, row))
        proof.append(
            f"def {world} : World := ⟨{stem}_part, {stem}_yaw, {stem}_docks, {STACK}⟩"
        )
        if name in answers and answers[name] != row["answer"]:
            raise ValueError("The geometric labels and recorded answers differ.")
        clauses = [
            f"(fits {world} {label(choice)})"
            if row["answer"] == choice
            else f"(¬ fits {world} {label(choice)})"
            for choice in LETTERS
        ]
        proof.append(theorem(stem + "_gt", " ∧ ".join(clauses)))
    before = stem_for("base") + "_world"
    for index, name, held, letter in (
        (1, "opposite-shoe", ("turned", "docks"), "D"),
        (2, "turned-cradle", ("tipped", "docks"), "D"),
        (3, "twin", ("tipped", "turned"), "C"),
    ):
        after = stem_for(name) + "_world"
        held_claim = [f"{before}.{attr} = {after}.{attr}" for attr in held]
        difference = [
            f"fits {before} .b",
            f"¬ fits {after} .b",
            f"fits {after} {label(letter)}",
        ]
        proof.append(
            theorem(
                f"{PREFIX}_omit{index}",
                " ∧ ".join(held_claim + difference),
                "⟨rfl, rfl, by decide, by decide, by decide⟩",
            )
        )
    return proof


def source_proofs(
    options: dict[str, str], answers: dict[str, str], read: Record
) -> list[str]:
    if options != OPTIONS:
        raise ValueError("The choices must use the four photographed bay colors.")
    proof = []
    for variant, data in read["variants"].items():
        stem = stem_for(variant)
        observed_stem = stem_for(variant + "_marks")
        witness = stem + "_evidence"
        world = stem + "_world"
        proof.extend(make_terms(variant + "_marks", data))
        proof.append(
            f"def {witness} : Evidence := ⟨{observed_stem}_part, {observed_stem}_yaw, {observed_stem}_docks⟩"
        )
        proof.append(
            theorem(
                f"{stem}_compatible",
                f"Admits {witness} {world}",
                "by\n  refine ⟨rfl, partRefl _, ?_, ?_⟩\n"
                "  · intro bay; exact dockRefl _\n"
                "  · unfold stackRange verticalSeat; decide",
            )
        )
        proof.append(
            theorem(
                f"{stem}_inhabited",
                f"∃ w, Admits {witness} w",
                f"⟨{world}, {stem}_compatible⟩",
            )
        )
        claims, methods = [], []
        for choice in LETTERS:
            named = option_name(stem, choice)
            actual = answers[variant] == choice
            reason = (
                "safeOption"
                if actual
                else {
                    "A": "westOption",
                    "B": "pinOption",
                    "C": "pinOption",
                    "D": "eastOption",
                }[choice]
            )
            opt = label(choice)
            claim = f"(fits w {opt})" if actual else f"(¬ fits w {opt})"
            proof.append(
                theorem(
                    named,
                    f"∀ w, Admits {witness} w → {claim}",
                    f"fun w h => {reason} {witness} w {opt} h (by decide)",
                )
            )
            claims.append(claim)
            methods.append(f"{named} w h")
        proof.append(
            theorem(
                stem + "_source",
                f"∀ w, Admits {witness} w → " + " ∧ ".join(claims),
                "fun w h => " + pack(methods),
            )
        )
    return proof


RECIPE = Recipe(
    QUERY,
    PREFIX,
    source,
    world_proofs,
    check_geometry,
    labels,
    option_proofs=source_proofs,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
)

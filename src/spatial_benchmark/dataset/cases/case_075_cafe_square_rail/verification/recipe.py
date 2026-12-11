"""Verify the fitted guide rail and its complete table footprint verdicts."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import interval, theorem
from spatial_benchmark.verification.recipe import Recipe

from ..layout import OPTIONS, PRIVATE, QUERY, STATES, geometry, role_for
from .rgb import source

PREFIX = "caferail"
LETTERS = "ABCD"


def pack(items: list[str]) -> str:
    return "⟨" + ", ".join(items) + "⟩"


def point(numbers: list[int]) -> str:
    return pack(list(map(str, numbers)))


def branch(name: str, kind: str, items: list[str]) -> str:
    return f"def {name} : Mark → {kind}\n" + "\n".join(
        f"  | .{key.lower()} => {item}"
        for key, item in zip(LETTERS, items, strict=True)
    )


def labels(world: Record) -> dict[str, str]:
    return {
        name: entry["answer"]
        for name, entry in world["authored_layout"]["states"].items()
    }


def check_geometry(layout: Record, world: Record) -> list[str]:
    if (
        layout != geometry()
        or world["authored_layout"] != layout
        or world["stage"] != "dressed"
    ):
        raise ValueError(
            "The checked plaza layout does not match the captured canopy pool."
        )
    captures = {(view["variant"], view["view"]): view for view in world["captures"]}
    required = {(name, role) for name in STATES for role in (1, 2, 3, 4)} | {
        ("base", view) for view in PRIVATE
    }
    if set(captures) != required or len(captures) != len(world["captures"]):
        raise ValueError(
            "The complete plaza camera set and matched controls are required."
        )
    for (variant, view), record in captures.items():
        role, stage = role_for(variant, view)
        projection = "ORTHO" if role == 3 else "PERSP"
        if (record["role"], record["state"], record["camera"], record["device"]) != (
            role,
            stage,
            projection,
            "CPU",
        ):
            raise ValueError("The square's native stage and viewpoint do not agree.")
        if role == 1 and not record["stud"]["object"].startswith("Mounted bracket "):
            raise ValueError("The front crop misses the fixed steel bracket.")
        if role == 2 and not record["socket"]["object"].startswith("Round socket "):
            raise ValueError("The north crop misses the installed round socket.")
        if role in (1, 3, 4) and (record["socket"]["object"] or "").startswith(
            "Round socket "
        ):
            if record["socket"]["in_frame"]:
                raise ValueError(
                    "Another eligible original reveals the socket by itself."
                )
        if role in (2, 3, 4) and (record["stud"]["object"] or "").startswith(
            "Mounted bracket "
        ):
            if record["stud"]["in_frame"]:
                raise ValueError(
                    "Another eligible original reveals the mounted bracket."
                )
    return [
        "The overhead frame uses an orthogonal ground chart. The two separately covered source clues both register to the extended pavement seams.",
        "The canopy tops physically occlude the installed hardware from the overhead camera. The spare steel piece rests across a separate wooden trestle.",
        "The exact reconstructed circle uses the same tangent point, mounted bracket normal and recoded socket row as the render layout.",
        "Each table footprint uses the full projected top rectangle. The center is unmarked in the model input and the fitted rail remains private.",
    ]


def world_proofs(
    layout: Record,
    answers: dict[str, str],
    _source: Record,
) -> list[str]:
    proof = ["open CafeRail"]
    for variant, config in (layout["states"] | layout["controls"]).items():
        stem = f"{PREFIX}_{variant.replace('-', '_')}"
        tables = stem + "_tables"
        world = stem + "_world"
        proof.append(
            branch(
                tables,
                "Footprint",
                [point(config["tables_mm"][key]) for key in LETTERS],
            )
        )
        parameters = [point(config[key]) for key in ("stud_mm", "socket_mm", "normal")]
        proof.append(f"def {world} : CafeRail.World := " + pack(parameters + [tables]))
        proof.append(theorem(f"{stem}_fit", f"genuineCircle {world}"))
        if variant in answers and answers[variant] != config["answer"]:
            raise ValueError("The shape-based programmatic world label changed.")
        goals, names = [], []
        for letter in LETTERS:
            option = f"worldOption {world} .{letter.lower()}"
            claim = f"({option})" if letter in config["answer"] else f"(¬ ({option}))"
            name = f"{stem}_world_option_{letter.lower()}"
            proof.append(theorem(name, claim))
            goals.append(claim)
            names.append(name)
        proof.append(theorem(f"{stem}_gt", " ∧ ".join(goals), pack(names)))
    return proof


def source_proofs(
    options: dict[str, str],
    answers: dict[str, str],
    report: Record,
) -> list[str]:
    if options != OPTIONS:
        raise ValueError(
            "The four table colors no longer map to the complete footprint terms."
        )
    proof = []
    for variant, data in report["variants"].items():
        stem = f"{PREFIX}_{variant}"
        nearest, farthest = stem + "_nearest", stem + "_farthest"
        observed, measured = stem + "_evidence", stem + "_compatible_world"
        rows = data["options"]
        proof.append(
            branch(nearest, "Interval", [interval(rows[k]["near"]) for k in LETTERS])
        )
        proof.append(
            branch(farthest, "Interval", [interval(rows[k]["far"]) for k in LETTERS])
        )
        proof.append(f"def {observed} : Evidence := ⟨{nearest}, {farthest}⟩")
        math_name = stem + "_power"
        proof.append(
            branch(
                math_name,
                "Radial",
                [point([rows[k]["true_near"], rows[k]["true_far"]]) for k in LETTERS],
            )
        )
        proof.append(f"def {measured} : PhotoWorld := ⟨{math_name}⟩")
        proof.append(
            theorem(
                f"{stem}_compatible",
                f"Admits {observed} {measured}",
                "by intro t; cases t <;> unfold Interval.Contains <;> decide",
            )
        )
        proof.append(
            theorem(
                f"{stem}_inhabited",
                f"∃ w, Admits {observed} w",
                f"⟨{measured}, {stem}_compatible⟩",
            )
        )

        claims, applications = [], []
        for letter in LETTERS:
            label = "." + letter.lower()
            option = f"option w {label}"
            passed = letter in answers[variant]
            claim = f"({option})" if passed else f"(¬ ({option}))"
            tactic = rows[letter]["tactic"]
            proof_name = option_name(stem, letter)
            separators = "(by decide)" if passed else "(by decide) (by decide)"
            proof.append(
                theorem(
                    proof_name,
                    f"∀ w, Admits {observed} w → {claim}",
                    f"fun w h => {tactic} {observed} w {label} h {separators}",
                )
            )
            claims.append(claim)
            applications.append(f"{proof_name} w h")
        proof.append(
            theorem(
                f"{stem}_source",
                f"∀ w, Admits {observed} w → " + " ∧ ".join(claims),
                "fun w h => " + pack(applications),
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
    multiple_select=True,
)

"""Link the native photographs and exact wiring to per-option Lean theorems."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.archives.archived_case_003_listening_desk.case import (
    CASE,
)
from spatial_benchmark.dataset.cases.archives.archived_case_003_listening_desk.layout import (
    BADGES,
    FILMS,
    OPTIONS,
    PLUGS,
    RADIUS,
    SIZE,
    TURN,
    WORLDS,
    geometry as authored,
    overhead,
    role_world,
)
from spatial_benchmark.dataset.cases.archives.archived_case_003_listening_desk.verification.evidence import (
    source,
)
from spatial_benchmark.dataset.packets.originals import VARIANTS
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import interval, point, theorem
from spatial_benchmark.verification.recipe import Recipe


STATES = {
    "base": "base",
    "twin": "omit_1",
    **{f"omit_{i}": f"omit_{i}" for i in range(1, 4)},
}
PREFIX = "listening_desk"
LANES = ("left", "right")


def close(a: float, b: float) -> bool:
    return abs(a - b) < 0.005


def check_geometry(geometry: Record, rendered: Record) -> list[str]:
    if (
        geometry != authored()
        or rendered["authored_layout"] != geometry
        or rendered["stage"] != "dressed"
    ):
        raise ValueError("The native scene is not the authored dressed listening desk.")
    rows = rendered["captures"]
    index = {(row["variant"], row["view"]): row for row in rows}
    expected = {
        (capture.variant, capture.view.id) for capture in CASE.captures("dressed")
    }
    if index.keys() != expected or len(index) != len(rows):
        raise ValueError("An inspected original or rendered control is missing.")
    left, right = rendered["cropped_route_bounds"]["retained_crop_endpoints_x_mm"]
    minimum = min(TURN[0] - left, right - TURN[1]) - RADIUS
    correct_edges = (
        FILMS[0][0] + SIZE[1] / 2 / FILMS[0][2],
        FILMS[2][0] - SIZE[1] / 2 / FILMS[2][2],
    )
    if (
        not all(close(a, b) for a, b in zip((left, right), correct_edges, strict=True))
        or minimum <= 0
    ):
        raise ValueError(
            "One of the retained camera crops could see the changed casing."
        )

    for (variant, view), record in index.items():
        role, state = role_world(variant, view)
        seen = record["findings"]
        base = index["base", role]
        chosen = WORLDS[state]
        if (
            role != seen["role"]
            or state != seen["world"]
            or chosen.answer() != seen["answer"]
            or seen["overhead"] != overhead(role, state)
            or set(seen["inlet_badges_px"]) != (set(BADGES[0]) if role <= 2 else set())
            or set(seen["outlet_badges_px"]) != (set(BADGES[1]) if role >= 2 else set())
            or len(seen["jacket_witnesses_px"]) != 2
            or any(len(line) < 20 for line in seen["jacket_witnesses_px"])
        ):
            raise ValueError("A native fixed-clip or jacket first-hit witness changed.")
        matrix = record["camera"]["matrix_world"]
        other = base["camera"]["matrix_world"]
        same = all(
            close(a, b)
            for row_a, row_b in zip(matrix, other, strict=True)
            for a, b in zip(row_a, row_b, strict=True)
        )
        if same != (state != "omit_2" or role != 2):
            raise ValueError("An expected fixed or separately scoped camera changed.")
        if role == 3:
            for xy, p in zip(seen["plug_centers_px"], PLUGS, strict=True):
                if not all(close(a, b / 10) for a, b in zip(xy, chart(p), strict=True)):
                    raise ValueError("The orthographic plug chart is altered.")
            for tag, p in zip(OPTIONS, chosen.dots, strict=True):
                if not all(
                    close(a, b / 10)
                    for a, b in zip(
                        seen["copper_markers_px"][tag], chart(p), strict=True
                    )
                ):
                    raise ValueError("The orthographic marker chart is altered.")
    return [
        "The source roles ray-check both distinct rubber jackets, fixed clip badges, and their adjacent observed ends.",
        "The measured crop bounds exclude the two-state cable modification from the retained front and rear images.",
        "The omitted middle replacement uses an overhead camera for the alternate route. All retained camera matrices are matched.",
        "The final vertical overhead camera preserves horizontal Euclidean comparisons up to one common scale.",
    ]


def chart(p: tuple[int, int]) -> tuple[int, int]:
    x, y = p
    return 6100 - 22 * y, 3650 + 22 * (x - 861)


def labels(rendered: Record) -> dict[str, str]:
    return {
        key: rendered["authored_layout"]["worlds"][STATES[key]]["answer"]
        for key in VARIANTS
    }


def construct(*values: object) -> str:
    return "⟨" + ", ".join(map(str, values)) + "⟩"


def arms(picks: dict[str, str]) -> str:
    return (
        "(fun "
        + " ".join(f"| .{name.lower()} => {value}" for name, value in picks.items())
        + ")"
    )


def bounds(box: list[list[int]]) -> str:
    return construct(*(interval(edge) for edge in box))


def model(record: Record, reading: bool = False) -> str:
    if reading:
        first, last = record["plug_boxes_tenth_px"], record["marker_boxes_tenth_px"]
        plugs = {lane: bounds(value) for lane, value in zip(LANES, first, strict=True)}
        marks = {key: bounds(last[key]) for key in OPTIONS}
        inlet = record["target_entry"]
    else:
        plugs = {lane: point(chart(xy)) for lane, xy in zip(LANES, PLUGS, strict=True)}
        marks = {
            key: point(chart(tuple(xy)))
            for key, xy in zip(OPTIONS, record["dots"], strict=True)
        }
        inlet = record["button_lane"]
    return construct(
        f".{LANES[inlet]}", str(record["crossed"]).lower(), arms(plugs), arms(marks)
    )


def world_proofs(
    geometry: Record, archived: dict[str, str], readings: Record
) -> list[str]:
    statements = [
        "open ListeningDesk",
        "#print axioms ListeningDesk.targetLane",
        "#print axioms ListeningDesk.distanceBound",
        "#print axioms ListeningDesk.rejected",
        theorem(
            "listening_desk_overpass_clearance",
            "(1920 : Int) - 290 - 115 = 1515",
            "by decide",
        ),
    ]
    for key, world in STATES.items():
        actual = geometry["worlds"][world]
        answer = actual["answer"]
        seen = readings["readings"][key]
        if seen["answer"] != answer or (key in VARIANTS and archived[key] != answer):
            raise ValueError(
                "The checked source identifies a different physical cable outcome."
            )
        stem = f"{PREFIX}_{key}"
        item = f"{stem}_world"
        statements += [
            f"def {item} : World := {model(actual)}",
            theorem(
                f"{stem}_gt",
                f"nearest {item} .{answer.lower()}",
                "by\n  intro q different\n  cases q <;> first | contradiction | decide",
            ),
        ]
    return statements


def nearest_proof(evidence: str, answer: str) -> str:
    result = ["by", "  intro w h q different", "  cases q"]
    for key in OPTIONS:
        if key == answer:
            result.append("  · exact (different rfl).elim")
        else:
            result.append(
                f"  · exact closer {evidence} w h .{answer.lower()} .{key.lower()} (by decide)"
            )
    return "\n".join(result)


def source_proofs(
    options: dict[str, str], _archived: dict[str, str], source_receipt: Record
) -> list[str]:
    if options != OPTIONS:
        raise ValueError(
            "The query options must name the current four lettered copper dots."
        )
    statements = []
    for state in STATES:
        reading = source_receipt["readings"][state]
        answer = reading["answer"]
        stem = f"{PREFIX}_{state}"
        item, evidence = f"{stem}_world", f"{stem}_seen"
        statements += [
            f"def {evidence} : Seen := {model(reading, reading=True)}",
            theorem(
                f"{stem}_compatible",
                f"admits {evidence} {item}",
                "by\n  refine ⟨rfl, rfl, ?_, ?_⟩\n  · intro lane\n    cases lane <;> unfold Contains ListeningDesk.In <;> decide\n  · intro p\n    cases p <;> unfold Contains ListeningDesk.In <;> decide",
            ),
            theorem(
                f"{stem}_admitted_world",
                f"∃ w : World, admits {evidence} w",
                construct(item, f"{stem}_compatible"),
            ),
        ]
        for key in OPTIONS:
            verdict = f"nearest w .{key.lower()}"
            if key == answer:
                proof = nearest_proof(evidence, answer)
            else:
                verdict = f"¬ ({verdict})"
                proof = f"fun w h => rejected w .{answer.lower()} .{key.lower()} (by decide) (closer {evidence} w h .{answer.lower()} .{key.lower()} (by decide))"
            statements.append(
                theorem(
                    option_name(stem, key),
                    f"∀ w : World, admits {evidence} w → {verdict}",
                    proof,
                )
            )
        statements.append(
            theorem(
                f"{stem}_source",
                f"∀ w : World, admits {evidence} w → nearest w .{answer.lower()}",
                option_name(stem, answer),
            )
        )
    base = source_receipt["readings"]["base"]["answer"].lower()
    for role in (1, 2, 3):
        stem = f"{PREFIX}_omit_{role}"
        alternate = source_receipt["readings"][f"omit_{role}"]["answer"].lower()
        statements.append(
            theorem(
                f"{stem}_reverses",
                f"¬ nearest {stem}_world .{base}",
                f"rejected {stem}_world .{alternate} .{base} (by decide) (by decide)",
            )
        )
    return statements


RECIPE = Recipe(
    CASE.query,
    PREFIX,
    source,
    world_proofs,
    check_geometry,
    labels,
    option_proofs=source_proofs,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
)

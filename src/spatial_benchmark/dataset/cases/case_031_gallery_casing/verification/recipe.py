"""Validate native captures and produce per-option nearest-socket certificates."""

from math import isclose
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_031_gallery_casing.case import CASE
from spatial_benchmark.dataset.cases.case_031_gallery_casing.layout import (
    CORE_Y,
    FILMS,
    OPTIONS,
    TILE_M,
    WORLDS,
    geometry as authored,
    role_and_world,
)
from spatial_benchmark.dataset.cases.case_031_gallery_casing.verification.evidence import (
    source,
)
from spatial_benchmark.dataset.packets.originals import VARIANTS
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import interval, point, theorem
from spatial_benchmark.verification.recipe import Recipe

PREFIX = "gallery_casing"
WITNESSES = {
    1: {"Green floor datum", "Blue floor datum", "Removable service lids"},
    2: {"Green end stop", "Dark masonry toe trim"},
    3: {"Blue end stop", "Dark masonry toe trim"},
    4: {"Brass centerline inlay", *(f"Socket {pick} center" for pick in OPTIONS)},
}
STATES = {
    "base": "base",
    "twin": "omit_2",
    **{f"omit_{i}": f"omit_{i}" for i in range(1, 5)},
}


def same(a: float, b: float) -> bool:
    return isclose(a, b, abs_tol=1e-5, rel_tol=0)


def check_geometry(geometry: Record, rendered: Record) -> list[str]:
    if geometry != authored() or rendered["authored_layout"] != geometry:
        raise ValueError("The evaluated casing differs from the proof world.")
    if rendered["stage"] != "dressed":
        raise ValueError("Use the audited dressed camera pool.")
    captures = rendered["captures"]
    index = {(r["variant"], r["view"]): r for r in captures}
    expected = {(r.variant, r.view.id) for r in CASE.captures(rendered["stage"])}
    if expected != index.keys() or len(captures) != len(index):
        raise ValueError("A physically rendered original or omission is missing.")

    for (variant, view), row in index.items():
        role, name = role_and_world(variant, view)
        actual = row["findings"]
        model = WORLDS[name]
        spec = model.record()
        center = (float(model.centroid_x) * TILE_M / 1000, CORE_Y * TILE_M / 1000)
        length = (model.inner_blue - model.left) * TILE_M / 1000
        camera = row["camera"]["matrix_world"]
        base = index["base", role]["camera"]["matrix_world"]
        shift = (model.total - WORLDS["base"].total) * TILE_M / 1000 if role == 3 else 0
        if (
            actual["role"] != role
            or actual["world"] != name
            or actual["answer"] != spec["answer"]
            or actual["camera_type"] != "ORTHO"
            or actual["native_size"] != list(FILMS[role].pixels)
            or not same(actual["orthographic_width_m"], FILMS[role].width * TILE_M)
            or not all(
                same(a, b)
                for a, b in zip(center, actual["core_center_m"][:2], strict=True)
            )
            or not same(length, actual["core_span_m"][0])
            or set(actual["physical_witnesses"]) != WITNESSES[role]
            or not all(
                same(camera[i][j], base[i][j] + (shift if (i, j) == (0, 3) else 0))
                for i in range(4)
                for j in range(4)
            )
        ):
            raise ValueError(
                f"The native source geometry, view or witness changed at {row['path']}."
            )

    return [
        "Every capture checks the evaluated opaque core center and span, registered survey pose, and first-hit visibility of its role's physical source witnesses.",
        "The blue service camera follows its end datum by exactly six tiles in the total-span control while preserving its local orientation and chart.",
        "The closed frontage verifies both end marks without exposing the core. The aisle verifies four socket centers and the aligned brass inlay while the far stop is excluded.",
    ]


def labels(rendered: Record) -> dict[str, str]:
    worlds = rendered["authored_layout"]["worlds"]
    return {variant: worlds[STATES[variant]]["answer"] for variant in VARIANTS}


def lean_record(*terms: object) -> str:
    return "⟨" + ", ".join(map(str, terms)) + "⟩"


def arms(values: dict[str, str]) -> str:
    return "(fun " + " ".join(f"| .{k.lower()} => {v}" for k, v in values.items()) + ")"


def exact(world: Record) -> str:
    sockets = arms(
        {tag: point(p) for tag, p in zip(OPTIONS, world["sockets"], strict=True)}
    )
    return lean_record(world["total"], world["left"], world["right"], CORE_Y, sockets)


def read_term(value: Record) -> str:
    mouth = arms(
        {
            tag: lean_record(interval(x), interval(y))
            for tag, (x, y) in value["sockets"].items()
        }
    )
    measured = [
        interval(value[key]) for key in ("total", "green", "blue", "centerline")
    ]
    return lean_record(*measured, mouth)


def world_proofs(
    geometry: Record, archived: dict[str, str], source_receipt: Record
) -> list[str]:
    proofs = [
        "open GalleryCasing",
        "#print axioms GalleryCasing.centerBound",
        "#print axioms GalleryCasing.distanceBound",
        "#print axioms GalleryCasing.rejected",
    ]
    for state, key in STATES.items():
        node = geometry["worlds"][key]
        answer = node["answer"]
        reading = source_receipt["readings"][state]
        if reading["answer"] != answer or (
            state in VARIANTS and archived[state] != answer
        ):
            raise ValueError("The measured source and exact GT disagree.")
        stem = f"{PREFIX}_{state}"
        item = f"{stem}_world"
        proofs += [
            f"def {item} : World := {exact(node)}",
            theorem(
                f"{stem}_valid_core",
                f"validCore {item}",
                "by unfold validCore coreRight; decide",
            ),
            theorem(
                f"{stem}_gt",
                f"nearest {item} .{answer.lower()}",
                "by\n  intro q distinct\n  cases q <;> first | contradiction | decide",
            ),
        ]
    return proofs


def nearest_proof(observation: str, answer: str) -> str:
    statements = ["by", "  intro w h q different", "  cases q"]
    for tag in OPTIONS:
        if tag == answer:
            statements.append("  · exact (different rfl).elim")
        else:
            statements.append(
                f"  · exact closer {observation} w h .{answer.lower()} .{tag.lower()} (by decide)"
            )
    return "\n".join(statements)


def source_proofs(
    options: dict[str, str], _archived: dict[str, str], source_receipt: Record
) -> list[str]:
    if options != OPTIONS:
        raise ValueError("Each option must name its corresponding socket.")
    proofs = []
    for state in STATES:
        reading = source_receipt["readings"][state]
        answer = reading["answer"]
        stem = f"{PREFIX}_{state}"
        item = f"{stem}_world"
        observation = f"{stem}_evidence"
        proofs += [
            f"def {observation} : Seen := {read_term(reading)}",
            theorem(
                f"{stem}_compatible",
                f"admits {observation} {item}",
                "by\n  refine ⟨?_, ?_, ?_, ?_, ?_⟩\n  · unfold GalleryCasing.In; decide\n  · unfold GalleryCasing.In; decide\n  · unfold GalleryCasing.In; decide\n  · unfold GalleryCasing.In; decide\n  · intro q\n    cases q <;> unfold GalleryCasing.In <;> decide",
            ),
            theorem(
                f"{stem}_some_world",
                f"∃ w : World, admits {observation} w",
                lean_record(item, f"{stem}_compatible"),
            ),
            theorem(
                f"{stem}_center",
                f"∀ w : World, admits {observation} w → GalleryCasing.In {interval(reading['center2'])} (centerX2 w)",
                f"fun w h => centerBound {observation} w h",
            ),
        ]
        admitted = f"∀ w : World, admits {observation} w → "
        for tag in OPTIONS:
            name = option_name(stem, tag)
            claim = f"nearest w .{tag.lower()}"
            if tag == answer:
                tactic = nearest_proof(observation, answer)
            else:
                claim = f"¬ ({claim})"
                tactic = (
                    f"fun w h => rejected w .{answer.lower()} .{tag.lower()} (by decide) "
                    f"(closer {observation} w h .{answer.lower()} .{tag.lower()} (by decide))"
                )
            proofs.append(theorem(name, admitted + claim, tactic))
        proofs.append(
            theorem(
                f"{stem}_source",
                admitted + f"nearest w .{answer.lower()}",
                option_name(stem, answer),
            )
        )

    for role in range(1, 5):
        stem = f"{PREFIX}_omit_{role}"
        alt = source_receipt["readings"][f"omit_{role}"]["answer"]
        base = source_receipt["readings"]["base"]["answer"]
        proofs.append(
            theorem(
                f"{stem}_reverses",
                f"¬ nearest {stem}_world .{base.lower()}",
                f"rejected {stem}_world .{alt.lower()} .{base.lower()} (by decide)"
                " (by decide)",
            )
        )
    return proofs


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

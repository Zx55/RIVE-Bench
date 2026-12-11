"""Bind rendered camera contracts, exact state outcomes and raw-source Lean proofs."""

from itertools import product
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_011_instrument_routes.case import CASE
from spatial_benchmark.dataset.cases.case_011_instrument_routes.layout import (
    BASE,
    CONTROL_NAMES,
    FACES,
    OPTIONS,
    SIZE,
    capture_spec,
    schedule,
)
from spatial_benchmark.dataset.cases.case_011_instrument_routes.verification.evidence import (
    CAMERA_AXIS_RADIUS_PX,
    source,
)
from spatial_benchmark.dataset.packets.originals import VARIANTS
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe

PREFIX = "instrument"


def nadir_guard(camera: Record) -> bool:
    # The rim chart refers to an overhead perspective camera. The vertical
    # orthogonal foot is the vanishing point of downward vertical directions.
    # The shared Blender camera uses a 36mm horizontal sensor.
    row = camera["matrix_world"][2]
    focal_px = camera["lens_mm"] * SIZE[0] / 36
    return row[2] > 0 and all(
        focal_px * abs(row[i] / row[2]) <= CAMERA_AXIS_RADIUS_PX for i in (0, 1)
    )


def mark_required(data: Record, roles: tuple[str, ...], view: int) -> None:
    keys = [
        name
        for name in data["expected_meshes"]
        if any(name.startswith(role) for role in roles)
    ]
    if not keys:
        raise ValueError(f"An evaluated original has no cue marks in view {view}.")
    for name in keys:
        actual = data["first_ray_hits"].get(name)
        if actual != data["expected_meshes"][name]:
            raise ValueError(
                f"A required cue is obscured in view {view}: {name} fell on {actual}."
            )
        x, y = data["projected_marks"][name]
        if not 3 < x < SIZE[0] - 3 or not 3 < y < SIZE[1] - 3:
            raise ValueError(f"A required cue is out of frame in view {view}: {name}.")


def check_geometry(geometry: Record, world: Record) -> list[str]:
    if geometry != CASE.layout() or world["authored_layout"] != geometry:
        raise ValueError("Case geometry and the stage renderer's world must agree.")
    if world["answers"] != {
        variant: {name: state.answer() for name, state in schedule(variant).items()}
        for variant in VARIANTS
    }:
        raise ValueError("Renderer assignments and geometric verdicts differ.")
    shots = (view.id for view in (*CASE.source_views, *CASE.private_views))
    entries = {(row["variant"], row["view"]): row for row in world["frames"]}
    if set(entries) != set(product(VARIANTS, shots)):
        raise ValueError(
            "The evaluated canonical and control camera records are incomplete."
        )

    for (variant, view), row in entries.items():
        altered, source_view = capture_spec(view)
        camera = entries["base", source_view]["camera"]
        data = row["findings"]
        step = schedule(variant)[altered]
        if (
            data["control"] != altered
            or data["original_view"] != source_view
            or row["camera"]["matrix_world"] != camera["matrix_world"]
            or row["camera"]["lens_mm"] != camera["lens_mm"]
        ):
            raise ValueError(
                "A paired observation has a mismatched pose or transfer state."
            )

        if source_view != 1:
            hits = data["hidden_pad_ray_hits"]
            if not hits or any(not x or "copper terminal" in x for x in hits.values()):
                raise ValueError(
                    "A non-intake view exposes at least one measured pad center."
                )
        if source_view == 1:
            mark_required(data, ("badge:", "intake0:screw", "intake1:screw"), view)
            if not nadir_guard(camera) or not 0 < data["pad_to_rim_parallax_mm"] <= 28:
                raise ValueError("The intake camera parallax needs a new source bound.")
        elif source_view in (2, 3):
            mark_required(data, ("coupler:", "badge:"), view)
            role = source_view - 2
            if data["rail_links"] != list((step.first, step.second)[role]):
                raise ValueError("The inspected mating rail assignment differs.")
            donor_tags = FACES[role]
            recv_tags = FACES[role + 1]
            if (
                not set(f"badge:{tag}" for tag in (*donor_tags, *recv_tags))
                <= data["expected_meshes"].keys()
            ):
                raise ValueError("A transfer has missing carrier plates.")
        elif source_view == 4:
            mark_required(data, ("bar:", "badge:"), view)
            if data["rail_links"] != list(step.fork):
                raise ValueError("The two painted threshold joins differ.")
        if source_view in (3, 4):
            mark_required(data, ("index:", "index-origin:"), view)
        if source_view in (5, 6):
            mark_required(data, ("bar:", "seated:screw", "seated:key", "probe:"), view)
            if (
                not nadir_guard(camera)
                or not 0 < data["probe_cap_to_rim_parallax_mm"] <= 36
                or data["yaw"] != step.yaw[source_view - 5]
            ):
                raise ValueError(
                    "The cap projection or visible keyed seat needs review."
                )
            for letter, point in data["probe_vertical_line_on_pad_plane"].items():
                top = data["projected_marks"][f"probe:{letter}"]
                if max(abs(a - b) for a, b in zip(point, top, strict=True)) > 19:
                    raise ValueError(
                        f"Probe {letter} needs a larger pad-plane depth allowance."
                    )
    return [
        "all primary and alternate cameras re-use their own unchanged pose and lens",
        "badge plates and both engaged pawls are visible on each independent rail bridge",
        "both test routes carry their own visible threshold bars and no crossover",
        "native rim screws, keys and probe caps pass the evaluated camera visibility contracts",
        "rendered vertical-axis projections stay within reviewed caps-to-rim parallax bounds",
        "all photographed covered pad centers ray-test behind opaque shell or fixture geometry",
    ]


def angled(values: list[str]) -> str:
    return "⟨" + ", ".join(values) + "⟩"


def pair(values: list[int] | tuple[int, ...]) -> str:
    return angled([str(x) for x in values])


def swaps(observed: Record) -> str:
    bits = [
        observed[field][0] == 1 for field in ("pad_order", "first", "second", "fork")
    ]
    bits.extend(yaw == 1 for yaw in observed["yaw"])
    return angled([str(bit).lower() for bit in bits])


def picks(answer: str) -> str:
    return "[" + ", ".join(f".{letter.lower()}" for letter in answer) + "]"


def option_truth(world: str, option: str, answer: str) -> str:
    claim = f"{world}.contact .{option.lower()}"
    return claim if option in answer else f"¬ {claim}"


def world_proofs(
    geometry: Record, answers: dict[str, str], measured: Record
) -> list[str]:
    result = ["open InstrumentRoutes"]
    pad_minus, pad_plus = map(pair, geometry["pads"])
    for variant in VARIANTS:
        for control, model in schedule(variant).items():
            stem = f"{PREFIX}_{variant}" + ("" if control == "main" else f"_{control}")
            world = f"{stem}_world"
            observed = {
                field: getattr(model, field)
                for field in ("pad_order", "first", "second", "fork", "yaw")
            }
            branches = "\n".join(
                f"  | .{label.lower()} => {pair(point)}"
                for label, point in zip(OPTIONS, model.probes, strict=True)
            )
            result.append(
                f"def {world} : SurveyWorld where\n"
                f"  travel := {swaps(observed)}\n"
                f"  pad flag := if flag then {pad_plus} else {pad_minus}\n"
                f"  probes\n{branches}"
            )
            if control == "main" and answers[variant] != model.answer():
                raise ValueError(
                    "The checked travel geometry and archived labels disagree."
                )
            result.extend(
                (
                    theorem(
                        f"{stem}_{'gt' if control == 'main' else 'counterexample'}",
                        f"{world}.selected = {picks(model.answer())}",
                    ),
                    *(
                        theorem(
                            f"{stem}_world_option_{letter.lower()}",
                            option_truth(world, letter, model.answer()),
                        )
                        for letter in OPTIONS
                    ),
                )
            )
    assert len(CONTROL_NAMES) == 9 and BASE.answer() in answers.values()
    return result


def source_proofs(
    options: dict[str, str], answers: dict[str, str], source: Record
) -> list[str]:
    if options != CASE.options:
        raise ValueError("The checked option set needs the same four probe labels.")
    out = []
    for variant, answer in answers.items():
        evidence = source["instrument_metrology"][variant]
        if evidence["answer"] != answer:
            raise ValueError(
                "The source-derived contact decisions differ from world geometry."
            )
        stem = f"{PREFIX}_{variant}"
        observed = f"{stem}_originals"
        world = f"{stem}_world"
        pad_a, pad_b = (
            angled([pair(band) for band in pad]) for pad in evidence["pads_mm"]
        )
        points = "\n".join(
            f"  | .{label.lower()} => {angled([pair(band) for band in axes])}"
            for label, axes in evidence["probes_case_mm"].items()
        )
        out.extend(
            (
                f"def {observed} : SurveyEvidence where\n"
                f"  travel := {swaps(evidence)}\n"
                f"  pad flag := if flag then {pad_b} else {pad_a}\n"
                f"  probe\n{points}",
                theorem(
                    f"{stem}_world_conforms",
                    f"{observed}.admits {world}",
                    "by\n  refine ⟨rfl, ?_, ?_⟩\n  · intro side\n    cases side <;> decide\n"
                    "  · intro option\n    cases option <;> decide",
                ),
                theorem(
                    f"{stem}_source_has_witness",
                    f"∃ w : SurveyWorld, {observed}.admits w",
                    angled([world, f"{stem}_world_conforms"]),
                ),
            )
        )
        names = []
        for label in OPTIONS:
            value = label.lower()
            pick = f"ProbePick.{value}"
            yes = label in answer
            check = f"{stem}_bound_{value}"
            out.append(
                theorem(
                    check,
                    f"{'insideAll' if yes else 'outsideAll'} "
                    f"({observed}.pad ({observed}.travel.kitAt (!{pick}.west))) ({observed}.probe {pick})",
                )
            )
            name = option_name(stem, label)
            names.append(name)
            out.append(
                theorem(
                    name,
                    f"∀ w : SurveyWorld, {observed}.admits w → ({option_truth('w', label, answer)})",
                    f"by\n  intro w hf\n  exact {'inside' if yes else 'outside'}_from_measurement hf {check}",
                )
            )
        statements = " ∧ ".join(
            f"({option_truth('w', label, answer)})" for label in OPTIONS
        )
        out.append(
            theorem(
                f"{stem}_source",
                f"∀ w : SurveyWorld, {observed}.admits w → {statements}",
                "by\n  intro w hw\n  exact "
                + angled([f"{name} w hw" for name in names]),
            )
        )
    return out


def labels(world: Record) -> dict[str, str]:
    return {variant: world["answers"][variant]["main"] for variant in VARIANTS}


RECIPE = Recipe(
    CASE.query,
    PREFIX,
    source,
    world_proofs,
    check_geometry,
    labels,
    option_proofs=source_proofs,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
    multiple_select=True,
)

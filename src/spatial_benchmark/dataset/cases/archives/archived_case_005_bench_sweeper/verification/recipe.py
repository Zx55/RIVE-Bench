"""Check handpicked native evidence and every projected-edge option in Lean."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import interval, point, theorem
from spatial_benchmark.verification.recipe import Recipe

from spatial_benchmark.dataset.cases.archives.archived_case_005_bench_sweeper.layout import (
    CAMERA_WIDTH_M,
    OPTIONS,
    QUERY,
    WORLDS,
    geometry,
    role_world,
)
from .evidence import FRAME, KEYS, PAD, source

STATES = tuple(KEYS)
PREFIX = "sweeper"


def labels(world: Record) -> dict[str, str]:
    return {key: world["answers"][key] for key in ("base", "twin")}


def check_geometry(layout: Record, world: Record) -> list[str]:
    if world["stage"] != "dressed" or world["case"] != QUERY:
        raise ValueError("Expected the final dressed scraper scene.")
    if layout != geometry() or world["layout"] != layout:
        raise ValueError(
            "The native geometry differs from the measured scraper layout."
        )
    rows = {(r["variant"], r["view"]): r for r in world["captures"]}
    if set(rows) != {key for pair in KEYS.values() for key in pair}:
        raise ValueError("Expected six separately rendered working/service roles.")
    camera = rows["base", 1]["camera"]["matrix_world"]
    if world["answers"] != {name: variant.answer for name, variant in WORLDS.items()}:
        raise ValueError("The archived variant answers have changed.")
    for key, row in rows.items():
        role, variant = role_world(*key)
        observed = row["findings"]
        if row["camera"]["matrix_world"] != camera or camera[2][:3] != [0, 0, 1]:
            raise ValueError(
                "The physical camera axes changed across the native roles."
            )
        if observed["camera_ortho_width_m"] != CAMERA_WIDTH_M or observed[
            "shape_wh"
        ] != list(FRAME):
            raise ValueError("The native view departed from the supported film scale.")
        if (
            observed["role"] != role
            or observed["physical_state"] != variant
            or not observed["clutter_props"]
        ):
            raise ValueError("The case or final background prop layer is missing.")
        checked = layout["worlds"][variant]["geometry"]
        pitch = observed["spring"]["axial_pitch_mm"]
        if (
            abs(pitch - checked["spring_pitch_mm"][role - 1]) > 1e-5
            or observed["spring_visible_probes"] < 25
        ):
            raise ValueError(
                "The native spring does not register its installed compression."
            )
        if role == 1 and (
            observed["blade_and_offset_hidden_probes"] != 96
            or observed["clear_drop_probes"] != 66
            or set(observed["bin_mouths"]) != set(OPTIONS)
        ):
            raise ValueError(
                "The working capture lacks blade concealment or bin-mouth clearance evidence."
            )
        if role == 2 and observed["edge_lip_visible_probes"] != 33:
            raise ValueError("The service capture does not expose the full brown edge.")
    return [
        "Two fixed rail poses and the real variable-pitch spring screw register every captured stop.",
        "The opaque roof covers the full bent segment and brown edge in each working pose, validated at 96 mesh ray witnesses.",
        "All four straight-walled steel bin mouths retain exposed rims at both ends.",
        "The corresponding installed mouth receives unobstructed edge rays beneath the blade in each working pose.",
        "Each uncovered photograph exposes both corners and the full width of the brown lip.",
    ]


def exact_proofs(
    layout: Record, archived: dict[str, str], evidence: Record
) -> list[str]:
    checks = ["open BenchSweeper"]
    for state in STATES:
        key = f"{PREFIX}_{state}"
        world = layout["worlds"][state]
        expected = world["answer"]
        if state in archived and archived[state] != expected:
            raise ValueError("An archived answer disagrees with the authored option.")
        low, high = [world["service"] + offset for offset in world["offsets"]]
        s = point(
            [
                world["working"],
                world["service"],
                low,
                high,
                layout["blade_edge_ordinate_mm"],
            ]
        )
        checks.append(f"def {key}_world : Sweeper := {s}")
        for letter, mouth in layout["bin_mouths_mm"].items():
            name = f"{key}_world_option_{letter.lower()}"
            prop = f"covers ({point(mouth)} : Rect) (projected {key}_world)"
            checks.append(theorem(name, prop if expected == letter else f"¬ ({prop})"))

        row = evidence["bounds_by_state"][state]
        expected_endpoint = world["geometry"]["blade_endpoints_mm"]
        xy = point(
            [
                expected_endpoint[0][0],
                expected_endpoint[1][0],
                expected_endpoint[0][1],
                expected_endpoint[1][1],
            ]
        )
        checks.append(
            theorem(
                f"{key}_gt",
                f"projected {key}_world = ({xy} : Rect) ∧ covers ({point(layout['bin_mouths_mm'][expected])} : Rect) (projected {key}_world)",
            )
        )
        checks.extend(consistency(key, row))
    return checks


def box_term(row: Record) -> str:
    return point([*row["envelope_px"][0], *row["envelope_px"][1]])


def mouth_term(limits: list[int]) -> str:
    return (
        "⟨"
        + ", ".join(
            interval(((val - PAD) * 1000, (val + PAD) * 1000)) for val in limits
        )
        + "⟩"
    )


def consistency(key: str, row: Record) -> list[str]:
    read = row["reading"]
    (xa, ya), (xb, yb) = row["physical_edge_projection_px"]
    edge_term = point([min(xa, xb), max(xa, xb), min(ya, yb), max(ya, yb)])
    checks = [f"def {key}_source_box : Rect := {box_term(read)}"]
    prop = f"encloses {key}_source_box {edge_term} ∧ ordered ({edge_term} : Rect)"
    for letter, exact_mouth in row["physical_mouths_px"].items():
        name = f"{key}_mouth_{letter.lower()}"
        checks.append(
            f"def {name} : UncertainMouth := {mouth_term(read['bins_px'][letter])}"
        )
        prop += f" ∧ agrees {name} {point(exact_mouth)}"
    return [*checks, theorem(f"{key}_observations_consistent", prop)]


def option_proofs(
    options: dict[str, str], _answers: dict[str, str], evidence: Record
) -> list[str]:
    checks = []
    for state, row in evidence["bounds_by_state"].items():
        key = f"{PREFIX}_{state}"
        for letter in options:
            mouth = f"{key}_mouth_{letter.lower()}"
            source_box = f"{key}_source_box"
            certified = row["answer"] == letter
            premise = (
                f"covers (innerMouth {mouth}) {source_box}"
                if certified
                else f"disjoint {source_box} (outerMouth {mouth})"
            )
            verified = f"{mouth}_certificate"
            checks.append(theorem(verified, premise))
            predicate = "covers actual edge" if certified else "¬ covers actual edge"
            bind = f"∀ edge actual : Rect, encloses {source_box} edge → agrees {mouth} actual → ordered edge → "
            tactic = (
                f"by intro edge actual h a o; exact robustFit h a {verified}"
                if certified
                else f"by intro edge actual h a o; exact robustExclusion h a o {verified}"
            )
            checks.append(theorem(option_name(key, letter), bind + predicate, tactic))
            if certified:
                checks.append(
                    theorem(
                        f"{key}_source", bind + predicate, f"{option_name(key, letter)}"
                    )
                )
    return checks


RECIPE = Recipe(
    QUERY,
    PREFIX,
    source,
    exact_proofs,
    check_geometry,
    labels=labels,
    option_proofs=option_proofs,
    lean_sources=Path(__file__).parents[1] / "lean",
)

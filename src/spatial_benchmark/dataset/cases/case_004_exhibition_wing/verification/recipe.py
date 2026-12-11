"""Bind all seven original roles and emit source-quantified option proofs."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_004_exhibition_wing.case import CASE
from spatial_benchmark.dataset.cases.case_004_exhibition_wing.layout import (
    HEIGHT,
    OPTIONS,
    WIDTH,
    SCREEN,
    SOURCE,
    STATES,
    TILE,
    chart,
    geometry,
    role_world,
    room_camera,
)
from spatial_benchmark.dataset.cases.case_004_exhibition_wing.verification.evidence import (
    source,
)
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import interval, theorem
from spatial_benchmark.verification.recipe import Recipe

PREFIX = "exhibition_wing"
STATE = {"base": "base", "twin": "omit_1", **{f"omit_{i}": f"omit_{i}" for i in SOURCE}}
BRIDGES = ("first", "middle", "last")


def check_geometry(layout: Record, rendered: Record) -> list[str]:
    if layout != geometry() or rendered["authored_layout"] != layout:
        raise ValueError(
            "The Blender captures do not agree with the exact wing geometry."
        )
    if rendered["stage"] != "dressed":
        raise ValueError("Use the dressed originals and their matched controls.")
    captures = rendered["captures"]
    index = {(item["variant"], item["view"]): item for item in captures}
    expected = {(e.variant, e.view.id) for e in CASE.captures("dressed")}
    if index.keys() != expected or len(captures) != len(expected):
        raise ValueError("One or more native matched captures is absent or repeated.")
    for (variant, number), cap in index.items():
        role, key = role_world(variant, number)
        world = STATES[key]
        marks = cap["findings"]
        if role <= 2:
            eye = room_camera(world, role).eye
            camera_type, size, sign = "PERSP", [WIDTH, HEIGHT], 0
        else:
            survey = chart(world, role)
            eye = (*survey.center, 19)
            camera_type, size, sign = "ORTHO", list(survey.size), survey.sign
        if (
            marks["role"] != role
            or marks["world"] != key
            or marks["answer"] != world.answer()
            or marks["camera_type"] != camera_type
            or marks["size"] != size
            or len(marks["connected_floor_routes"]) != 3
            or any(
                len(route["samples"]) != 39 for route in marks["connected_floor_routes"]
            )
            or any(
                abs(v - float(t)) > 0.00001
                for v, t in zip(marks["eye_tiles"], eye, strict=True)
            )
            or any(
                abs(row[3] - t * TILE) > 0.00001
                for row, t in zip(cap["camera"]["matrix_world"][:3], eye, strict=True)
            )
        ):
            raise ValueError(f"Missing structural or camera audit for {cap['path']}.")
        if role <= 2:
            blue_x, blue_y = world.positions()["blue"]
            for interval_world, interval_local, datum in zip(
                marks["opaque_board_actual_box"],
                SCREEN,
                (blue_x, blue_y, 0),
                strict=True,
            ):
                if any(
                    abs(v - d - datum) > 0.00001
                    for v, d in zip(interval_world, interval_local, strict=True)
                ):
                    raise ValueError(
                        "Actual optical panel dimensions differ from the geometry."
                    )
            if (
                len(marks["bright_mesh_first_hits"]) != 9
                or len(marks["row_projections"]) != 9
                or marks["full_lamp_frustum_px"] < 300
                or marks["recognizable_patch_px"][0] < 10
                or marks["recognizable_patch_px"][1] < 19
                or (not marks["red_expected"] and marks["full_lamp_cover_mm"] <= 0)
            ):
                raise ValueError(
                    f"The native globe visibility certificate fails for {cap['path']}."
                )
        if role >= 3 and (
            marks["sign"] != sign
            or len(marks["visible_mosaic_or_mat_samples"]) != (3 if role == 4 else 2)
        ):
            raise ValueError("A signed native survey has incomplete mark support.")
    return [
        "Three traversable connector centerlines cross the common tiled foundation, with 39 native ray samples per connector per world.",
        "Blender camera extrinsics agree with each shifted room group. A complete relevant glimpse of both ring inserts exists only in the signed middle view.",
        "The camera-local optical audit checks actual screen dimensions, nine direct red-core rays, complete native lamp cover, and independent stud locations.",
        "Source selection includes seven ordered raw inputs. All matched worlds and boundary exposures stay private.",
    ]


def labels(rendered: Record) -> dict[str, str]:
    return {
        key: rendered["authored_layout"]["worlds"][state]["answer"]
        for key, state in STATE.items()
        if key in ("base", "twin")
    }


def tuple_lean(*fields: object) -> str:
    return "⟨" + ", ".join(map(str, fields)) + "⟩"


def arms(names: tuple[str, ...], values: list[object]) -> str:
    return (
        "(fun "
        + " ".join(f"| .{tag} => {v}" for tag, v in zip(names, values, strict=True))
        + ")"
    )


def options(values: Record) -> str:
    return arms(
        tuple(letter.lower() for letter in OPTIONS),
        [values[letter] for letter in OPTIONS],
    )


def boolean(value: bool) -> str:
    return "true" if value else "false"


def exact_term(world: Record) -> str:
    return tuple_lean(
        world["lamp_millitiles"],
        arms(BRIDGES, world["steps_x"]),
        options(world["mats_millitiles"]),
        options({k: boolean(v) for k, v in world["mat_faces_exhibition"].items()}),
    )


def seen_term(read: Record) -> str:
    return tuple_lean(
        *(interval(b) for b in read["view_bands"]),
        arms(BRIDGES, [interval(b) for b in read["step_bands"]]),
        options({k: interval(b) for k, b in read["mat_bands"].items()}),
        options(
            {k: boolean(v["toward_display_end"]) for k, v in read["options"].items()},
        ),
    )


def proposition(subject: str, scale: str, letter: str, answer: str) -> str:
    return f"{'' if letter in answer else '¬ '}left {subject} {scale} .{letter.lower()}"


def aggregate(subject: str, scale: str, answer: str) -> str:
    return " ∧ ".join(proposition(subject, scale, letter, answer) for letter in OPTIONS)


def world_proofs(
    layout: Record, archived: dict[str, str], evidence: Record
) -> list[str]:
    result = [
        "open ExhibitionWing",
        *(
            f"#print axioms ExhibitionWing.{name}"
            for name in ("uniqueIntegerStep", "transported", "takeLeft", "excludeLeft")
        ),
    ]
    for key, s in STATE.items():
        model = layout["worlds"][s]
        recovered = evidence["readings"][key]
        answer = model["answer"]
        if answer != recovered["answer"] or archived.get(key, answer) != answer:
            raise ValueError(f"Exact and observed predictions disagree for {key}.")
        stem = f"{PREFIX}_{key}"
        world = f"{stem}_world"
        result.append(f"def {world} : World := {exact_term(model)}")
        exact = []
        for k in OPTIONS:
            name = f"{stem}_exact_{k.lower()}"
            result.append(theorem(name, proposition(world, "1", k, answer)))
            exact.append(name)
        result.append(
            theorem(f"{stem}_gt", aggregate(world, "1", answer), tuple_lean(*exact))
        )
    base = layout["worlds"]["base"]["answer"]
    for i in SOURCE:
        changed = layout["worlds"][f"omit_{i}"]["answer"]
        differing = next(
            letter for letter in OPTIONS if (letter in base) != (letter in changed)
        )
        a, b = ("base", f"omit_{i}") if differing in base else (f"omit_{i}", "base")
        aa, bb = (f"{PREFIX}_{arm}" for arm in (a, b))
        result.append(
            theorem(
                f"{PREFIX}_omit_{i}_changes_option",
                f"left {aa}_world 1 .{differing.lower()} ∧ ¬ left {bb}_world 1 .{differing.lower()}",
                tuple_lean(
                    f"{aa}_exact_{differing.lower()}", f"{bb}_exact_{differing.lower()}"
                ),
            )
        )
    return result


def source_proofs(
    choices: dict[str, str], _archived: dict[str, str], evidence: Record
) -> list[str]:
    if choices != OPTIONS:
        raise ValueError("The four observer options have changed.")
    result = []
    domain = "∀ (w : World) (d : Int), 0 < d → FitsAt"
    for key in STATE:
        read = evidence["readings"][key]
        answer = read["answer"]
        stem = f"{PREFIX}_{key}"
        seen, world, steps = (
            f"{stem}_{suffix}" for suffix in ("seen", "world", "steps")
        )
        values = [f"({v['delta_x_tiles'][0]})" for v in read["room_transfers"]]
        result.extend(
            [
                f"def {seen} : Seen := {seen_term(read)}",
                f"def {steps} : Bridge → Int := {arms(BRIDGES, values)}",
                theorem(
                    f"{stem}_fits",
                    f"FitsAt {seen} 1 {world}",
                    "by\n  refine ⟨by decide, by decide, ?_, ?_, ?_⟩\n"
                    "  · intro k; cases k <;> decide\n"
                    "  · intro p; cases p <;> decide\n"
                    "  · intro p; cases p <;> decide",
                ),
                theorem(
                    f"{stem}_has_world",
                    f"∃ w : World, FitsAt {seen} 1 w",
                    tuple_lean(world, f"{stem}_fits"),
                ),
                theorem(
                    f"{stem}_strict_offsets",
                    f"∀ (w : World) (d : Int), FitsAt {seen} d w → ∀ k, w.steps k = {steps} k",
                    f"by\n  intro w d obs k\n  apply uniqueIntegerStep ({seen}.step k)\n"
                    "  · cases k <;> decide\n  · cases k <;> decide\n  · exact obs.steps k",
                ),
                theorem(
                    f"{stem}_registered",
                    f"∀ (w : World) (d : Int), FitsAt {seen} d w → In "
                    f"(recovered {seen} {steps}) d (foyer w d)",
                    f"by\n  intro w d fit\n  apply transported {seen} w d fit {steps}\n"
                    "  · intro k; cases k <;> decide\n  · intro k; cases k <;> decide",
                ),
            ]
        )
        references = []
        for letter in OPTIONS:
            name = option_name(stem, letter)
            lemma = "takeLeft" if letter in answer else "excludeLeft"
            result.append(
                theorem(
                    name,
                    f"{domain} {seen} d w → {proposition('w', 'd', letter, answer)}",
                    f"fun w d positive obs => {lemma} {seen} w d {steps} .{letter.lower()} "
                    f"positive obs ({stem}_registered w d obs) (by decide)",
                )
            )
            references.append(f"{name} w d positive obs")
        result.append(
            theorem(
                f"{stem}_source",
                f"{domain} {seen} d w → {aggregate('w', 'd', answer)}",
                f"fun w d positive obs => {tuple_lean(*references)}",
            )
        )
    return result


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

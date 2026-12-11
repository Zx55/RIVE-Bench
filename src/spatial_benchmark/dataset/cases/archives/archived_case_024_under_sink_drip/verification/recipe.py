"""Lift source-grade and receiver bands into the checked landing model."""

from pathlib import Path

from spatial_benchmark.dataset.artifacts import read_json, sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.archives.archived_case_024_under_sink_drip.layout import (
    CONTROL,
    OPTIONS,
    PRIMARY,
    QUERY,
    SOURCE,
    geometry,
    population,
)
from spatial_benchmark.dataset.packets.originals import original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe

MOUTHS = ("green", "blue", "terracotta", "cream")
CORRECT = {"base": "A", "twin": "B", "width": "D", "tubs": "B"}
LANDMARKS = {
    1: ("left_edge", "right_edge", "level_front_rail"),
    3: ("near_edge", "far_edge", "level_side_rail", "front_knob"),
    4: ("front_knob", "plate_upper_right_post", "plate_lower_left_post"),
}


def labels(_world: Record) -> dict[str, str]:
    return {key: CORRECT[key] for key in ("base", "twin")}


def check_geometry(layout: Record, world: Record) -> list[str]:
    if (
        world["authored_layout"] != geometry()
        or layout != geometry()
        or world["stage"] != "dressed"
    ):
        raise ValueError("The checked candidate needs the finished metric cabinet.")
    rows = {(r["variant"], r["view"]): r for r in world["captures"]}
    expected = {("base", n) for n in (*PRIMARY, *CONTROL)} | {
        ("twin", n) for n in PRIMARY
    }
    if set(rows) != expected or len(rows) != len(world["captures"]):
        raise ValueError("The world receipt is missing a capture or control.")

    for (variant, index), row in rows.items():
        role, state = index % 10, population(variant, index)
        evidence = row["findings"]
        if (
            evidence["role"] != role
            or evidence["world"] != state
            or evidence["camera_type"] != "ORTHO"
            or evidence["device"] != "CPU"
        ):
            raise ValueError(
                f"Wrong capture role, camera, or control state at {variant}/{index}."
            )
        baseline = rows["base", role]["camera"]["matrix_world"]
        if row["camera"]["matrix_world"] != baseline:
            raise ValueError(f"Moved camera at {variant}/{index}.")
        if (
            role in (3, 4)
            and evidence["witnesses"]["front_knob"]
            != "Registration handles and cabinet stiles"
        ):
            raise ValueError(
                "The shared orange cabinet knob is occluded in a bound view."
            )
        if role == 4 and any(
            evidence["witnesses"][f"{name}_mouth_center"] is not None for name in MOUTHS
        ):
            raise ValueError(
                "The receiver view has an obstruction over an open tub center."
            )

    return [
        "Front and right-side camera axes recover disjoint signed grades against level cabinet rails.",
        "The right-side and receiver views show the same round orange front rail knob and the darker rear orientation.",
        "The receiver camera is below the lowest drip-plate structure and sees all four unobstructed mouths and supports.",
        "The drip exits at the plate side clear of the support posts at the fore and aft boundaries. The front fascia and side stiffeners terminate outside the vertical release ray.",
    ]


def grade_from_marks(mark: Record, line: tuple[str, str]) -> float:
    left, right = (mark[key] for key in line)
    return 1000.0 * (right[1] - left[1]) / (right[0] - left[0])


def source(root: Path, _layout: Record, world: Record) -> Record:
    path = root / "observations.json"
    evidence = read_json(path)
    if evidence["inputs_sha256"] != sha((root / "inputs.json").read_bytes()):
        raise ValueError("The source observations have the wrong selection digest.")

    by_capture = {(c["variant"], c["view"]): c for c in world["captures"]}
    for variant, rows in original_images(root).items():
        if tuple(r["view"] for r in rows) != SOURCE:
            raise ValueError(
                "Expected front grade, side grade, and receiver originals."
            )
        state = evidence["variants"][variant]
        for row in rows:
            role = row["view"]
            annotated = state["views"][str(role)]
            recorded = by_capture[variant, role]
            if (
                row["sha256"] != recorded["sha256"]
                or annotated["sha256"] != row["sha256"]
            ):
                raise ValueError("A marked original differs from its verified capture.")
            for key in LANDMARKS[role]:
                pixel = annotated["pixels"][key]
                projected = recorded["findings"]["marks"][key]
                if max(abs(a - b) for a, b in zip(pixel, projected, strict=True)) > 25:
                    raise ValueError(
                        f"Show the location of the measured {key} in {variant}/{role}."
                    )

        width = grade_from_marks(
            state["views"]["1"]["pixels"], ("left_edge", "right_edge")
        )
        fore = -grade_from_marks(
            state["views"]["3"]["pixels"], ("near_edge", "far_edge")
        )
        for grade, key in ((width, "xRise"), (fore, "yRise")):
            lo, hi = state["bands"][key]
            if not lo <= abs(grade) <= hi:
                raise ValueError(
                    f"The {key} band does not cover the marked image grade."
                )
        if state["east"] != (width > 0) or state["front"] != (fore > 0):
            raise ValueError(
                "The marked grade signs disagree with the cabinet orientation."
            )
    return evidence


def term(items: list[object]) -> str:
    return "⟨" + ", ".join(map(str, items)) + "⟩"


def yn(value: bool) -> str:
    return "true" if value else "false"


def match_int(symbol: str, dtype: str, values: list[str]) -> str:
    branches = [f"  | {i} => {value}" for i, value in enumerate(values)]
    return "\n".join(
        [f"def {symbol} (i : Fin 4) : {dtype} :=", "  match i with", *branches]
    )


def portrait(layout: Record, variant: str) -> str:
    plate = layout["plate"]
    gx, gy = plate["grade"]
    w, d = (round(max(plate[k]) * 1000) for k in ("x", "y"))
    return term(
        [
            yn((gx < 0) != (variant == "width")),
            yn((gy > 0) != (variant == "twin")),
            w,
            d,
            round(abs(gx) * 1000),
            round(abs(gy) * 1000),
        ]
    )


def rectangle(tub: Record) -> str:
    x, y = tub["center"]
    w, d = tub["opening"]
    span = [abs(x) - w / 2, abs(x) + w / 2, abs(y) - d / 2, abs(y) + d / 2]
    return term([yn(x > 0), yn(y < 0), *(round(t * 1000) for t in span)])


def truth(layout: Record, state: str) -> list[str]:
    tag = f"drip_{state}"
    assignment = ("blue", "green", "terracotta", "cream") if state == "tubs" else MOUTHS
    return [
        match_int(
            f"{tag}_mouths",
            "DripPlate.Opening",
            [rectangle(layout["tubs"][name]) for name in assignment],
        ),
        f"def {tag}_world : World := ⟨{portrait(layout, state)}, {tag}_mouths⟩",
    ]


def proofs(layout: Record, answers: dict[str, str], _source: Record) -> list[str]:
    if answers != labels({}):
        raise ValueError("The archived labels do not match the physical controls.")
    result = ["open DripPlate"]
    for state, letter in CORRECT.items():
        tag = f"drip_{state}"
        result += truth(layout, state)
        winner = list(OPTIONS).index(letter)
        result.append(theorem(f"{tag}_gt", f"answer {tag}_world {winner}"))
        for i, key in enumerate(OPTIONS):
            neg = "" if i == winner else "¬ "
            result.append(
                theorem(f"{tag}_exact_{key.lower()}", f"{neg}answer {tag}_world {i}")
            )

    result += [
        theorem(
            "drip_control_depth_retains_width",
            "drip_base_world.grade.east = drip_twin_world.grade.east ∧ "
            "drip_base_world.grade.xRise = drip_twin_world.grade.xRise ∧ "
            "drip_base_world.grade.front ≠ drip_twin_world.grade.front",
        ),
        theorem(
            "drip_control_width_retains_depth",
            "drip_base_world.grade.front = drip_width_world.grade.front ∧ "
            "drip_base_world.grade.yRise = drip_width_world.grade.yRise ∧ "
            "drip_base_world.grade.east ≠ drip_width_world.grade.east",
        ),
        theorem(
            "drip_static_clearance",
            "(132 : Int) < 215 ∧ (350 : Int) < 376 ∧ (132 : Int) < 248 ∧ "
            "(250 : Int) < 310 ∧ (255 : Int) < 410",
        ),
    ]
    return result


def source_mouth(mark: Record) -> str:
    return term(
        [
            yn(mark["east"]),
            yn(mark["front"]),
            *(term(mark[k]) for k in ("xLo", "xHi", "yLo", "yHi")),
        ]
    )


def option_proofs(
    options: Record, answers: dict[str, str], source_marks: Record
) -> list[str]:
    if options != OPTIONS:
        raise ValueError(
            "The four color statements must refer to the witnessed mouths."
        )
    result = []
    for state, letter in answers.items():
        tag = f"drip_{state}"
        data = source_marks["variants"][state]
        bands = data["bands"]
        grade = term(
            [
                yn(data["east"]),
                yn(data["front"]),
                *(term(bands[k]) for k in ("width", "depth", "xRise", "yRise")),
            ]
        )
        result += [
            match_int(
                f"{tag}_seen_mouths",
                "SourceMouth",
                [source_mouth(data["mouths"][name]) for name in MOUTHS],
            ),
            f"def {tag}_evidence : Evidence := ⟨{grade}, {tag}_seen_mouths⟩",
            theorem(f"{tag}_compatible", f"Admits {tag}_evidence {tag}_world"),
        ]
        args = f"∀ (w : World), Admits {tag}_evidence w → "
        correct = list(options).index(letter)
        cert = f"StableLanding {tag}_evidence.grade ({tag}_evidence.mouths {correct})"
        result += [
            theorem(f"{tag}_stable_margin", cert),
            theorem(
                f"{tag}_source",
                args + f"answer w {correct}",
                f"by intro w seen; exact stableSource seen.1 (seen.2 {correct}) {tag}_stable_margin",
            ),
        ]
        for i, key in enumerate(options):
            nm = option_name(tag, key)
            if i == correct:
                result.append(theorem(nm, args + f"answer w {i}", f"{tag}_source"))
            else:
                reject = f"{tag}_wrong_quadrant_{key.lower()}"
                result += [
                    theorem(
                        reject,
                        f"OtherQuadrant {tag}_evidence.grade ({tag}_evidence.mouths {i})",
                    ),
                    theorem(
                        nm,
                        args + f"¬ answer w {i}",
                        f"by intro w seen; exact rejectedSource seen.1 (seen.2 {i}) {reject}",
                    ),
                ]
    return result


RECIPE = Recipe(
    QUERY,
    "drip",
    source,
    proofs,
    check_geometry,
    labels,
    option_proofs=option_proofs,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
)

"""Verify the width transfer and the maximum count on each side of the live divider."""

from pathlib import Path

from spatial_benchmark.dataset.artifacts import read_json, sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.packets.originals import original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe

from ..layout import (
    CONTROLS,
    OPTIONS,
    PUBLIC,
    QUERY,
    SOURCE,
    geometry,
    pattern,
    population,
)

VERDICTS = {"base": "B", "twin": "D", "wide_carton": "A", "swap_studs": "D"}
BANDS = {
    "span": [2150, 2170],
    "divider": [38, 42],
    "offset_left": [892, 924],
    "center_left": [1048, 1072],
    "carton": [324, 342],
}


def labels(_world: Record) -> dict[str, str]:
    return {v: VERDICTS[v] for v in ("base", "twin")}


def expected_group(role: int) -> dict[str, str]:
    frame = "queried shelf sides and roof"
    if role == 1:
        return {
            "left_edge": frame,
            "right_edge": frame,
            "shelf_bottom": frame,
            "carton_left": "Sample carton",
            "carton_right": "Sample carton",
        }
    if role == 4:
        return {"left_edge": frame, "right_edge": frame} | {
            f"{rail}_{head}": f"queried {rail} roof studs"
            for rail in ("offset", "center")
            for head in ("front", "rear")
        }
    cabinet = "queried" if role == 2 else "neighbor"
    return {
        "fixed_plate": f"{cabinet} live divider and flange",
        "front_stud": f"{cabinet} engaged stud pair",
        "rear_washer": f"{cabinet} engaged stud pair",
    }


def dimensions(layout: Record, state: Record) -> list[int]:
    left, right = layout["side_faces"]
    half = layout["divider_thickness"] / 2
    return [
        round(1000 * x)
        for x in (
            right - left,
            2 * half,
            layout["rails"]["offset"]["x"] - half - left,
            layout["rails"]["center"]["x"] - half - left,
            state["carton_width"],
        )
    ]


def check_geometry(layout: Record, world: Record) -> list[str]:
    if (
        layout != geometry()
        or world["authored_layout"] != layout
        or world["stage"] != "dressed"
    ):
        raise ValueError("The photographed shelf has the wrong frame or divider.")
    captures = {(r["variant"], r["view"]): r for r in world["captures"]}
    expected = {("base", n) for n in (*PUBLIC, *CONTROLS)} | {
        ("twin", n) for n in PUBLIC
    }
    if set(captures) != expected or len(captures) != len(world["captures"]):
        raise ValueError("The source and physical omission roles are incomplete.")
    for (variant, index), row in captures.items():
        role = index % 10
        kind = population(variant, index)
        state = layout["worlds"][kind]
        f = row["findings"]
        span, t, off, central, w = dimensions(layout, state)
        left = off if state["installed"] == "offset" else central
        if (
            f["case_world"] != kind
            or f["device"] != "CPU"
            or f["role"] != role
            or f["carton_width_mm"] != w
            or f["opening_widths_mm"] != [left, span - t - left]
            or f["flange_style"] != pattern(state["installed"], state)
            or f["rail_styles"] != {n: pattern(n, state) for n in layout["rails"]}
            or f["visible_mesh"] != expected_group(role)
        ):
            raise ValueError(
                f"Live flange geometry or known scale changed at {variant}/{index}."
            )
    if (
        layout["display_carton"]["depth"] >= layout["shelf_depth"]
        or layout["display_carton"]["height"]
        >= layout["underside_z"] - layout["floor_z"]
    ):
        raise ValueError(
            "The cartons must clear the vertical and front-to-back shelf limits."
        )
    return [
        "Evaluated camera rays see the two inside opening edges, two forward carton edges, a free shelf bottom, and both stud headers.",
        "The low view links the visible flange and its two engaged studs by contact at the underside of the same top shelf.",
        "Only the vertical divider separates the level shelf. The sample depth and height clear the corresponding full bounds.",
        "Aligned cartons in a single row occupy disjoint intervals. Floor division gives a realizable count and an upper bound on each independently measured side.",
    ]


def normalized(px: Record, key: str) -> float:
    return (
        2160
        * (px[key][0] - px["left_edge"][0])
        / (px["right_edge"][0] - px["left_edge"][0])
    )


def source(root: Path, layout: Record, world: Record) -> Record:
    evidence = read_json(root / "observations.json")
    if (
        evidence["inputs_sha256"] != sha((root / "inputs.json").read_bytes())
        or evidence["bands_mm"] != BANDS
    ):
        raise ValueError("The width intervals refer to another set of source photos.")
    record = {(row["variant"], row["view"]): row for row in world["captures"]}
    for variant, rows in original_images(root).items():
        if tuple(r["view"] for r in rows) != SOURCE:
            raise ValueError("Both hardware roles and the sample frontage are needed.")
        seen = evidence["variants"][variant]
        for row in rows:
            n = row["view"]
            capture = record[variant, n]
            source_note = seen["views"][str(n)]
            annotations = source_note["pixels"]
            if (
                row["sha256"] != source_note["sha256"]
                or row["sha256"] != capture["sha256"]
            ):
                raise ValueError("A width witness is bound to a different photograph.")
            checked = capture["findings"]["pixels"]
            if set(annotations) != set(checked):
                raise ValueError(
                    "The source measurement omitted at least one landmark."
                )
            for key, p in checked.items():
                if (
                    max(abs(a - b) for a, b in zip(p, annotations[key], strict=True))
                    > 3
                ):
                    raise ValueError(f"Recheck {variant}/{n} at {key}.")
        a = seen["views"]["1"]["pixels"]
        c = seen["views"]["4"]["pixels"]
        specimen = normalized(a, "carton_right") - normalized(a, "carton_left") + 6
        f = 1000 * (layout["stud_offset"] + layout["divider_thickness"] / 2)
        offsets = {
            rail: normalized(c, f"{rail}_front") - f for rail in ("offset", "center")
        }
        for key, value in {
            "carton": specimen,
            "offset_left": offsets["offset"],
            "center_left": offsets["center"],
        }.items():
            lo, hi = BANDS[key]
            if not lo <= value <= hi:
                raise ValueError(
                    f"The two-scale registration misses the interval at {key}."
                )
        if (
            seen["face_pattern"] != record[variant, 2]["findings"]["flange_style"]
            or seen["map_patterns"] != record[variant, 4]["findings"]["rail_styles"]
        ):
            raise ValueError("The engaged and fixed fasteners are mismatched.")
    return evidence


def term(items: list[object]) -> str:
    return "⟨" + ", ".join(map(str, items)) + "⟩"


def flag(code: bool) -> str:
    return str(code).lower()


def proofs(layout: Record, answers: dict[str, str], _obs: Record) -> list[str]:
    if answers != labels({}):
        raise ValueError("The shelf capacity label is wrong.")
    out = ["open Stockroom"]
    for key, answer in VERDICTS.items():
        mode = layout["worlds"][population(key, 1) if key in ("base", "twin") else key]
        state = term(
            [
                flag(mode["installed"] == "offset"),
                flag(pattern("offset", mode) == "square"),
                flag(pattern("center", mode) == "square"),
                *dimensions(layout, mode),
            ]
        )
        tag = f"stockroom_{key}"
        out.append(f"def {tag} : Shelf := {state}")
        i = list(OPTIONS).index(answer)
        for j, k in enumerate(OPTIONS):
            prop = f"CountIs {tag} {j}"
            out.append(
                theorem(
                    f"{tag}_exact_{k.lower()}",
                    prop if i == j else "¬ " + prop,
                    "by unfold CountIs; decide",
                )
            )
        out.extend(
            [
                theorem(
                    f"{tag}_gt", f"CountIs {tag} {i}", f"{tag}_exact_{answer.lower()}"
                ),
                theorem(
                    f"{tag}_fits",
                    f"FitsRow {tag} (leftWidth {tag} / {tag}.carton) (rightWidth {tag} / {tag}.carton)",
                    f"fullRow {tag}",
                ),
                theorem(
                    f"{tag}_max",
                    f"∀ a b : Nat, FitsRow {tag} a b → a+b ≤ capacity {tag}",
                    "by intro a b h; exact noLargerRow (by decide) h",
                ),
            ]
        )
    out.extend(
        [
            theorem(
                "stockroom_undivided_guess",
                "stockroom_base.span / stockroom_base.carton = 6",
            ),
            theorem("stockroom_center_guess", "capacity stockroom_twin = 6"),
        ]
    )
    return out


def option_proofs(
    options: Record, answers: dict[str, str], evidence: Record
) -> list[str]:
    if options != OPTIONS:
        raise ValueError("Bind each ordinal option to the correct count.")
    result = []
    for variant, winner in answers.items():
        tag = f"stockroom_{variant}"
        square = evidence["variants"][variant]["face_pattern"] == "square"
        premise = flag(square)
        law = "offsetFive" if square else "centerSix"
        result.extend(
            [
                theorem(
                    f"{tag}_compatible",
                    f"Seen {premise} {tag}",
                    "by unfold Seen; decide",
                ),
                theorem(
                    f"{tag}_source",
                    f"∀ w : Shelf, Seen {premise} w → CountIs w {list(options).index(winner)}",
                    f"by intro w h; simpa [CountIs,AnswerQty] using {law} h",
                ),
            ]
        )
        for n, key in enumerate(options):
            condition = f"∀ w : Shelf, Seen {premise} w → "
            check = f"CountIs w {n}"
            if key == winner:
                proof = f"{tag}_source"
            else:
                check = "¬ " + check
                proof = f"by intro w h bad; simp [CountIs,AnswerQty,{law} h] at bad"
            result.append(theorem(option_name(tag, key), condition + check, proof))
    return result


RECIPE = Recipe(
    QUERY,
    "stockroom",
    source,
    proofs,
    check_geometry,
    labels,
    option_proofs=option_proofs,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
)

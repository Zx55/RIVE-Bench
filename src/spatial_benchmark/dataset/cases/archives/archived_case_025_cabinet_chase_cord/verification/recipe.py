"""Check calibrated recess and height intervals against the selected cord."""

import math
from pathlib import Path

from spatial_benchmark.dataset.artifacts import read_json, sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.archives.archived_case_025_cabinet_chase_cord.layout import (
    CONTROLS,
    OPTIONS,
    PUBLIC,
    QUERY,
    SOURCE,
    geometry,
    state,
)
from spatial_benchmark.dataset.packets.originals import original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe

CONTROLS_ANSWERS = {"base": "B", "twin": "A", "shallow_rear": "D", "short_span": "A"}
LANDMARKS = {
    1: ("recess_zero", "depth_end", "eye_center", "height_pointer"),
    3: ("outer_zero", "outer_end"),
    5: ("recess_zero", "depth_end", "eye_center", "height_pointer"),
}


def labels(_world: Record) -> dict[str, str]:
    return {v: CONTROLS_ANSWERS[v] for v in ("base", "twin")}


def measures(layout: Record, name: str) -> list[int]:
    r = layout["true_recesses"]
    o = layout["controls"]
    f = o["deep_front"] if name == "twin" else r["front"]
    b = o["shallow_rear"] if name == "shallow_rear" else r["rear"]
    d = o["short_span"] if name == "short_span" else layout["outer_span"]
    heights = layout["eye_heights"]
    return [round(v * 1000) for v in (d, f, b, heights["front"], heights["rear"])]


def check_geometry(layout: Record, world: Record) -> list[str]:
    if (
        layout != geometry()
        or world["authored_layout"] != layout
        or world["stage"] != "dressed"
    ):
        raise ValueError("The capture receipt has the wrong cubby and span geometry.")
    rows = {(r["variant"], r["view"]): r for r in world["captures"]}
    expected = {("base", n) for n in (*PUBLIC, *CONTROLS)} | {
        ("twin", n) for n in PUBLIC
    }
    if set(rows) != expected or len(rows) != len(world["captures"]):
        raise ValueError("The candidate pool lacks a required view or control.")
    for (variant, number), row in rows.items():
        capture = row["findings"]
        kind = state(variant, number)
        proof_kind = "twin" if kind == "deep_front" else kind
        outer, front, rear, low, high = measures(layout, proof_kind)
        chord = math.hypot(outer - front - rear, high - low) / 1000
        if (
            capture["device"] != "CPU"
            or capture["world"] != kind
            or capture["role"] != number % 10
            or capture["cord_ray_clear"] is not True
            or abs(capture["chord_metres"] - chord) > 0.000002
        ):
            raise ValueError(
                f"The evaluated Blender ray changed at {variant}/{number}."
            )
    return [
        "The eyelets share a transverse vertical plane in the measured open chase.",
        "An evaluated mesh ray between the actual eyelet centers is clear in all four geometry states and all camera receipts.",
        "The depth tapes are parallel to the centerline of the chase and use the same scale as the exterior measurement. Vertical tape pointers sit at the two eyelet heights.",
        "The frame baffles leave a centered slot for the cord while hiding other-room scale observations from each oblique camera.",
    ]


def source(root: Path, _layout: Record, world: Record) -> Record:
    source_path = root / "observations.json"
    evidence = read_json(source_path)
    if evidence["inputs_sha256"] != sha((root / "inputs.json").read_bytes()):
        raise ValueError("The marked scales refer to another selection.")
    row_by_key = {(c["variant"], c["view"]): c for c in world["captures"]}
    for name, rows in original_images(root).items():
        if tuple(row["view"] for row in rows) != SOURCE:
            raise ValueError("The declared original source roles are missing.")
        state = evidence["variants"][name]
        for row in rows:
            view = row["view"]
            annotation = state["views"][str(view)]
            render = row_by_key[name, view]
            if (
                annotation["sha256"] != row["sha256"]
                or render["sha256"] != row["sha256"]
            ):
                raise ValueError("A source scale mark lost its RGB binding.")
            for key in LANDMARKS[view]:
                image_px = annotation["pixels"][key]
                measured = render["findings"]["marks"][key]
                if (
                    max(abs(a - b) for a, b in zip(image_px, measured, strict=True))
                    > 34
                ):
                    raise ValueError(
                        f"Check the {key} mark on {name}/{view}: {measured!r}"
                    )
    return evidence


def term(items: list[object]) -> str:
    return "⟨" + ", ".join(map(str, items)) + "⟩"


def proofs(layout: Record, answers: dict[str, str], _e: Record) -> list[str]:
    if answers != labels({}):
        raise ValueError("The archived outcome disagrees with the exact layout.")
    function = [
        "def chase_lengths (i : Fin 4) : Int :=",
        "  match i with",
        *(
            f"  | {n} => {round(length * 1000)}"
            for n, length in enumerate(layout["cord_lengths"].values())
        ),
    ]
    result = ["open ChaseCord", "\n".join(function)]
    for name, answer in CONTROLS_ANSWERS.items():
        symbol = f"chase_{name}"
        i = list(OPTIONS).index(answer)
        result += [
            f"def {symbol}_world : Measures := {term(measures(layout, name))}",
            theorem(f"{symbol}_gt", f"Shortest {symbol}_world chase_lengths {i}"),
            theorem(
                f"{symbol}_open_spans",
                f"0 < span {symbol}_world ∧ 0 < rise {symbol}_world",
            ),
        ]
        for j, key in enumerate(OPTIONS):
            negate = "" if i == j else "¬ "
            result.append(
                theorem(
                    f"{symbol}_exact_{key.lower()}",
                    f"{negate}Shortest {symbol}_world chase_lengths {j}",
                )
            )
    return result


def option_proofs(options: Record, answers: dict[str, str], obs: Record) -> list[str]:
    if options != OPTIONS:
        raise ValueError("Bind the four options to their measured lengths.")
    result = []
    for name, key in answers.items():
        tag = f"chase_{name}"
        bounds = obs["variants"][name]["bands"]
        intervals = term(
            [term(bounds[k]) for k in ("outer", "front", "rear", "low", "high")]
        )
        chosen = list(options).index(key)
        quantifier = f"∀ (w : Measures), Admits {tag}_source_band w → "
        result += [
            f"def {tag}_source_band : Source := {intervals}",
            theorem(f"{tag}_compatible", f"Admits {tag}_source_band {tag}_world"),
            theorem(f"{tag}_valid", f"Valid {tag}_source_band"),
            theorem(
                f"{tag}_fits", f"EnoughEvery {tag}_source_band (chase_lengths {chosen})"
            ),
            theorem(
                f"{tag}_shorter_fails",
                f"∀ j, chase_lengths j < chase_lengths {chosen} → TooShortEvery {tag}_source_band (chase_lengths j)",
            ),
            theorem(
                f"{tag}_source",
                quantifier + f"Shortest w chase_lengths {chosen}",
                f"by intro w seen; exact sourceShortest {tag}_valid seen {tag}_fits {tag}_shorter_fails",
            ),
        ]
        for j, letter in enumerate(options):
            target = f"Shortest w chase_lengths {j}"
            if j == chosen:
                proof = f"{tag}_source"
            else:
                target = "¬ " + target
                proof = f"by intro w seen; exact differentShortest ({tag}_source w seen) (by decide)"
            result.append(theorem(option_name(tag, letter), quantifier + target, proof))
    return result


RECIPE = Recipe(
    QUERY,
    "chase",
    source,
    proofs,
    check_geometry,
    labels,
    option_proofs=option_proofs,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
)

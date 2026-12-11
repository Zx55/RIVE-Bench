"""Bind visible contour order and strip angles to exact and source Lean verdicts."""

from itertools import product
from math import atan2, ceil, degrees, floor, hypot
from pathlib import Path

from PIL import Image

from spatial_benchmark.dataset.artifacts import read_json
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_015_scenery_rack.case import CASE
from spatial_benchmark.dataset.cases.case_015_scenery_rack.layout import (
    LETTERS,
    STATES,
    answer,
    capture_state,
    directions,
)
from spatial_benchmark.dataset.packets.originals import VARIANTS, original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe

Pixel = tuple[float, float]


def check_geometry(geometry: Record, world: Record) -> list[str]:
    if geometry != CASE.layout() or world["authored_layout"] != geometry:
        raise ValueError("The renderer receipt and scenery rack layout disagree.")
    if not world["direct_geometry_without_secondary_rays"]:
        raise ValueError(
            "The moving parts must have disabled secondary ray visibility."
        )
    if world["answers"] != {
        v: {state: answer(v, state) for state in states} for v, states in STATES.items()
    }:
        raise ValueError("The archived direction answers differ from the geometry.")
    rows = {
        (r["variant"], r["view"]): r["findings"] for r in world["captures_inspected"]
    }
    if len(rows) != len(world["captures_inspected"]) or set(rows) != set(
        product(VARIANTS, range(1, 10))
    ):
        raise ValueError("The contour camera and omission receipts are incomplete.")
    for (variant, view), record in rows.items():
        state, original, slots = capture_state(variant, view)
        if (
            record["state"] != state
            or record["original_view"] != original
            or record["slots"] != list(slots)
        ):
            raise ValueError("A capture differs from its intended fixed-camera state.")
        pitch = geometry["track_pitch"]
        centers = record["socket_centers_mm"]
        if (
            centers["blue"][0] - centers["red"][0] != 2 * pitch
            or centers["blue"][1] - centers["red"][1] != (slots[2] - slots[0]) * pitch
        ):
            raise ValueError("The evaluated sockets differ from the exact socket line.")
        if original == 3:
            if record["all_flat_margin_px"] <= 15:
                raise ValueError("The overhead camera exposes a flat.")
        elif (
            record["ray_hits"] != [record["near"], record["far"]]
            or record["omitted_flat_margin_px"] <= 17
            or record["track_margin_px"] <= 5
            or record["hanger_margin_px"] <= 60
        ):
            raise ValueError("A contour camera fails its visibility checks.")
    return [
        "evaluated socket centers and contiguous occupied-track assignments",
        "evaluated mesh hits on both sides of the relevant contour terminations",
        "fixed full-slab frustum exclusions and guarded runner footprints",
        "no cast shadows or interreflection from the moving cue geometry",
    ]


def measured(mark: list[float], radius: float, size: tuple[int, int]) -> Pixel:
    if len(mark) != 2 or not all(
        radius < v < n - radius for v, n in zip(mark, size, strict=True)
    ):
        raise ValueError(f"Out-of-frame RGB annotation: {mark}.")
    return tuple(mark)


def segment(row: Record, key: str, size: tuple[int, int]) -> tuple[Pixel, Pixel]:
    radius = row["radius_px"]
    if not 0 < radius <= 5:
        raise ValueError(
            "A source neighborhood requires at most five pixels of tolerance."
        )
    a, b = (measured(point, radius, size) for point in row[key])
    if hypot(b[0] - a[0], b[1] - a[1]) < 75:
        raise ValueError("An annotated edge is too short.")
    return a, b


def terminated(row: Record, size: tuple[int, int]) -> None:
    a, b = segment(row, "bar", size)
    c, tip = segment(row, "stem", size)
    run = (b[0] - a[0], b[1] - a[1])
    delta = (tip[0] - a[0], tip[1] - a[1])
    approach = (tip[0] - c[0], tip[1] - c[1])
    length = hypot(*run)
    along = (run[0] * delta[0] + run[1] * delta[1]) / length
    to_bar = abs(run[0] * delta[1] - run[1] * delta[0]) / length
    crossing = (
        abs(run[0] * approach[1] - run[1] * approach[0]) / length / hypot(*approach)
    )
    if not 30 < along < length - 30 or to_bar > row["radius_px"] or crossing <= 0.94:
        raise ValueError(
            "The marked stem does not meet the interior of the foreground edge."
        )


def heading(points: tuple[Pixel, Pixel], radius: float) -> tuple[float, float]:
    (a, b) = sorted(points)
    dx, dy = b[0] - a[0], a[1] - b[1]
    if dx <= 2 * radius:
        raise ValueError("The measured line must have a positive horizontal component.")
    values = [
        degrees(atan2(dy + v, dx + u))
        for u, v in product((-2 * radius, 2 * radius), repeat=2)
    ]
    return min(values), max(values)


def floor_directions(row: Record, size: tuple[int, int]) -> dict[str, list[int]]:
    rad = row["radius_px"]
    toe = heading(segment(row, "toe_board", size), rad)
    rail = heading(segment(row, "runner_lip", size), rad)
    if max(toe[0], rail[0]) > min(toe[1], rail[1]):
        raise ValueError("The toe-board and runner directions disagree in plan.")
    tails = [measured(p, rad, size) for p in row["track_end_centers"]]
    gaps = [p[1] - q[1] for q, p in zip(tails, tails[1:])]
    if (
        len(tails) != 5
        or min(gaps) < 75
        or max(gaps) - min(gaps) > 2 * rad
        or max(p[0] for p in tails) - min(p[0] for p in tails) > 2 * rad
        or set(row["strips"]) != set(LETTERS)
    ):
        raise ValueError(
            "The five equally spaced runner tails or strip marks are ambiguous."
        )
    result = {}
    for mark in LETTERS:
        stripe = {"axis": row["strips"][mark], "radius_px": rad}
        lo, hi = heading(segment(stripe, "axis", size), rad)
        # Keep an extra degree of allowance for the tape edge and camera roll.
        result[mark] = [floor(1000 * (lo - toe[1] - 1)), ceil(1000 * (hi - toe[0] + 1))]
    return result


def source(root: Path, geometry: Record, world: Record) -> Record:
    obs = read_json(root / "observations.json")
    if not obs["coordinate_model"].strip() or not obs["registration"].strip():
        raise ValueError("Missing image-frame or identity provenance.")
    captured = {(r["variant"], r["view"]): r for r in world["captures_inspected"]}
    results = {}
    for variant, frames in original_images(root).items():
        if [frame["view"] for frame in frames] != [1, 2, 3]:
            raise ValueError(
                "The ordered original packet is left, right, then overhead."
            )
        first_near = []
        for frame, row in zip(frames, obs["frames"][variant], strict=True):
            view = frame["view"]
            receipt = captured[(variant, view)]
            if (
                row["view"] != view
                or row["sha256"] != frame["sha256"]
                or receipt["sha256"] != frame["sha256"]
            ):
                raise ValueError(
                    "The source mark, original PNG, and render receipt hashes disagree."
                )
            with Image.open(root / frame["path"]) as rgb:
                size = rgb.size
            if list(size) != receipt["findings"]["image_size"]:
                raise ValueError(
                    "The marked original is not at its native raster size."
                )
            if view == 3:
                angles = floor_directions(row, size)
                continue

            if not row["support"].strip():
                raise ValueError(
                    "An occlusion read requires a visible feature description."
                )
            terminated(row, size)
            badge = measured(row["ochre_badge"], row["radius_px"], size)
            socket = measured(row["socket_center"], row["radius_px"], size)
            run = badge[0] - socket[0] if view == 1 else socket[0] - badge[0]
            if run < 70:
                raise ValueError(
                    "The left/right socket order is unclear relative to the common badge."
                )
            pair = ("red", "ochre") if view == 1 else ("ochre", "blue")
            if {row["near"], row["far"]} != set(pair) or [
                row["near"],
                row["far"],
            ] != receipt["findings"]["ray_hits"]:
                raise ValueError(
                    "The marked RGB overlap disagrees with the evaluated faces."
                )
            first_near.append(row["near"] == pair[0])

        if len(set(first_near)) != 1:
            raise ValueError(
                "The two T-junctions do not put ochre strictly between the socket flats."
            )
        axis = 45000 if first_near[0] else -45000
        winners = [
            p for p, (lo, hi) in angles.items() if axis - 9000 < lo and hi < axis + 9000
        ]
        if len(winners) != 1:
            raise ValueError("The interval observations do not settle a single strip.")
        results[variant] = {
            "front_to_back": first_near[0],
            "angles_mdeg": angles,
            "answer": winners[0],
        }
    return obs | {"direction_metrology": results}


def mapping(name: str, type_name: str, vals: dict[str, str]) -> str:
    arms = "\n".join(f"  | .{p.lower()} => {vals[p]}" for p in LETTERS)
    return f"def {name} : Mark → {type_name}\n{arms}"


def rack_term(slots: list[int]) -> str:
    return "⟨" + ", ".join(str(s) for s in [*slots, min(slots)]) + "⟩"


def proposition(t: str, world: str, p: str, true: bool) -> str:
    claim = f"{t} {world} .{p.lower()}"
    return claim if true else f"¬ ({claim})"


def exact_proofs(geometry: Record, answers: dict[str, str], seen: Record) -> list[str]:
    out = ["open Scenery"]
    for variant, states in geometry["track_states"].items():
        for state, slots in states.items():
            prefix = f"rack_{variant}" + ("" if state == "base" else f"_{state}")
            world = f"{prefix}_world"
            mark = answer(variant, state)
            if state == "base" and mark != answers[variant]:
                raise ValueError("The exact scene and archived answer disagree.")
            out += [
                mapping(
                    prefix + "_strips",
                    "Direction",
                    {
                        k: f"⟨{dx}, {dy}⟩"
                        for k, (dx, dy) in directions(variant, state).items()
                    },
                ),
                f"def {world} : ExactWorld := ⟨{rack_term(slots)}, {prefix}_strips⟩",
                theorem(f"{prefix}_valid", f"Valid {world}.rack"),
                theorem(f"{prefix}_parallel", f"Parallel {world} .{mark.lower()}"),
            ]
            if state in {"omit_1", "omit_2"}:
                retained = "Second" if state == "omit_1" else "First"
                out.append(
                    theorem(
                        f"{prefix}_retained_order",
                        f"{retained} {world}.rack {'true' if variant == 'base' else 'false'}",
                    )
                )
            claims, names = [], []
            for p in LETTERS:
                claim = proposition("ExactOption", world, p, p == mark)
                name = f"{prefix}_world_option_{p.lower()}"
                out.append(theorem(name, claim))
                claims.append(claim)
                names.append(name)
            label = "gt" if state == "base" else "control"
            out.append(
                theorem(
                    f"{prefix}_{label}",
                    " ∧ ".join(claims),
                    f"⟨{', '.join(names)}⟩",
                )
            )
    return out


def source_proofs(
    options: dict[str, str], answers: dict[str, str], seen: Record
) -> list[str]:
    if options != CASE.options:
        raise ValueError(
            "The four option texts must identify the four marked floor strips."
        )
    out = []
    for variant, mark in answers.items():
        source_record = seen["direction_metrology"][variant]
        if mark != source_record["answer"]:
            raise ValueError("The exact direction and source direction disagree.")
        prefix = f"rack_{variant}"
        band = f"{prefix}_seen"
        model = f"{prefix}_source_model"
        term = f".{mark.lower()}"
        angles = {
            k: str(round(1000 * degrees(atan2(dy, dx))))
            for k, (dx, dy) in directions(variant, "base").items()
        }
        out += [
            mapping(
                prefix + "_bands",
                "Interval",
                {
                    k: f"⟨{lo}, {hi}⟩"
                    for k, (lo, hi) in source_record["angles_mdeg"].items()
                },
            ),
            f"def {band} : Evidence := ⟨{str(source_record['front_to_back']).lower()}, {prefix}_bands⟩",
            mapping(prefix + "_source_angles", "Int", angles),
            f"def {model} : SourceWorld := ⟨{prefix}_world.rack, {prefix}_source_angles⟩",
            theorem(
                f"{prefix}_world_conforms",
                f"Admissible {band} {model}",
                "by\n  refine ⟨by decide, by decide, by decide, ?_⟩\n  intro p\n  cases p <;> unfold SpatialProofs.Interval.Contains <;> decide",
            ),
            theorem(
                f"{prefix}_source_has_witness",
                f"∃ w : SourceWorld, Admissible {band} w",
                f"⟨{model}, {prefix}_world_conforms⟩",
            ),
            theorem(f"{prefix}_close", f"Close {band} {term}"),
            theorem(
                f"{prefix}_far",
                f"∀ p, p ≠ {term} → Far {band} p",
                "by\n  intro p ne\n  cases p <;> first | contradiction | decide",
            ),
        ]
        claims, names = [], []
        for p in (mark, *(p for p in LETTERS if p != mark)):
            claim = proposition("SourceOption", "w", p, p == mark)
            name = option_name(prefix, p)
            proof = (
                f"clearWinner h {term} {prefix}_close {prefix}_far"
                if p == mark
                else f"reject ({option_name(prefix, mark)} w h) (by decide)"
            )
            out.append(
                f"theorem {name} (w : SourceWorld) (h : Admissible {band} w) : {claim} :=\n"
                f"  {proof}\n#print axioms {name}"
            )
            claims.append(claim)
            names.append(f"{name} w h")
        out.append(
            theorem(
                f"{prefix}_source",
                f"∀ w : SourceWorld, Admissible {band} w → " + " ∧ ".join(claims),
                "fun w h => ⟨" + ", ".join(names) + "⟩",
            )
        )
    return out


def labels(world: Record) -> dict[str, str]:
    return {variant: world["answers"][variant]["base"] for variant in VARIANTS}


RECIPE = Recipe(
    CASE.query,
    "rack",
    source,
    exact_proofs,
    check_geometry,
    labels,
    option_proofs=source_proofs,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
)

"""Check the motion interval and unique midpoint panel from observed chart bounds."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe

from ..layout import (
    COORDINATE_MARGIN,
    OPTIONS,
    PRIVATE,
    QUERY,
    STATES,
    geometry,
    role_for,
)
from .rgb import source

PREFIX = "railmid"
LETTERS = "ABCD"


def pack(parts: list[str]) -> str:
    return "⟨" + ", ".join(parts) + "⟩"


def ints(values: list[int]) -> str:
    return pack(list(map(str, values)))


def label(letter: str) -> str:
    return "." + letter.lower()


def stem(name: str) -> str:
    return PREFIX + "_" + name.replace("-", "_")


def floor(name: str, row: Record) -> str:
    return f"def {name} : Mark → Panel\n" + "\n".join(
        f"  | {label(letter)} => {ints(row['panel_mm'][letter])}" for letter in LETTERS
    )


def mark_distances(row: Record) -> list[int]:
    return [-v for v in (*row["first_mm"], *row["second_mm"])]


def check_geometry(layout: Record, native: Record) -> list[str]:
    if (
        layout != geometry()
        or native["authored_layout"] != layout
        or native["stage"] != "dressed"
    ):
        raise ValueError(
            "The crossing rails or four panels differ from the checked motion world."
        )
    photos = {(p["variant"], p["view"]): p for p in native["captures"]}
    expected = {(variant, role) for variant in STATES for role in (1, 2, 3, 4)} | {
        ("base", v) for v in PRIVATE
    }
    if set(photos) != expected or len(photos) != len(native["captures"]):
        raise ValueError("The timeline or control images are not complete.")
    for (variant, identifier), photo in photos.items():
        role, mode = role_for(variant, identifier)
        view_type = "ORTHO" if role < 4 else "PERSP"
        if (photo["role"], photo["state"], photo["device"], photo["camera_type"]) != (
            role,
            mode,
            "CPU",
            view_type,
        ):
            raise ValueError(
                "A temporal or floor frame uses a different camera or scene state."
            )
        if role < 4 and any(
            not p["in_frame"] or p["object"] != "Two unequal paving inlays"
            for p in photo["inlays"]
        ):
            raise ValueError("The paired paving inlays do not share a visible frame.")
        if role in (1, 2):
            for ray, tag in zip(
                photo["centers"],
                ("Low red carrier", "Raised blue carrier"),
                strict=True,
            ):
                if not ray["in_frame"] or not (ray["object"] or "").startswith(tag):
                    raise ValueError(
                        "One center mark is hidden or binds to the wrong carrier."
                    )
        if role == 3:
            if photo["rail_height_mm"] != [135, 900] or not (
                photo["closest_panel_probe"]["object"] or ""
            ).startswith("Colored paving panels"):
                raise ValueError(
                    "The high rail or closest midpoint is outside the checked scene geometry."
                )
            for panel in photo["panels"].values():
                ray = panel["color_probe"]
                if not ray["in_frame"] or not (ray["object"] or "").startswith(
                    "Colored paving panels"
                ):
                    raise ValueError(
                        "A surveyed panel color is hidden or outside its scene."
                    )
    return [
        "The painted carrier-center discs and two asymmetric inlays are registered in the equal-camera time pair. The carrier axles ride physically separate rails at heights of 135 mm and 900 mm.",
        "The paving grid provides one meter scale in all three core views, and the four colored footprints are surveyed from the same rail crossing.",
        "The plan separation minimum follows from the perpendicular residual at its rational time. The source proof keeps it after both photos and before either conservative rail stop under 20 mm of mark variation.",
        "The candidate midpoint lies in the full panel rectangle for up to 12 mm of independent panel edge variation.",
    ]


def labels(native: Record) -> dict[str, str]:
    return {
        key: row["answer"] for key, row in native["authored_layout"]["states"].items()
    }


def world_proofs(layout: Record, answers: dict[str, str], _source: Record) -> list[str]:
    proof = ["open CrossingRail"]
    for name, row in (layout["states"] | layout["controls"]).items():
        tag = stem(name)
        motion, floor_name, world = (
            tag + "_" + s for s in ("motion", "floor", "world")
        )
        proof.append(f"def {motion} : Motion := {ints(mark_distances(row))}")
        proof.append(floor(floor_name, row))
        proof.append(f"def {world} : World := ⟨{motion}, {floor_name}⟩")
        t, d = row["closest_seconds"]
        proof.append(
            theorem(f"{tag}_ratio", f"timeNum {motion} * {d} = {t} * timeDen {motion}")
        )
        proof.append(
            theorem(
                tag + "_global",
                f"∀ offset scale : Int, sq (scale * nearestX {motion}) + sq (scale * nearestY {motion}) ≤ "
                f"sq (scale * nearestX {motion} + offset * speedX {motion}) + "
                f"sq (scale * nearestY {motion} + offset * speedY {motion})",
                f"closestAtRatio {motion}",
            )
        )
        if name in answers and answers[name] != row["answer"]:
            raise ValueError("The scored panel differs from the exact minimizer.")
        claims = [
            f"(outcome {world} {label(k)})"
            if k == row["answer"]
            else f"(¬ outcome {world} {label(k)})"
            for k in LETTERS
        ]
        proof.append(theorem(tag + "_gt", " ∧ ".join(claims)))
    base = stem("base") + "_world"
    for omitted, mode, keep, alternate in (
        (1, "changed-start", ("marks.secondX", "marks.secondY", "floor"), "C"),
        (2, "changed-second", ("marks.firstX", "marks.firstY", "floor"), "D"),
        (3, "twin", ("marks",), "A"),
    ):
        alt = stem(mode) + "_world"
        parts = [f"{base}.{side} = {alt}.{side}" for side in keep]
        parts.extend(
            (
                f"outcome {base} .b",
                f"¬ outcome {alt} .b",
                f"outcome {alt} {label(alternate)}",
            )
        )
        proof.append(
            theorem(
                f"{PREFIX}_omit{omitted}",
                " ∧ ".join(parts),
                pack(["rfl"] * len(keep) + ["by decide"] * 3),
            )
        )
    return proof


def source_proofs(
    options: dict[str, str], answers: dict[str, str], read: Record
) -> list[str]:
    if options != OPTIONS:
        raise ValueError(
            "The frozen panel choices differ from their photographed colors."
        )
    proof = []
    for variant, row in read["variants"].items():
        tag = stem(variant)
        world = tag + "_world"
        evidence = tag + "_evidence"
        marked = tag + "_measured"
        proof.append(floor(marked, row))
        parts = [
            ints([v - COORDINATE_MARGIN, v + COORDINATE_MARGIN])
            for v in mark_distances(row)
        ]
        proof.append(f"def {evidence} : Evidence := {pack(parts + [marked])}")
        proof.append(
            theorem(
                tag + "_compatible",
                f"Admits {evidence} {world}",
                "by\n  refine ⟨?_, ?_, ?_, ?_, by decide, by decide, by decide, by decide, ?_⟩\n"
                "  all_goals try (unfold SpatialProofs.Interval.Contains; decide)\n"
                "  intro choice; cases choice <;> unfold panelNear SpatialProofs.Interval.Contains <;> decide",
            )
        )
        proof.append(
            theorem(
                tag + "_inhabited",
                f"∃ w, Admits {evidence} w",
                pack([world, tag + "_compatible"]),
            )
        )
        winner = label(answers[variant])
        claims, methods = [], []
        for letter in LETTERS:
            k = label(letter)
            method = option_name(tag, letter)
            true = letter == answers[variant]
            claim = f"(outcome w {k})" if true else f"(¬ outcome w {k})"
            positive = f"selected {evidence} w {winner} h (by decide) (by decide)"
            body = (
                positive
                if true
                else f"incompatible {evidence} w {winner} {k} h ({positive}) (by decide)"
            )
            proof.append(
                theorem(
                    method, f"∀ w, Admits {evidence} w → {claim}", f"fun w h => {body}"
                )
            )
            claims.append(claim)
            methods.append(f"{method} w h")
        proof.append(
            theorem(
                tag + "_source",
                f"∀ w, Admits {evidence} w → " + " ∧ ".join(claims),
                "fun w h => " + pack(methods),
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
)

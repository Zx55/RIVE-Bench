"""Formalize the signed plan registration and stable obtuse-angle signs."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe

from ..layout import OPTIONS, PRIVATE, QUERY, STATES, geometry, role_for
from .rgb import source

PREFIX = "signedpointer"
LETTERS = "ABCD"
TAB_TOL = 20
SPOKE_TOL = 24


def pack(parts: list[str]) -> str:
    return "⟨" + ", ".join(parts) + "⟩"


def ints(coords: list[int]) -> str:
    return pack(list(map(str, coords)))


def label(letter: str) -> str:
    return "." + letter.lower()


def stem(name: str) -> str:
    return PREFIX + "_" + name.replace("-", "_")


def box(values: list[int], tolerance: int) -> str:
    return pack([ints([v - tolerance, v + tolerance]) for v in values])


def table(name: str, row: Record, observed: bool) -> str:
    data = []
    for letter in LETTERS:
        position = row["spokes"][letter]["direction_mm"]
        direction = box(position, SPOKE_TOL) if observed else ints(position)
        data.append(f"  | {label(letter)} => {direction}")
    dest = "ArrowBox" if observed else "Arrow"
    return f"def {name} : Mark → {dest}\n" + "\n".join(data)


def right_feature(ray: Record, name: str) -> bool:
    return ray["in_frame"] and (ray["object"] or "").startswith(name)


def check_geometry(layout: Record, native: Record) -> list[str]:
    if (
        layout != geometry()
        or native["authored_layout"] != layout
        or native["stage"] != "dressed"
    ):
        raise ValueError(
            "The sculpture's pose and source setup do not match the proof world."
        )
    captures = {(row["variant"], row["view"]): row for row in native["captures"]}
    expected = {(variant, v) for variant in STATES for v in (1, 2, 3, 4)} | {
        ("base", i) for i in PRIVATE
    }
    if set(captures) != expected or len(captures) != len(native["captures"]):
        raise ValueError("A signed projection or control frame is missing.")
    for (variant, view), photo in captures.items():
        role, mode = role_for(variant, view)
        camera = "ORTHO" if role < 4 else "PERSP"
        if (photo["role"], photo["state"], photo["device"], photo["camera_type"]) != (
            role,
            mode,
            "CPU",
            camera,
        ):
            raise ValueError(
                "A calibrated camera receipt uses a different pose or view."
            )
        if role < 4 and any(
            not right_feature(mark, "Four orientation blocks")
            for mark in photo["anchors"]
        ):
            raise ValueError("One of the required orientation marks is obstructed.")
        if role in (1, 2) and any(
            not right_feature(photo[name], "Hanging base and tip")
            for name in ("base_tab", "tip_tab")
        ):
            raise ValueError(
                "A signed displacement cannot be read because a tab is occluded."
            )
        if role == 3:
            if any(
                not right_feature(ray, "Opaque sleeve") for ray in photo["hidden_tabs"]
            ):
                raise ValueError(
                    "The top photo must conceal the true pointer and both tabs."
                )
            for spoke in photo["spokes"].values():
                if any(
                    not right_feature(spoke[v], "Plan spare spoke jigs")
                    for v in ("base", "tip_inside", "shaft")
                ):
                    raise ValueError(
                        "The round attachment or oriented pointed end is obscured."
                    )
    return [
        "The south and west orthographic sources share the double-striped teal mark. The cream and copper anchors locate each signed axis, with north appearing to the left in the west view.",
        "The sleeve conceals the pointer with separate vertical base and tip indicators. Their projected marks determine the two horizontal components independently, while the top view hides them under the cover.",
        "Each spare direction uses its round base and tapered endpoint on the shared scale. The angle test keeps a strict dot-product sign under 20 mm of pointer-component variation and 24 mm of spoke-component variation.",
    ]


def labels(native: Record) -> dict[str, str]:
    return {
        key: row["answer"] for key, row in native["authored_layout"]["states"].items()
    }


def world_proofs(layout: Record, answers: dict[str, str], read: Record) -> list[str]:
    proof = ["open SculpturePointer"]
    for mode, row in (layout["states"] | layout["controls"]).items():
        tag = stem(mode)
        path = tag + "_spokes"
        world = tag + "_world"
        proof.append(table(path, row, False))
        proof.append(f"def {world} : World := {pack([ints(row['pointer_mm']), path])}")
        if mode in answers and answers[mode] != row["answer"]:
            raise ValueError(
                "The archived angle choices disagree with the reconstructed directions."
            )
        claims = [
            f"(obtuse {world} {label(letter)})"
            if letter in row["answer"]
            else f"(¬ obtuse {world} {label(letter)})"
            for letter in LETTERS
        ]
        proof.append(theorem(tag + "_gt", " ∧ ".join(claims)))
    base = stem("base") + "_world"
    for mode, view, held, changed in (
        ("x-reversed", 1, ("pointer.y", "spokes"), "A"),
        ("y-reversed", 2, ("pointer.x", "spokes"), "C"),
        ("twin", 3, ("pointer",), "A"),
    ):
        control = stem(mode) + "_world"
        parts = [f"{base}.{v} = {control}.{v}" for v in held]
        parts.extend(
            (f"obtuse {base} {label(changed)}", f"¬ obtuse {control} {label(changed)}")
        )
        proof.append(
            theorem(
                f"{PREFIX}_omit{view}",
                " ∧ ".join(parts),
                pack(["rfl"] * len(held) + ["by decide"] * 2),
            )
        )
    hood = stem("cover") + "_world"
    proof.append(f"def {hood} : World := ⟨⟨800, 0⟩, {stem('base')}_spokes⟩")
    proof.append(
        theorem(
            stem("cover") + "_decoy",
            " ∧ ".join(
                f"(obtuse {hood} {label(k)})"
                if k in "AD"
                else f"(¬ obtuse {hood} {label(k)})"
                for k in LETTERS
            ),
        )
    )
    return proof


def source_proofs(
    options: dict[str, str], answers: dict[str, str], read: Record
) -> list[str]:
    if options != OPTIONS:
        raise ValueError(
            "The frozen spare color labels differ from the annotated fixtures."
        )
    proof = []
    for variant, row in read["variants"].items():
        tag = stem(variant)
        world = tag + "_world"
        reading = tag + "_measured"
        evidence = tag + "_evidence"
        proof.append(table(reading, row, True))
        proof.append(
            f"def {evidence} : Evidence := {pack([box(row['pointer_mm'], TAB_TOL), reading])}"
        )
        proof.append(
            theorem(
                tag + "_compatible",
                f"Admits {evidence} {world}",
                "by\n  refine ⟨by decide, ?_⟩\n  intro choose; cases choose <;> decide",
            )
        )
        proof.append(
            theorem(
                tag + "_inhabited",
                f"∃ w, Admits {evidence} w",
                pack([world, tag + "_compatible"]),
            )
        )
        clauses, steps = [], []
        for letter in LETTERS:
            name = option_name(tag, letter)
            accepted = letter in answers[variant]
            method = "isObtuse" if accepted else "isAcute"
            choice = label(letter)
            clause = f"(obtuse w {choice})" if accepted else f"(¬ obtuse w {choice})"
            proof.append(
                theorem(
                    name,
                    f"∀ w, Admits {evidence} w → {clause}",
                    f"fun w h => {method} {evidence} w {choice} h (by decide)",
                )
            )
            clauses.append(clause)
            steps.append(f"{name} w h")
        proof.append(
            theorem(
                tag + "_source",
                f"∀ w, Admits {evidence} w → " + " ∧ ".join(clauses),
                "fun w h => " + pack(steps),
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
    multiple_select=True,
)

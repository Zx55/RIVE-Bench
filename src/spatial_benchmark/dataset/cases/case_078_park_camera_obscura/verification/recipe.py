"""Check recovery of the opening and complete finite spot spans."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe

from ..layout import OPTIONS, PRIVATE, QUERY, STATES, geometry, role_for
from .rgb import source

PREFIX = "obscura"
LETTERS = "ABCD"


def tuple_term(values: list[str]) -> str:
    return "⟨" + ", ".join(values) + "⟩"


def numbers(values: list[int]) -> str:
    return tuple_term(list(map(str, values)))


def short(letter: str) -> str:
    return "." + letter.lower()


def stem(name: str) -> str:
    return PREFIX + "_" + name.replace("-", "_")


def lamp_term(lamp: Record) -> str:
    return numbers([lamp["x_mm"], lamp["depth_mm"]])


def terms(tag: str, row: Record, edges: list[int]) -> list[str]:
    tag = stem(tag)
    options = "\n".join(
        f"  | {short(letter)} => {lamp_term(row['lamps'][letter])}"
        for letter in LETTERS
    )
    return [
        f"def {tag}_lamp : Lamp := {lamp_term(row['amber'])}",
        f"def {tag}_spot : Int := {row['spot_mm']}",
        f"def {tag}_opening : Int := {row['aperture_mm']}",
        f"def {tag}_lights : Mark → Lamp\n{options}",
        f"def {tag}_strip : Band := {numbers(edges)}",
    ]


def constructor(tag: str) -> str:
    fields = ("lamp", "spot", "opening", "lights", "strip")
    return tuple_term([f"{stem(tag)}_{field}" for field in fields])


def check_geometry(layout: Record, native: Record) -> list[str]:
    if (
        layout != geometry()
        or layout != native["authored_layout"]
        or native["stage"] != "dressed"
    ):
        raise ValueError("The optical witness and rendered park layout disagree.")
    photos = {(item["variant"], item["view"]): item for item in native["captures"]}
    expected = {(variant, role) for variant in STATES for role in (1, 2, 3, 4)}
    expected |= {("base", role) for role in PRIVATE}
    if len(photos) != len(native["captures"]) or set(photos) != expected:
        raise ValueError("A light path or camera receipt is missing.")
    for (variant, view), row in photos.items():
        role, mode = role_for(variant, view)
        projection = "ORTHO" if role in (2, 3) else "PERSP"
        if (row["role"], row["state"], row["device"], row["camera_type"]) != (
            role,
            mode,
            "CPU",
            projection,
        ):
            raise ValueError("A release camera does not match its calibrated view.")
        if role in (1, 2, 3) and not all(
            ray["in_frame"] and ray["object"] == "Booth and its two registration rails"
            for ray in row["rail_centers"]
        ):
            raise ValueError("The two registration rails cannot be matched.")
        if role == 1:
            spot = row["spot"]
            if not spot["in_frame"] or not (spot["object"] or "").startswith(
                "Computed amber exposure"
            ):
                raise ValueError(
                    "The amber exposure is missing from the receiving screen."
                )
            if {path["lamp"] for path in row["paths"]} != {"test", *LETTERS}:
                raise ValueError(
                    "The native source did not survey each lamp and opening."
                )
            for path in row["paths"]:
                samples = path["samples"]
                if len(samples) != 25:
                    raise ValueError(
                        "The native optical footprint lacks its center or peripheral rays."
                    )
                for sample in samples:
                    if sample["hit"] != "Translucent receiving screen" or any(
                        abs(actual - expected) > 0.03
                        for actual, expected in zip(
                            sample["on_screen_mm"], sample["expected_mm"], strict=True
                        )
                    ):
                        raise ValueError(
                            f"A ray from {path['lamp']} is blocked or misses the witness plane."
                        )
        if role == 2 and not (
            row["fixed_amber"]["in_frame"]
            and (row["fixed_amber"]["object"] or "").startswith("Fixed amber test lamp")
        ):
            raise ValueError(
                "The under-porch view does not locate the fixed amber calibration source."
            )
        if role == 3:
            if row["fixed_amber"]["object"] != "Porch roof and uprights":
                raise ValueError(
                    "The court plan does not hide the test lamp's position."
                )
            for key, ray in row["targets"].items():
                if not ray["in_frame"] or not (ray["object"] or "").startswith(
                    f"Fixed target lamp {key}"
                ):
                    raise ValueError(
                        "A fixed target lamp is occluded in the court plan."
                    )
    return [
        "The exposure is rendered on the translucent plane 2,400 mm behind the apertured wall. Only the amber calibration spot is active.",
        "The two rails, front datum, and 1 m pavers register the screen and both fixed-lamp views. The porch roof hides the test lamp in the yard plan.",
        "The authored optical aperture radius is 8 mm and the lamp radius is 45 mm. Their finite projection stays within a 40 mm radial envelope at the used depths.",
        "Native rays from each lamp pass through the actual aperture mesh to the screen at independent analytic intersections, including 25 center and peripheral point pairs per source in each world.",
    ]


def labels(world: Record) -> dict[str, str]:
    return {
        name: row["answer"] for name, row in world["authored_layout"]["states"].items()
    }


def world_proofs(layout: Record, answers: dict[str, str], _source: Record) -> list[str]:
    proof = ["open ParkObscura"]
    for name, row in (layout["states"] | layout["controls"]).items():
        prefix = stem(name)
        world = prefix + "_world"
        proof.extend(terms(name, row, layout["band_mm"]))
        proof.append(f"def {world} : World := {constructor(name)}")
        proof.append(
            theorem(
                prefix + "_calibration",
                f"calibrates {prefix}_lamp {prefix}_spot {prefix}_opening",
                "by unfold calibrates; decide",
            )
        )
        if name in answers and answers[name] != row["answer"]:
            raise ValueError("The archived answer differs from the projected spot set.")
        clauses = [
            f"(inBand {world} {short(choice)})"
            if choice in row["answer"]
            else f"(¬ inBand {world} {short(choice)})"
            for choice in LETTERS
        ]
        proof.append(theorem(prefix + "_gt", " ∧ ".join(clauses)))
    base = stem("base") + "_world"
    for omit, alternate, held, changed in (
        (1, "other-hole", ("amber", "lights", "band"), "B"),
        (2, "shifted-amber", ("spot", "lights", "band"), "C"),
        (3, "twin", ("spot", "amber", "band"), "D"),
    ):
        other = stem(alternate) + "_world"
        equality = [f"{base}.{attr} = {other}.{attr}" for attr in held]
        difference = [
            f"inBand {base} {short(changed)}",
            f"¬ inBand {other} {short(changed)}",
        ]
        proof.append(
            theorem(
                f"{PREFIX}_omit{omit}",
                " ∧ ".join(equality + difference),
                "⟨rfl, rfl, rfl, by decide, by decide⟩",
            )
        )
    return proof


def source_proofs(
    options: dict[str, str], answers: dict[str, str], read: Record
) -> list[str]:
    if options != OPTIONS:
        raise ValueError("The selected lamp colors differ from the displayed shades.")
    proof = []
    for name, row in read["variants"].items():
        prefix = stem(name)
        witness = prefix + "_evidence"
        world = prefix + "_world"
        proof.extend(terms(name + "_read", row, row["band_mm"]))
        proof.append(f"def {witness} : Evidence := {constructor(name + '_read')}")
        proof.append(
            theorem(
                prefix + "_compatible",
                f"Admits {witness} {world}",
                "by\n  refine ⟨?_, by decide, ?_, rfl, nearRefl _, nearRefl _, nearRefl _, nearRefl _, ?_⟩\n"
                f"  · exact {prefix}_calibration\n"
                f"  · exact {prefix}_calibration\n"
                "  · intro choice; cases choice <;> exact ⟨rfl, by decide, nearRefl _⟩",
            )
        )
        proof.append(
            theorem(
                prefix + "_inhabited",
                f"∃ w, Admits {witness} w",
                f"⟨{world}, {prefix}_compatible⟩",
            )
        )
        claims, uses = [], []
        for choice in LETTERS:
            method = option_name(prefix, choice)
            positive = choice in answers[name]
            fact = f"inBand w {short(choice)}"
            claim = f"({fact})" if positive else f"(¬ {fact})"
            reason = (
                "goodBand"
                if positive
                else ("rightBand" if choice == "A" else "leftBand")
            )
            proof.append(
                theorem(
                    method,
                    f"∀ w, Admits {witness} w → {claim}",
                    f"fun w h => {reason} {witness} w {short(choice)} h (by decide)",
                )
            )
            claims.append(claim)
            uses.append(f"{method} w h")
        proof.append(
            theorem(
                prefix + "_source",
                f"∀ w, Admits {witness} w → " + " ∧ ".join(claims),
                "fun w h => " + tuple_term(uses),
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

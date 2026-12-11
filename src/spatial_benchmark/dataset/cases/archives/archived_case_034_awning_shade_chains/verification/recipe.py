"""Audit both side registrations and independent closed loops."""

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
    code,
    geometry,
    population,
    winding,
)

VERDICTS = {
    "base": "A",
    "twin": "B",
    "swap_codes": "B",
    "swap_wrap": "C",
    "plain_up": "D",
}


def labels(_world: Record) -> dict[str, str]:
    return {v: VERDICTS[v] for v in ("base", "twin")}


def expected_groups(role: int, w: Record) -> dict[str, str]:
    marked = w["marked"]
    if role == 1:
        sleeve = f"{marked} sleeve pattern"
        return {
            "grip": "Wooden pull grip",
            "first_sleeve": sleeve,
            "last_sleeve": sleeve,
            "sleeve_gap": f"{marked} closed loop"
            if code(marked, w) == "paired"
            else sleeve,
        }
    if role == 2:
        return {
            "return_repair": "Plain return repair sleeve",
            "plain_guide": "Plain return guide",
        }
    hits = {}
    for roller in ("striped", "plain"):
        sleeve = f"{roller} sleeve pattern"
        loop = f"{roller} closed loop"
        if role == 3:
            hits |= {
                f"{roller}_drum": f"{roller} drive drum",
                f"{roller}_pattern": sleeve,
                f"{roller}_gap": loop if code(roller, w) == "paired" else sleeve,
                f"{roller}_swatch": f"{roller} matching cloth swatch",
                f"{roller}_pull_lead": loop,
                f"{roller}_return_lead": loop,
            }
        else:
            cloth = f"{roller} fabric and spindle"
            hits |= {f"{roller}_spindle": cloth, f"{roller}_tangent": cloth}
    return hits


def check_geometry(layout: Record, world: Record) -> list[str]:
    if (
        layout != geometry()
        or world["authored_layout"] != layout
        or world["stage"] != "dressed"
    ):
        raise ValueError("The authored shades and native camera pool disagree.")
    rows = {(r["variant"], r["view"]): r for r in world["captures"]}
    expected = {("base", i) for i in (*PUBLIC, *CONTROLS)} | {
        ("twin", i) for i in PUBLIC
    }
    if set(rows) != expected or len(rows) != len(world["captures"]):
        raise ValueError("The full closed-loop omission pool is required.")
    for (variant, n), row in rows.items():
        kind = population(variant, n)
        state = layout["worlds"][kind]
        f = row["findings"]
        role = n % 10
        if (
            f["role"] != role
            or f["physical_world"] != kind
            or f["device"] != "CPU"
            or f["marked"] != state["marked"]
            or f["image_right_y"] < 0.99
            or f["pull_leg_mm"]
            != round(1000 * layout["drive_radius"] * layout["pulled_leg"])
            or f["visible_mesh"] != expected_groups(role, state)
            or f["codes"] != {name: code(name, state) for name in layout["rollers"]}
            or f["rims_mm"]
            != {
                name: round(1000 * layout["fabric_radius"] * winding(name, state))
                for name in layout["rollers"]
            }
        ):
            raise ValueError(
                f"Native role or physically continuous hardware changed at {variant}/{n}."
            )
        if role == 3 and f["camera_x"] <= layout["box"]["back_x"]:
            raise ValueError(
                "The drive view needs to look from outside the service board."
            )
        if role == 4 and f["camera_x"] >= layout["box"]["front_x"]:
            raise ValueError(
                "The wrap view needs to observe the fabric side from the same end."
            )
    separation = layout["rollers"]["plain"]["y"] - layout["rollers"]["striped"]["y"]
    if separation <= 2 * max(
        layout["drive_radius"] + 0.025, layout["fabric_radius"] + 0.020
    ):
        raise ValueError(
            "The two closed chain and winding assemblies are no longer isolated."
        )
    if (
        layout["drive_x"] <= layout["box"]["back_x"]
        or layout["roller_x"][1] >= layout["box"]["front_x"]
    ):
        raise ValueError(
            "The shared board must divide the drums from the fabric while admitting separate axles."
        )
    return [
        "The service board has two disjoint coaxial shaft bores. Each chain has two uninterrupted straight legs, an upper drive arc and its own lower return arc in the same layer.",
        "The chain and fabric envelopes for the two rollers are strictly disjoint. No crossing, shared chain, or common shaft is modeled or admitted by the stated independent non-slip chain premise.",
        "Both primary side cameras increase toward the same y direction to the right, and the low striped and high plain mount order agrees.",
        "Mesh rays see the same sleeve family on each grip/drive lead, both loaded guide leads and both fabric tangent sides.",
    ]


def source(root: Path, layout: Record, world: Record) -> Record:
    evidence = read_json(root / "observations.json")
    if evidence["inputs_sha256"] != sha((root / "inputs.json").read_bytes()):
        raise ValueError("The marked grip refers to a different set of originals.")
    actual = {(r["variant"], r["view"]): r for r in world["captures"]}
    for variant, rows in original_images(root).items():
        if tuple(row["view"] for row in rows) != SOURCE:
            raise ValueError(
                "The lower grip, both loop identities and the tangent view are required."
            )
        e = evidence["variants"][variant]
        for row in rows:
            view = row["view"]
            capture = actual[variant, view]
            note = e["views"][str(view)]
            if note["sha256"] != row["sha256"] or row["sha256"] != capture["sha256"]:
                raise ValueError(
                    "A sleeve or tangent landmark is bound to the wrong native image."
                )
            if set(note["pixels"]) != set(capture["findings"]["pixels"]):
                raise ValueError("The declared source landmarks are incomplete.")
            for key, p in capture["findings"]["pixels"].items():
                if (
                    max(abs(a - b) for a, b in zip(p, note["pixels"][key], strict=True))
                    > 9
                ):
                    raise ValueError(f"Recheck {key} at {variant}/{view}.")
        grip_capture = actual[variant, 1]["findings"]["visible_mesh"]
        table = actual[variant, 3]["findings"]["visible_mesh"]
        table_marks = e["views"]["3"]["pixels"]
        tangent_marks = e["views"]["4"]["pixels"]
        grip = (
            "paired" if grip_capture["sleeve_gap"].endswith("closed loop") else "wide"
        )
        if e["grip_pattern"] != grip:
            raise ValueError("The gap on the marked chain is mislabeled.")
        expected = {}
        for name in layout["rollers"]:
            expected[name] = (
                "paired" if table[f"{name}_gap"].endswith("closed loop") else "wide"
            )
            lead = table_marks[f"{name}_pull_lead"][0] - table_marks[f"{name}_drum"][0]
            tangent = (
                tangent_marks[f"{name}_tangent"][0]
                - tangent_marks[f"{name}_spindle"][0]
            )
            if lead >= -70 or abs(tangent) < 100:
                raise ValueError("A side comparison is too close to the drum axis.")
            if e["wrap_side"][name] != ("right" if tangent > 0 else "left"):
                raise ValueError("The cloth tangent has the wrong sign.")
        if e["pull_side"] != "left" or e["sleeves"] != expected:
            raise ValueError("The marked bead family or pulling side is mislabeled.")
    return evidence


def term(values: list[str]) -> str:
    return "⟨" + ", ".join(values) + "⟩"


def proofs(layout: Record, answers: dict[str, str], _e: Record) -> list[str]:
    if answers != labels({}):
        raise ValueError("The archived verdict disagrees with the checked fabric side.")
    result = ["open AwningChains"]
    for name, key in VERDICTS.items():
        kind = population(name, 1) if name in ("base", "twin") else name
        w = layout["worlds"][kind]
        tag = f"awning_{name}"
        terms = [w["marked"], "left"]
        terms += [code(roller, w) for roller in layout["rollers"]]
        terms += [
            "right" if winding(roller, w) > 0 else "left"
            for roller in layout["rollers"]
        ]
        result.append(f"def {tag} : Rig := {term(['.' + q for q in terms])}")
        for j, option in enumerate(OPTIONS):
            statement = f"EdgeMotion {tag} {j}"
            result.append(
                theorem(
                    f"{tag}_exact_{option.lower()}",
                    statement if option == key else "¬ " + statement,
                    "by unfold EdgeMotion; decide",
                )
            )
        result.append(
            theorem(
                f"{tag}_gt",
                f"EdgeMotion {tag} {list(OPTIONS).index(key)}",
                f"{tag}_exact_{key.lower()}",
            )
        )
    result.extend(
        [
            theorem("awning_closed_loop_intervals_separate", "(690:Int) > 2*170"),
            theorem(
                "awning_same_side_motion",
                "∀ t : Tangent, vertical t t = -1",
                "sameTangent",
            ),
            theorem(
                "awning_opposite_side_motion",
                "∀ a b : Tangent, a ≠ b → vertical a b = 1",
                "by intro a b h; exact otherTangent h",
            ),
        ]
    )
    return result


def option_proofs(options: Record, answers: dict[str, str], obs: Record) -> list[str]:
    if options != OPTIONS:
        raise ValueError("The individual fabric direction outcomes are out of order.")
    result = []
    for variant, key in answers.items():
        tag = f"awning_{variant}"
        e = obs["variants"][variant]
        stamps = [
            e["grip_pattern"],
            e["sleeves"]["striped"],
            e["sleeves"]["plain"],
            e["pull_side"],
            e["wrap_side"]["striped"],
            e["wrap_side"]["plain"],
        ]
        reading = "mainSight" if variant == "base" else "otherSight"
        rule = "stripedGoesUp" if variant == "base" else "plainGoesDown"
        outcomes = (".1", ".2.1", ".2.2.1", ".2.2.2")
        i = list(OPTIONS).index(key)
        head = f"∀ w : Rig, Seen {tag}_seen w → "
        result.extend(
            [
                f"def {tag}_seen : Sight := {term(['.' + v for v in stamps])}",
                theorem(f"{tag}_observations", f"{tag}_seen = {reading}", "by rfl"),
                theorem(
                    f"{tag}_readable",
                    f"Seen {tag}_seen {tag}",
                    "by unfold Seen; decide",
                ),
                theorem(
                    f"{tag}_source",
                    head + f"EdgeMotion w {i}",
                    f"by intro w h; exact ({rule} w h){outcomes[i]}",
                ),
            ]
        )
        for j, letter in enumerate(options):
            predicate = f"EdgeMotion w {j}"
            if letter == key:
                proof = f"{tag}_source"
            else:
                predicate = "¬ " + predicate
                proof = f"by intro w h; exact ({rule} w h){outcomes[j]}"
            result.append(theorem(option_name(tag, letter), head + predicate, proof))
    return result


RECIPE = Recipe(
    QUERY,
    "awning",
    source,
    proofs,
    check_geometry,
    labels,
    option_proofs=option_proofs,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
)

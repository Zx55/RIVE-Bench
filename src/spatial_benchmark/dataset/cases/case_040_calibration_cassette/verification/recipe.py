"""Bind cassette images to Lean finite-cover and continuous sweep certificates."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.packets.originals import VARIANTS, original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe

from spatial_benchmark.dataset.cases.case_040_calibration_cassette.layout import (
    OPTIONS,
    QUERY,
    capture_key,
    geometry,
)
from .metrics import calculate, exact_cert
from .rgb import SCALE, read_packet

PREFIX = "calibration_cassette"
SOURCE_STATES = {"base": "base", "twin": "omit_5"}


def check_geometry(layout: Record, rendered: Record) -> list[str]:
    if (
        rendered["authored_layout"] != layout
        or layout != geometry()
        or rendered["stage"] != "dressed"
    ):
        raise ValueError("Case layout and evaluated capture receipt differ.")
    for entry in rendered["captures"]:
        role, name = capture_key(entry["variant"], entry["view"])
        node = layout["worlds"][name]
        actual = entry["findings"]
        if (
            actual["role"] != role
            or actual["state"] != name
            or actual["native_size"] != [1536, 1260]
        ):
            raise ValueError("Unexpected calibrated capture role or extent.")
        if [r[:3] for r in actual["bodies"]] != node["balls"] or not all(
            r[3] == layout["ball_radius_units"] for r in actual["bodies"]
        ):
            raise ValueError("Attenuation sphere objects disagree with the geometry.")
        if role == 6:
            if (
                not actual["same_stage_opaque_shell"]
                or actual["camera_type"] != "PERSP"
            ):
                raise ValueError(
                    "Supplementary contextual photo is not a closed cassette exterior."
                )
        elif actual["camera_type"] != "ORTHO":
            raise ValueError("The physical chart must have a square-on survey capture.")
        elif role in (2, 4):
            if (
                not actual["carrier_is_detached"]
                or len(actual["guides"]) != 4
                or any(hole["axis"] != [0, 1, 0] for hole in actual["guides"])
            ):
                raise ValueError(
                    "Guide station must show the actual independent detached face."
                )
        elif len(actual["projected_spots"]) != 6:
            raise ValueError("Projection did not derive all six spheres.")
    return [
        "All films are front-on photographs of calibrated parallel-chord exposures from the same evaluated sphere bodies.",
        "Both carrier photographs show detached fixed-facing open annuli and an opaque backing.",
        "The supplemental photo shows the closed cassette with a single non-metric preview crop.",
    ]


def answer(certs: Record) -> str:
    return "".join(letter for letter, item in certs.items() if item["clear"])


def labels(rendered: Record) -> dict[str, str]:
    geo = rendered["authored_layout"]
    radius = geo["ball_radius_units"] + geo["gauge_radius_units"]
    return {
        key: answer(exact_cert(geo["worlds"][name], SCALE, radius)["certificates"])
        for key, name in SOURCE_STATES.items()
    }


def source(root: Path, layout: Record, world: Record) -> Record:
    images = original_images(root)
    readings = {}
    radius = layout["ball_radius_units"] + layout["gauge_radius_units"]
    for variant, state in SOURCE_STATES.items():
        if [p["view"] for p in images[variant]] != [1, 2, 3, 4, 5]:
            raise ValueError(
                "Only the ordered independent sufficient core is checked through RGB."
            )
        expanded = calculate(
            read_packet(root, images[variant], 3), layout["guide_plate_thickness_units"]
        )
        tight = calculate(
            read_packet(root, images[variant], 2), layout["guide_plate_thickness_units"]
        )
        truth = answer(
            exact_cert(layout["worlds"][state], SCALE, radius)["certificates"]
        )
        if (
            answer(expanded["certificates"]) != truth
            or answer(tight["certificates"]) != truth
        ):
            raise ValueError(
                f"RGB admissible-world verdicts disagree with exact {variant}."
            )
        readings[variant] = {"within_3px": expanded, "within_2px": tight}
    return {"readings": readings}


def vec(values: list[str]) -> str:
    return "#v[" + ", ".join(values) + "]"


def fin(values: list[str]) -> str:
    return "(fun i => " + vec(values) + ".get i)"


def band(values: list[int]) -> str:
    return f"⟨{values[0]}, {values[1]}⟩"


def coord(values: list[int]) -> str:
    return fin([str(n) for n in values])


def box(pairs: list[list[int]]) -> str:
    return fin([band(pair) for pair in pairs])


def end_boxes(guides: Record) -> str:
    return fin([fin([box(p) for p in guides[k]]) for k in OPTIONS])


def boxes(records: list[list[list[int]]]) -> str:
    return fin([box(pairs) for pairs in records])


def cell(pts: list[int]) -> str:
    return "(" + ", ".join(str(key - 1) for key in pts) + ")"


def evidence(record: Record) -> str:
    films = fin(
        ["[" + ", ".join(cell(p) for p in key) + "]" for key in record["films"]]
    )
    candidates = "[" + ", ".join(cell(p) for p in record["candidates"]) + "]"
    bands = fin([box(rows) for rows in record["bands"]])
    return f"⟨{films}, {candidates}, {bands}, {end_boxes(record['guides'])}, {band(record['radius_sum'])}⟩"


def geom_world(node: Record, cover: int) -> str:
    ball_positions = fin([coord([b[0] for b in p]) for p in node["balls"]])
    lines = fin(
        [
            fin([coord([b[0] for b in pair]) for pair in node["guides"][letter]])
            for letter in OPTIONS
        ]
    )
    return f"⟨1, {cover}, {ball_positions}, {lines}, {node['radius_sum'][0]}⟩"


def gaps(cert: Record) -> str:
    return fin([fin([coord(v) for v in batch]) for batch in cert["gaps"]])


def conjunction(values: list[str]) -> str:
    return " ∧ ".join(f"({entry})" for entry in values)


def target(world: str, pick: int, is_clear: bool) -> str:
    clause = f"clears ({world}.lines {pick}) {world}.spheres {world}.radiusSum"
    return clause if is_clear else f"¬ ({clause})"


def world_verdicts(geo: Record, archived: dict[str, str], report: Record) -> list[str]:
    statements = ["open CalibrationCassette", "set_option maxHeartbeats 0"]
    radius = geo["ball_radius_units"] + geo["gauge_radius_units"]
    states = SOURCE_STATES | {k: k for k in geo["worlds"] if k.startswith("omit_")}
    for variant, key in states.items():
        stem = f"{PREFIX}_{variant}"
        current = exact_cert(geo["worlds"][key], SCALE, radius)
        reading = report["readings"].get(variant, {}).get("within_3px")
        cover = sum(1 << i for i in reading["used"]) if reading else 0
        name = f"{stem}_world"
        statements += [
            f"def {name} : World := {geom_world(current, cover)}",
            f"def {stem}_exactBalls : Fin 6 → PointBands := {boxes(current['balls'])}",
            f"def {stem}_exactLine : Fin 4 → PassageBands := {end_boxes(current['guides'])}",
            f"def {stem}_exactRadius : Band := {band(current['radius_sum'])}",
        ]
        goals = []
        names = []
        for n, (letter, cert) in enumerate(current["certificates"].items()):
            item = f"{stem}_world_{letter.lower()}"
            names.append(item)
            goals.append(target(name, n, cert["clear"]))
            boxline = f"({stem}_exactLine {n})"
            wline = f"({name}.lines {n})"
            w = f"{name}.radiusSum {name}.scale (by decide)"
            line_proof = "(by decide)"
            ball_proof = "(by decide)"
            if cert["clear"]:
                statements.append(
                    f"def {item}_gaps : Fin 6 → Fin 16 → Coord := {gaps(cert)}"
                )
                tactic = (
                    f"clearProof {boxline} {stem}_exactBalls {stem}_exactRadius {item}_gaps "
                    f"{wline} {name}.spheres {w} (by decide) {line_proof} {ball_proof} "
                    f"(by unfold Band.contains; decide) (by decide)"
                )
            else:
                i = cert["ball"]
                s, k = cert["time"]
                tactic = (
                    f"by intro h; exact hitProof {boxline} ({stem}_exactBalls {i}) {stem}_exactRadius "
                    f"{coord(cert['caps'])} {wline} ({name}.spheres {i}) {name}.radiusSum {name}.scale {s} {k} "
                    f"(by decide) (by decide) (by decide) (by decide) (by decide) {line_proof} "
                    f"(by decide) (by decide) "
                    f"(by decide) (h {i})"
                )
            statements.append(theorem(item, goals[-1], tactic))
        if variant in archived and answer(current["certificates"]) != archived[variant]:
            raise ValueError("Archived label does not match exact world verdicts.")
        statements.append(
            theorem(f"{stem}_gt", conjunction(goals), "⟨" + ", ".join(names) + "⟩")
        )
    return statements


def source_verdicts(
    options: dict[str, str], archived: dict[str, str], report: Record
) -> list[str]:
    if options != OPTIONS:
        raise ValueError("Option semantics changed.")
    statements = []
    for variant in VARIANTS:
        for tolerance in (2, 3):
            rec = report["readings"][variant][f"within_{tolerance}px"]
            main = f"{PREFIX}_{variant}"
            stem = main if tolerance == 3 else main + "_px2"
            name = f"{stem}_data"
            w = f"{main}_world"
            mask = sum(1 << i for i in rec["used"])
            limit = 1 << len(rec["candidates"])
            chosen_balls = f"(centerBox {name} {mask})"
            statements += [
                f"def {name} : Evidence := {evidence(rec)}",
                theorem(
                    f"{stem}_candidate_complete",
                    f"∀ x y z : Fin 4, observes {name}.films (x,y,z) ↔ (x,y,z) ∈ {name}.candidates",
                    "by decide",
                ),
                theorem(
                    f"{stem}_unique",
                    f"∀ i : Fin {limit}, exactCover {name}.films {name}.candidates i.val → i.val = {mask}",
                    "by decide",
                ),
                theorem(
                    f"{stem}_compatible",
                    f"Admits {name} {w}",
                    "by constructor <;> decide",
                ),
                theorem(
                    f"{stem}_exists",
                    f"∃ a, Admits {name} a",
                    f"⟨{w}, {stem}_compatible⟩",
                ),
            ]
            goals = []
            names = []
            for idx, (letter, cert) in enumerate(rec["certificates"].items()):
                opt = option_name(stem, letter)
                boxline = f"({name}.lines {idx})"
                wline = f"(other.lines {idx})"
                names.append(opt)
                goals.append(target("other", idx, cert["clear"]))
                lead = [
                    "by",
                    "  intro other seen",
                    f"  have bound : other.mask < {limit} := seen.maskRange",
                    f"  have selected : other.mask = {mask} := {stem}_unique ⟨other.mask,bound⟩ seen.imageCover",
                    f"  have balls : ∀ i, ballContains ({chosen_balls} i) (other.spheres i) other.scale := by",
                    "    simpa only [← selected] using seen.sphereBoxes",
                ]
                if cert["clear"]:
                    statements.append(
                        f"def {opt}_gaps : Fin 6 → Fin 16 → Coord := {gaps(cert)}"
                    )
                    lead.append(
                        f"  exact clearProof {boxline} {chosen_balls} {name}.radiusSum {opt}_gaps {wline} other.spheres other.radiusSum other.scale "
                        f"seen.positive seen.radiusPositive (seen.lineBoxes {idx}) balls seen.radiusBand (by decide)"
                    )
                else:
                    i = cert["ball"]
                    s, k = cert["time"]
                    lead.extend(
                        [
                            "  intro hclear",
                            f"  exact hitProof {boxline} ({chosen_balls} {i}) {name}.radiusSum "
                            f"{coord(cert['caps'])} {wline} (other.spheres {i}) other.radiusSum other.scale {s} {k} "
                            f"seen.positive (by decide) (by decide) (by decide) (by decide) (seen.lineBoxes {idx}) "
                            f"(balls {i}) seen.radiusBand (by decide) (hclear {i})",
                        ]
                    )
                statements.append(
                    theorem(
                        opt,
                        f"∀ other, Admits {name} other → {goals[-1]}",
                        "\n".join(lead),
                    )
                )
            statements.append(
                theorem(
                    f"{stem}_source",
                    f"∀ other, Admits {name} other → " + conjunction(goals),
                    "fun other evidence => ⟨"
                    + ", ".join(f"{n} other evidence" for n in names)
                    + "⟩",
                )
            )
    return statements


RECIPE = Recipe(
    QUERY,
    PREFIX,
    source,
    world_verdicts,
    check_geometry,
    labels,
    option_proofs=source_verdicts,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
    multiple_select=True,
)

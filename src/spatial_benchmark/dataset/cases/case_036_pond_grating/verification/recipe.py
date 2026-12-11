"""Bind physical capture audits and emit exact and conditional Lean verdicts."""

from fractions import Fraction
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_036_pond_grating.case import CASE
from spatial_benchmark.dataset.cases.case_036_pond_grating.layout import (
    APERTURE_HALF_X,
    APERTURE_HALF_Y,
    EXPECTED,
    MARKER_Y_MM,
    OPTIONS,
    QUERY,
    geometry,
    resolve,
)
from spatial_benchmark.dataset.cases.case_036_pond_grating.verification.evidence import (
    OPT_SCALE,
    source,
)
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import interval, theorem
from spatial_benchmark.verification.recipe import Recipe

NAMES = {
    "base": "pond_grating_base",
    "omit_1": "pond_grating_twin",
    "omit_2": "pond_grating_omit_2",
    "omit_3": "pond_grating_omit_3",
    "omit_4": "pond_grating_omit_4",
}
EXACT_SCALE = 3


def check_geometry(layout: Record, world: Record) -> list[str]:
    if layout != geometry() or world["layout"] != layout:
        raise ValueError("Frozen layout and the pond mesh construction differ.")
    captures = {(c["variant"], c["view"]): c for c in world["captures"]}
    required = {(c.variant, c.view.id) for c in CASE.captures(world["stage"])}
    if len(captures) != len(world["captures"]) or set(captures) != required:
        raise ValueError("The pond pool lost or duplicated a required capture.")
    for (variant, identifier), item in captures.items():
        role, state = resolve(variant, identifier)
        findings = item["findings"]
        fixed = captures["base", role]
        if (
            findings["role"] != role
            or findings["state"] != state
            or findings["ortho_scale_m"] != fixed["findings"]["ortho_scale_m"]
            or item["camera"]["matrix_world"] != fixed["camera"]["matrix_world"]
        ):
            raise ValueError("A matched pond experiment changed its physical camera.")
        if role == 1:
            n = 1 if state == "air" else float(Fraction(layout["ior"]))
            if (
                abs(findings["surface_material_ior"] - n) > 1e-6
                or any(
                    abs(x - y) > 2e-6
                    for x, y in zip(findings["direction"], (0.8, 0, -0.6), strict=True)
                )
                or len(findings["visible_square_pixels"]) != 4
                or len(findings["positive_two_leg_target_casts"]) != 9
                or (state != "air" and findings["whole_ray_prism_side_guard_mm"] < 240)
            ):
                raise ValueError(
                    "The native refracted target bundle audit is incomplete."
                )
        elif role == 4:
            if (
                len(findings["target_privacy_casts"]) != 9
                or set(findings["open_parked_hatches"]) != OPTIONS.keys()
                or any(
                    len(hatch["passed_aperture_casts"]) != 4
                    for hatch in findings["open_parked_hatches"].values()
                )
            ):
                raise ValueError(
                    "The native plan loses a real opening or reveals the disk."
                )
    return [
        "Every matched capture uses the same orthographic camera transform and scale as its corresponding source role.",
        "All wet control worlds use the same native planar transmission shader, material index and fixed signed viewing direction.",
        "The entire audited target ray prism stays inside the water sides with a strict clearance. Nine incident and refracted rays hit the inset disk.",
        "Top-view target witness rays hit the opaque index survey screen or the grating. Each physical parked aperture has four native empty-path witnesses to the screen.",
        world["photometric_policy"],
    ]


def rect(terms: list[str]) -> str:
    return "⟨" + ", ".join(terms) + "⟩"


def indexed(terms: list[str]) -> str:
    result = terms[-1]
    for i, term in reversed(list(enumerate(terms[:-1]))):
        result = f"if j = {i} then {term} else {result}"
    return f"(fun j => {result})"


def world_term(g: Record, key: str, straight: bool = False) -> str:
    row = g["worlds"][key]
    n = Fraction(1) if straight else Fraction(g["ior"])
    t = Fraction(4, 3) if straight else Fraction(g["water_slope"])
    c = Fraction(g["cos_air"])
    entry = Fraction(row["water_entry_x_m"]) * 10_000
    depth = row["depth_mm"] * 10
    x = entry + depth * t
    boxes = []
    for center in row["parked_x_mm"]:
        boxes.append(
            rect(
                [
                    str(value * 10 * EXACT_SCALE)
                    for value in (
                        center - APERTURE_HALF_X,
                        center + APERTURE_HALF_X,
                        MARKER_Y_MM - APERTURE_HALF_Y,
                        MARKER_Y_MM + APERTURE_HALF_Y,
                    )
                ]
            )
        )
    values = [
        entry,
        depth,
        c * OPT_SCALE,
        n * OPT_SCALE,
        t * OPT_SCALE,
        x,
        MARKER_Y_MM * 10,
        row["throw_mm"] * 10,
    ]
    exact = [Fraction(v) * EXACT_SCALE for v in values]
    if any(v.denominator != 1 for v in exact):
        raise ValueError("Exact integer witness cannot represent the scene scale.")
    return rect([str(v) for v in exact] + [indexed(boxes)])


def observed(reading: Record, straight: bool = False) -> str:
    ior = [OPT_SCALE] * 2 if straight else reading["index_millionths"]
    slope = reading["air_slope_millionths" if straight else "slope_millionths"]
    floor = reading["straight_floor_x_tenth_mm" if straight else "floor_x_tenth_mm"]
    boxes = [
        rect([interval(band) for band in reading["apertures_tenth_mm"][letter]])
        for letter in OPTIONS
    ]
    terms = [
        reading["entry_tenth_mm"],
        reading["depth_tenth_mm"],
        reading["cosine_millionths"],
        ior,
        slope,
        floor,
        reading["cross_tenth_mm"],
        reading["slide_tenth_mm"],
    ]
    return rect([interval(term) for term in terms] + [indexed(boxes)])


def target(name: str, letter: str, winner: str) -> str:
    holds = f"Above {name} {list(OPTIONS).index(letter)}"
    return holds if letter == winner else f"¬ {holds}"


def exact_proofs(g: Record, answers: dict[str, str], _evidence: Record) -> list[str]:
    if answers != {"base": EXPECTED["base"], "twin": EXPECTED["omit_1"]}:
        raise ValueError("Pond labels differ from the native fixed layout.")
    lines = ["open PondGrating"]
    cases = [(name, key, EXPECTED[key], False) for key, name in NAMES.items()]
    cases.append(("pond_grating_straight", "base", "C", True))
    for name, key, winner, straight in cases:
        w = name + "_world"
        lines.append(f"def {w} : World := {world_term(g, key, straight)}")
        lines.append(theorem(f"{name}_physical", f"Physical {EXACT_SCALE} {w}"))
        for letter in OPTIONS:
            lines.append(
                theorem(f"{name}_exact_{letter.lower()}", target(w, letter, winner))
            )
        lines.append(
            theorem(
                f"{name}_gt",
                target(w, winner, winner),
                f"{name}_exact_{winner.lower()}",
            )
        )
    for j in range(4):
        alternate = NAMES[f"omit_{j + 1}"]
        lines.append(
            theorem(
                f"{alternate}_retained_exact",
                f"SameExcept {j} pond_grating_base_world {alternate}_world",
            )
        )
        base_option = list(OPTIONS).index(EXPECTED["base"])
        lines.append(
            theorem(
                f"{alternate}_omission_disagreement",
                f"¬ (Above pond_grating_base_world {base_option} ↔ Above {alternate}_world {base_option})",
            )
        )
    return lines


def fixed_witness(world: str, obs: str) -> str:
    return f"""by
  constructor
  · decide
  · decide
  · decide
  · decide
  · decide
  · decide
  · decide
  · show ∀ j : Fin 4,
      BandAt ({obs}.park j).left {EXACT_SCALE} ({world}.park j).left ∧
      BandAt ({obs}.park j).right {EXACT_SCALE} ({world}.park j).right ∧
      BandAt ({obs}.park j).near {EXACT_SCALE} ({world}.park j).near ∧
      BandAt ({obs}.park j).far {EXACT_SCALE} ({world}.park j).far
    decide"""


def support_proofs(
    options: dict[str, str], _answers: dict[str, str], evidence: Record
) -> list[str]:
    if options != OPTIONS:
        raise ValueError("The question options are detached from the four hatches.")
    cases = [
        (name, evidence["readings"][key], EXPECTED[key], False)
        for key, name in NAMES.items()
    ]
    cases.append(("pond_grating_straight", evidence["base"], "C", True))
    lines = []
    for name, reading, winner, straight in cases:
        o, w = name + "_obs", name + "_world"
        lines.append(f"def {o} : Observation := {observed(reading, straight)}")
        lines.append(theorem(f"{name}_optical_cert", f"OpticalCertificate {o}"))
        lines.append(theorem(f"{name}_floor_cert", f"PropagationCertificate {o}"))
        lines.append(
            theorem(
                f"{name}_admitted", f"Seen {o} {EXACT_SCALE} {w}", fixed_witness(w, o)
            )
        )
        lines.append(
            theorem(
                f"{name}_slope_bounds",
                f"∀ s : Int, ∀ v : World, 0 < s → Seen {o} s v → BandAt {o}.slope s v.slope",
                f"fun s v hs seen => opticalSlope {o} s v hs seen {name}_optical_cert",
            )
        )
        proof = (
            f"fun s v hs seen => floorBand {o} s v hs seen "
            f"({name}_slope_bounds s v hs seen) {name}_floor_cert"
        )
        lines.append(
            theorem(
                f"{name}_floor_bounds",
                f"∀ s : Int, ∀ v : World, 0 < s → Seen {o} s v → BandAt {o}.floorX s v.floorX",
                proof,
            )
        )
        for j, letter in enumerate(OPTIONS):
            kind = "inside" if letter == winner else "outside"
            quant = "InsideCertificate" if letter == winner else "SeparateCertificate"
            cert = f"{name}_cert_{letter.lower()}"
            lines.extend(
                [
                    theorem(cert, f"{quant} {o} {j}"),
                    theorem(
                        option_name(name, letter),
                        f"∀ s : Int, ∀ v : World, 0 < s → Seen {o} s v → {target('v', letter, winner)}",
                        f"fun s v hs seen => {kind} {o} s v {j} hs seen ({name}_floor_bounds s v hs seen) {cert}",
                    ),
                ]
            )
        lines.append(
            theorem(
                f"{name}_source",
                f"∀ s : Int, ∀ v : World, 0 < s → Seen {o} s v → {target('v', winner, winner)}",
                option_name(name, winner),
            )
        )
    return lines


def labels(world: Record) -> dict[str, str]:
    return {
        variant: world["layout"]["worlds"][key]["world_answer"]
        for variant, key in (("base", "base"), ("twin", "omit_1"))
    }


RECIPE = Recipe(
    QUERY,
    "pond_grating",
    source,
    exact_proofs,
    check_geometry,
    labels,
    option_proofs=support_proofs,
    lean_sources=Path(__file__).parents[1] / "lean",
)

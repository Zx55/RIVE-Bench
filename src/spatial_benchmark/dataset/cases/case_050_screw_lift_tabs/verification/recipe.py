"""Bind the photographed pitch, starts and swept tab guards to the pinned Lean checker."""

from fractions import Fraction
from math import asin, ceil, degrees, floor, hypot, isclose
from pathlib import Path

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.dataset.packets.originals import image_path, original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe

from spatial_benchmark.dataset.cases.case_050_screw_lift_tabs.geometry import (
    OPTIONS,
    Record,
    audit,
)
from spatial_benchmark.dataset.cases.case_050_screw_lift_tabs.layout import (
    ARM_OUTER_END,
    AXLE_RADIUS,
    BODY_THREADED_LENGTH,
    CORE,
    NOSE_THICKNESS,
    QUERY,
    SUPPORT_RADIUS,
    TWIN,
    WORLD_NAMES,
    layout,
    role_state,
)
from spatial_benchmark.dataset.cases.case_050_screw_lift_tabs.screw import (
    radius_surface,
    surface_radius,
    wax_profile,
)
from .rgb import read_packet

PREFIX = "screw_lift_tabs"
STATES = {"base": "base", "twin": TWIN}
STATES.update({name: name for name in WORLD_NAMES if name not in STATES.values()})
STATE_ANSWER = "AC"
PLAN_PIXELS_PER_MM = Fraction(760, 970)
BODY_NUT_ENGAGEMENT_M = 0.24
RADIUS_PAD_M = 0.001
GEOMETRY = [
    "The fitted cap conceals the continuation into a covered coaxial guide. Axial pitch comes from a physical, phase-registered cross section across constant azimuth.",
    "The unhanded straight lead-in channels share the mouths of the corresponding uniform working starts. The matched nut leads both handed alternatives along their calibrated rising direction.",
    "Each side survey includes a real exposed parked spherical roller and backed height rule. Orthographic view preserves linear comparisons in height. The installed plan is axial.",
    "The side gauge uses the same pad and bridge as the installed seat. The fixed label and holder lie outboard of the roller's entire swing envelope.",
]


def signs_and_part_support(world: Record) -> None:
    n = len(world["end_starts_azimuths_deg"])
    pitch = world["thread_pitch_m"]
    sense = world["rising_turn_sign"]
    lead = n * pitch
    full = BODY_THREADED_LENGTH - NOSE_THICKNESS - 0.025
    if full <= lead / 2 + BODY_NUT_ENGAGEMENT_M + 0.06:
        raise ValueError("The threaded body cannot sustain continuous nut support.")
    if sense not in (-1, 1) or n not in (1, 3) or pitch <= 0:
        raise ValueError("Invalid engagement count, sign or pitch.")
    for turn in range(0, 181, 9):
        axial_start = -0.082
        displaced_z = axial_start - lead * turn / 360
        for phase in range(0, 360, 11):
            a = surface_radius(phase, axial_start, world)
            b = surface_radius(phase - sense * turn, displaced_z, world)
            if not isclose(a, b, abs_tol=1e-11):
                raise ValueError(
                    "The nut flank cannot stay engaged in the raising traverse."
                )
    radius, swing = world["roller_radius_m"], world["roller_swing_radius_m"]
    if degrees(asin(radius / swing)) >= 2 or SUPPORT_RADIUS <= swing + radius:
        raise ValueError("A fixed attachment is too close to the roller.")
    for label, tab in world["tabs"].items():
        r_min, r_max = tab["radius"]
        # Account for the finite-width arm and bevel, and for the inscribed
        # five-to-six-sided cylindrical chord approximation on the sector.
        r_inner = r_min * 0.999
        if not hypot(ARM_OUTER_END, 0.030) + 0.006 < r_inner < swing < r_max:
            raise ValueError(f"The finite tab {label} crosses the handle body.")
        # An axle contact at radius >= r_inner can be transferred along the
        # same radial ray in the stop to tangency near the roller orbit.
        # The explicit ratio and small-angle chord factor are conservative.
        if AXLE_RADIUS * swing / r_inner * 1.01 >= radius - RADIUS_PAD_M:
            raise ValueError("The axle could hit a tab before the roller.")


def validate_scene(authored: Record, render: Record) -> list[str]:
    if (
        authored != layout()
        or authored != render["authored_layout"]
        or render["stage"] != "dressed"
    ):
        raise ValueError("The Blender scene differs from the frozen screw geometry.")
    for name, node in authored["worlds"].items():
        signs_and_part_support(node)
        model = render["helix_receipts"][name]
        v, f = radius_surface(node, 0, -BODY_THREADED_LENGTH)
        if model["mesh_vertices"] != len(v) or model["mesh_quad_faces"] != len(f):
            raise ValueError(
                "The shaped helix does not match the actual threaded span."
            )
    for capture in render["captures"]:
        role, name = role_state(capture["variant"], capture["view"])
        proof = capture["findings"]
        node = authored["worlds"][name]
        if (
            (role, name) != (proof["role"], proof["world"])
            or proof["device"] != "CPU"
            or proof["engine"] != "CYCLES"
            or proof["size_px"] != [1520, 1120]
            or not proof["orthographic"]
        ):
            raise ValueError("Expected true-orthographic native CPU captures.")
        if role == 1 and proof["wax_edge_m"] != [list(p) for p in wax_profile(node)]:
            raise ValueError(
                "The captured wax section deviates from its helix profile."
            )
        if role == 2 and (
            proof["exposed_depth_m"] != NOSE_THICKNESS
            or not proof["hand_neutral_entry"]
            or len(proof["mouth_xyz"]) != len(node["end_starts_azimuths_deg"])
        ):
            raise ValueError(
                "The prepared shaft end exposes a different machine state."
            )
        if role == 3 and (
            proof["axis_sign"] != node["rising_turn_sign"]
            or proof["roller_radius"] != node["roller_radius_m"]
        ):
            raise ValueError("The depicted plan turning frame is displaced.")
        if role >= 3:
            for letter, tab in proof["tabs"].items():
                physical = node["tabs"][letter]
                if (
                    tab["bounds_height"] != physical["height"]
                    or [tab["inside"], tab["outside"]] != physical["radius"]
                    or tab["span_deg"] != physical["halfspan_deg"]
                ):
                    raise ValueError(
                        f"The photographed {letter} tab differs from the tested tab."
                    )
    return GEOMETRY


def labels(render: Record) -> dict[str, str]:
    expected = audit()
    return {k: expected[STATES[k]]["answer"] for k in ("base", "twin")}


def mm(value: float) -> int:
    return round(value * 1000)


def world_data(node: Record) -> Record:
    angle, radius, swing = (
        node["rising_turn_sign"],
        mm(node["roller_radius_m"]),
        mm(node["roller_swing_radius_m"]),
    )
    tabs = {}
    for label, tab in node["tabs"].items():
        radial = [
            PLAN_PIXELS_PER_MM * mm(r)
            for r in [tab["radius"][0], SUPPORT_RADIUS + 0.003]
        ]
        tabs[label] = [
            tab["clockwise_center_deg"],
            tab["halfspan_deg"],
            *radial,
            *map(mm, tab["height"]),
        ]
    return {
        "pitch": mm(node["thread_pitch_m"]),
        "starts": len(node["end_starts_azimuths_deg"]),
        "clockwise": angle == -1,
        "radius": radius,
        "swing": PLAN_PIXELS_PER_MM * swing,
        "tabs": tabs,
    }


def corners(v: int | Fraction) -> list[int]:
    return [floor(v), ceil(v)]


def point_bands(info: Record) -> Record:
    sense = 1 if info["clockwise"] else -1
    return {
        "pitch": corners(info["pitch"]),
        "starts": info["starts"],
        "clockwise": info["clockwise"],
        "radius": corners(info["radius"]),
        "swing": corners(info["swing"]),
        "tabs": {
            key: [corners(sense * row[0]), *map(corners, row[1:])]
            for key, row in info["tabs"].items()
        },
    }


def source_bands(x: Record) -> Record:
    props = {}
    for photo in ("elevation_ab", "elevation_cd"):
        for letter, tab in x[photo]["tabs"].items():
            plan = x["plan"]["tabs"][letter]
            props[letter] = [
                plan["angle_deg"],
                plan["halfspan_deg"],
                plan["radial_inner_px"],
                plan["radial_outer_px"],
                tab["bottom_mm"],
                tab["top_mm"],
            ]
    rs = [x[f"elevation_{row}"]["roller_radius_mm"] for row in ("ab", "cd")]
    r = [max(a[0] for a in rs), min(a[1] for a in rs)]
    if r[0] <= 0 or r[0] > r[1]:
        raise ValueError("The side charts disagree on the physical roller.")
    return {
        "pitch": x["wax"]["pitch_mm"],
        "starts": x["end"]["starts"],
        "clockwise": x["plan"]["clockwise"],
        "radius": r,
        "swing": x["plan"]["swing_px"],
        "tabs": props,
    }


def reach(lift: list[Fraction], turn: list[int]) -> list[Fraction]:
    values = [n * t for n in lift for t in turn]
    return [min(values), max(values)]


def certify_bands(data: Record) -> Record:
    lift = [Fraction(data["starts"] * p, 360) for p in data["pitch"]]
    r, rho = data["radius"], data["swing"]
    cases = {}
    for letter, (angle, span, ri, ro, floor_z, ceil_z) in data["tabs"].items():
        swept_mid = reach(lift, angle)
        guarantees = [floor_z[1] - r[0], ceil_z[0] + r[0]]
        vertical_margin = min(
            swept_mid[0] - guarantees[0], guarantees[1] - swept_mid[1]
        )
        possible = [floor_z[0] - r[1] - 1, ceil_z[1] + r[1] + 1]
        center_hit = (
            0 <= angle[0] <= angle[1] <= 180
            and ri[1] < rho[0]
            and rho[1] < ro[0]
            and vertical_margin >= 0
        )
        three = {}
        for alias in (-360, 0, 360):
            entire = [angle[0] + alias - span[1] - 2, angle[1] + alias + span[1] + 2]
            angle_gap = max(-entire[1], entire[0] - 180)
            envelope = reach(lift, entire)
            height_gap = max(possible[0] - envelope[1], envelope[0] - possible[1])
            three[str(alias)] = {
                "turn_interval_deg": entire,
                "exclusion": "angle"
                if angle_gap > 0
                else "vertical"
                if height_gap > 0
                else None,
                "angular_gap_deg": angle_gap,
                "sweep_height_mm": list(map(float, envelope)),
                "vertical_gap_mm": float(height_gap),
            }
        exclusion = all(branch["exclusion"] for branch in three.values())
        if exclusion == center_hit:
            raise ValueError(
                f"The measured bands do not decide contact with tab {letter}: {three}."
            )
        cases[letter] = {
            "touch": center_hit,
            "vertical_witness_guard_mm": float(vertical_margin) if center_hit else None,
            "radial_witness_guard_px": min(rho[0] - ri[1], ro[0] - rho[1])
            if center_hit
            else None,
            "center_height_mm": list(map(float, swept_mid)),
            "angular_aliases": three,
        }
    return {
        "answer": "".join(key for key, row in cases.items() if row["touch"]),
        "option_verdicts": cases,
    }


def source(root: Path, authored: Record, render: Record) -> Record:
    by_id = {(row["variant"], row["view"]): row for row in render["captures"]}
    records = {}
    for name, inputs in original_images(root).items():
        if [row["view"] for row in inputs] != list(CORE):
            raise ValueError("The five registered original roles changed order.")
        records[name] = {}
        for row in inputs:
            captured = by_id[name, row["view"]]
            if captured["sha256"] != row["sha256"]:
                raise ValueError("The source original lost its matching camera hash.")
            records[name][row["view"]] = (
                image_path(root, row["path"]),
                captured["findings"],
            )
    controls = root / "private/control-originals"
    if controls.is_dir():
        for row in render["captures"]:
            if row["view"] in CORE:
                continue
            name, role = (row["findings"][key] for key in ("world", "role"))
            path = controls / name / f"{role:02d}.png"
            if sha(path.read_bytes()) != row["sha256"]:
                raise ValueError("An alternative original changed bytes.")
            records.setdefault(name, {})[role] = (path, row["findings"])
    truth = audit()
    readings = {}
    for name, values in records.items():
        paths = {i: p for i, (p, _) in values.items()}
        findings = {i: f for i, (_, f) in values.items()}
        readings[name] = {}
        for px in (2, 3):
            decoded = read_packet(paths, findings, px)
            bands = source_bands(decoded)
            proof = certify_bands(bands)
            if proof["answer"] != truth[STATES[name]]["answer"]:
                raise ValueError(
                    "The bound camera geometry differs from the exact answer."
                )
            readings[name][f"within_{px}px"] = {
                "measured": decoded,
                "band": bands,
                **proof,
            }
    return {
        "assumptions": GEOMETRY
        + [
            "Near-orthographic wax/end shots use a photographed ruler or an entirely visible annular sampling strip. Search origins locate the appropriate physical parts and never fix the observed pitch or count.",
            "Angles and radial ratios come from the axial plan. Its circular chart uses arbitrary common plan-pixel units for bearings and radial comparisons. Two side charts add independently measured physical millimetres.",
            "At a tab's mid-angle the roller can touch a vertical edge on the actual radial slice. Any other contact must satisfy all necessary angular and vertical guards. An added 1 mm vertical tolerance and 2 degree angular tolerance cover rational refinement at any interior real turn angle.",
        ],
        "readings": readings,
    }


def pair(items: list[str]) -> str:
    return "⟨" + ", ".join(items) + "⟩"


def vec(items: list[str]) -> str:
    return "(fun i => #v[" + ", ".join(items) + "].get i)"


def term(data: Record, world: bool) -> str:
    sense = str(data["clockwise"]).lower()
    if world:
        units = 970
        vals = [
            str(units),
            str(data["pitch"] * units),
            str(data["starts"]),
            sense,
            str(data["radius"] * units),
            str(data["swing"] * units),
            vec(
                [
                    pair([str(v * units) for v in data["tabs"][letter]])
                    for letter in OPTIONS
                ]
            ),
        ]
    else:

        def interval(xs: list[int]) -> str:
            return pair([str(v) for v in xs])

        vals = [
            interval(data["pitch"]),
            str(data["starts"]),
            sense,
            interval(data["radius"]),
            interval(data["swing"]),
            vec(
                [
                    pair([interval(c) for c in data["tabs"][letter]])
                    for letter in OPTIONS
                ]
            ),
        ]
    return pair(vals)


def conjunction(goals: list[str]) -> str:
    return " ∧ ".join(f"({goal})" for goal in goals)


def claim(contact: str, i: int, yes: bool) -> str:
    text = f"{contact} {i}"
    return text if yes else "¬ " + text


def guards(lines: list[str], stem: str, evidence: str, answer: str) -> None:
    for i, option in enumerate(OPTIONS):
        op = "guardedIn" if option in answer else "guardedOut"
        lines.append(
            theorem(
                f"{stem}_{option.lower()}_guard", f"{op} {evidence} {i}", "by decide"
            )
        )


def emit_world(
    authored: Record, archived: dict[str, str], _report: Record
) -> list[str]:
    lines = [
        "open ScrewLift",
        "set_option maxRecDepth 4096",
        "set_option maxHeartbeats 2000000",
    ]
    truth = audit()
    for name, state in STATES.items():
        row = world_data(authored["worlds"][state])
        answer = certify_bands(point_bands(row))["answer"]
        if answer != truth[state]["answer"] or (
            name in archived and archived[name] != answer
        ):
            raise ValueError(f"Computed exact world verdict differs for {name}.")
        stem = f"{PREFIX}_{name}"
        exact, bands = stem + "_world", stem + "_world_bands"
        lines.extend(
            [
                f"def {exact} : World := {term(row, world=True)}",
                f"def {bands} : Evidence := {term(point_bands(row), world=False)}",
                theorem(stem + "_world_geometry", f"Physical {exact}", "by decide"),
                theorem(
                    stem + "_world_inside_bands", f"Admits {bands} {exact}", "by decide"
                ),
            ]
        )
        guards(lines, stem + "_world", bands, answer)
        here = f"midpointHit {exact}"
        answers = [claim(here, i, a in answer) for i, a in enumerate(OPTIONS)]
        lines.append(theorem(stem + "_gt", conjunction(answers), "by decide"))
        for i, a in enumerate(OPTIONS):
            pred = claim("contact", i, a in answer)
            fn = "certifyIn" if a in answer else "certifyOut"
            lines.append(
                theorem(
                    f"{stem}_world_{a.lower()}",
                    f"∀ contact, ModelsContact {exact} contact → {pred}",
                    f"fun _ h => {fn} {stem}_world_inside_bands h {stem}_world_{a.lower()}_guard",
                )
            )
    return lines


def emit_source(
    options: dict[str, str], _archive: dict[str, str], report: Record
) -> list[str]:
    if options != OPTIONS:
        raise ValueError("The four individual finite-tab claims changed wording.")
    lines = []
    for name, measures in report["readings"].items():
        exact = f"{PREFIX}_{name}_world"
        geometry = f"{PREFIX}_{name}_world_geometry"
        for photo, measures_i in measures.items():
            stem = f"{PREFIX}_{name}" + ("_px2" if photo == "within_2px" else "")
            evidence = stem + "_rgb"
            answer = measures_i["answer"]
            consistent = stem + "_admitted"
            lines.extend(
                [
                    f"def {evidence} : Evidence := {term(measures_i['band'], world=False)}",
                    theorem(consistent, f"Admits {evidence} {exact}", "by decide"),
                    theorem(
                        stem + "_exists",
                        f"∃ w contact, Physical w ∧ Admits {evidence} w ∧ ModelsContact w contact",
                        pair(
                            [
                                exact,
                                f"midpointHit {exact}",
                                geometry,
                                consistent,
                                f"midpointModel {geometry}",
                            ]
                        ),
                    ),
                ]
            )
            guards(lines, stem, evidence, answer)
            goals, verdicts = [], []
            setup = f"∀ w contact, Admits {evidence} w → ModelsContact w contact → "
            for i, a in enumerate(OPTIONS):
                name_i = option_name(stem, a)
                pred = claim("contact", i, a in answer)
                fn = "certifyIn" if a in answer else "certifyOut"
                lines.append(
                    theorem(
                        name_i,
                        setup + pred,
                        f"fun _ _ obs h => {fn} obs h {stem}_{a.lower()}_guard",
                    )
                )
                goals.append(pred)
                verdicts.append(f"{name_i} w contact obs h")
            lines.append(
                theorem(
                    stem + "_source",
                    setup + conjunction(goals),
                    "fun w contact obs h => " + pair(verdicts),
                )
            )
    if "base" in report["readings"]:
        for skip in range(1, 6):
            name = "twin" if skip == 5 else f"omit_{skip}"
            if name not in report["readings"]:
                continue
            for width in ("_px2", ""):
                low = f"{PREFIX}_base{width}_rgb"
                high = f"{PREFIX}_{name}{width}_rgb"
                stem = f"{PREFIX}_{name}{width}"
                h = stem + "_held_roles"
                lines.append(theorem(h, f"heldRoles {skip} {low} {high}", "by decide"))
                pick, real_yes = (
                    (1, False),
                    (1, False),
                    (3, False),
                    (1, False),
                    (2, True),
                )[skip - 1]
                first, second = f"{PREFIX}_base_world", f"{PREFIX}_{name}_world"
                lines.append(
                    theorem(
                        stem + "_held_source_underdetermines",
                        f"∃ a b, Admits {low} a ∧ Admits {high} b ∧ heldRoles {skip} {low} {high} ∧ "
                        f"{claim('midpointHit a', pick, real_yes)} ∧ {claim('midpointHit b', pick, not real_yes)}",
                        pair(
                            [
                                first,
                                second,
                                f"{PREFIX}_base{width}_admitted",
                                stem + "_admitted",
                                h,
                                "by decide",
                                "by decide",
                            ]
                        ),
                    )
                )
    return lines


RECIPE = Recipe(
    QUERY,
    PREFIX,
    source,
    emit_world,
    validate_scene,
    labels,
    option_proofs=emit_source,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
    multiple_select=True,
)

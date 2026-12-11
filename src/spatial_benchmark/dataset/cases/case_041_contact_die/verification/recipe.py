"""Check this cube fixture through the shared case scene and Lean packet builders."""

from pathlib import Path

from spatial_benchmark.dataset.packets.originals import image_path, original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe

from spatial_benchmark.dataset.cases.case_041_contact_die.geometry import track
from spatial_benchmark.dataset.cases.case_041_contact_die.layout import (
    OPTIONS,
    QUERY,
    SOURCES,
    geometry,
    view_role,
)
from .metrics import exact_world, linkages
from .rgb import read_packet

PREFIX = "contact_die"
STATES = {"base": "base", "twin": "omit_7"}


def check_geometry(layout, rendered):
    if (
        rendered["authored_layout"] != layout
        or layout != geometry()
        or rendered["stage"] != "dressed"
    ):
        raise ValueError("Capture and authoring geometries differ.")
    sweep = rendered["sweep"]
    if (
        not sweep["recessed_other_members"]
        or not sweep["probe_frame_raised_in_motion"]
        or sweep["gate_active_lateral_clear_mm"] <= 3
        or sweep["max_body_height_mm"] >= 85
    ):
        raise ValueError("The rolling envelope is obstructed on the chosen channel.")
    for capture in rendered["captures"]:
        role, state = view_role(capture["variant"], capture["view"])
        found = capture["findings"]
        expected = layout["worlds"][state]
        observed = found["witnesses"]
        if (
            found["role"] != role
            or found["authored_state"] != state
            or found["size_px"] != [1536, 1260]
            or found["camera_type"] != "ORTHO"
        ):
            raise ValueError(
                "Capture identity, size, or calibrated projection is inconsistent."
            )
        if role in (1, 2):
            if (
                not observed["start_body_unchanged"]
                or [p["body"] for p in observed["copper"]] != expected["copper"]
                or any(p["radius_m"] != 0.0061 for p in observed["copper"])
            ):
                raise ValueError(
                    "A starter view does not contain the actual evaluated brass inlays."
                )
        elif role == 3:
            cells, joints = track(expected["routes"])
            if (
                set(map(tuple, observed["cells"])) != cells
                or {frozenset(map(tuple, j["edge"])) for j in observed["joints"]}
                != joints
                or any(
                    j["type"] != "recessed keyed swivel joint"
                    for j in observed["joints"]
                )
            ):
                raise ValueError(
                    "Overview shows joints inconsistent with the physical guide bed."
                )
        elif role == 4:
            closed = expected["routes"][1 - expected["active_route"]][0]
            if not observed["mounted"] or observed["blocked_step"] != (
                [1, 0] if closed == "E" else [0, 1]
            ):
                raise ValueError("In-service selector is mounted in the wrong slot.")
        elif role == 5:
            match = {p["label"]: p["dock_reference"] for p in observed["probe_centers"]}
            if (
                not observed["dock_empty"]
                or not observed["retracted_during_tip"]
                or match != expected["probes"]
            ):
                raise ValueError(
                    "Indexed plunger centers disagree with the empty docking chart."
                )
        elif role == 6 and not observed["not_attached_to_guide_bed"]:
            raise ValueError("Supplementary photograph exposes the operative selector.")
        elif role == 7 and observed["probe_turn"] != expected["probe_turn"]:
            raise ValueError(
                "The mounted keeper does not bind to its actual comb orientation."
            )
    return [
        "Pale strips are recessed edge pivots joining square bearing tiles. The open route preserves the die footprint along each pivot axis and all members remain below it.",
        "The mounted stop stays at least 3.5 mm outside the parallel open-route sweep. It occupies part of the resting cell beyond the other pivot, so that tip cannot complete.",
        "Both calibrated starter views show one unchanged cube. The plunger frame is retracted during motion and its photographed dock is empty.",
    ]


def labels(rendered):
    layout = rendered["authored_layout"]
    return {
        variant: exact_world(layout["worlds"][name], layout)["answer"]
        for variant, name in STATES.items()
    }


def source(root, layout, world):
    readings = {}
    for variant, entries in original_images(root).items():
        if [row["view"] for row in entries] != list(SOURCES):
            raise ValueError("The source checker requires the six reviewed core roles.")
        paths = {row["view"]: image_path(root, row["path"]) for row in entries}
        record = {}
        for tolerance in (2, 3):
            read = read_packet(paths, tolerance)
            checked = linkages(read)
            expected = exact_world(layout["worlds"][STATES[variant]], layout, checked)
            if (
                expected["answer"] != checked["answer"]
                or expected["trace"] != read["trace"]
            ):
                raise ValueError(
                    f"Source and exact initial die state disagree for {variant}."
                )
            record[f"within_{tolerance}px"] = read | checked
        readings[variant] = record
    return {"readings": readings}


def fin(values):
    return "(fun i => #v[" + ", ".join(values) + "].get i)"


def ints(values):
    return fin(list(map(str, values)))


def band(pair):
    return f"⟨{pair[0]}, {pair[1]}⟩"


def point_box(pairs):
    return fin(list(map(band, pairs)))


def list_ids(values):
    return "[" + ", ".join(map(str, values)) + "]"


def chart(rec):
    pairs = ", ".join(f"({a},{b})" for a, b in rec["bed"]["edges"])
    return f"⟨[{pairs}], {rec['selector']['blocked_cell']}⟩"


def exact_disc(pad):
    return f"⟨{ints(pad['coord'])}, {pad['radius']}⟩"


def seen_disc(pad):
    return f"⟨{point_box(pad['coord'])}, {band(pad['radius'])}⟩"


def nodes(pads, encode):
    def face(row):
        if len(row) > 3:
            raise ValueError("The certified atlas allows three measured pads per face.")
        data = [f"some ({encode(value)})" for value in row] + ["none"] * (3 - len(row))
        return fin(data)

    return fin([face(row) for row in pads])


def world_term(world):
    return f"⟨1, {list_ids(world['trace'])}, {fin(list(map(exact_disc, world['probes'])))}, {nodes(world['pads'], exact_disc)}⟩"


def evidence(rec):
    return f"⟨{chart(rec)}, {fin([seen_disc(rec['probes'][k]) for k in OPTIONS])}, {nodes(rec['face_boxes'], seen_disc)}⟩"


def conjunction(goals):
    return " ∧ ".join(f"({goal})" for goal in goals)


def target(world, option, value):
    expr = f"touches {world} {option}"
    return expr if value else f"¬ {expr}"


def world_verdicts(layout, archived, report):
    output = [
        "open ContactDie",
        "set_option maxHeartbeats 0",
        "set_option maxRecDepth 4096",
    ]
    states = STATES | {
        name: name for name in layout["worlds"] if name.startswith("omit_")
    }
    for variant, state in states.items():
        src = report["readings"].get(variant, {}).get("within_3px")
        actual = exact_world(layout["worlds"][state], layout, src)
        stem = f"{PREFIX}_{variant}"
        w = f"{stem}_world"
        output.append(f"def {w} : World := {world_term(actual)}")
        goals = [target(w, i, k in actual["answer"]) for i, k in enumerate(OPTIONS)]
        names = [f"{stem}_world_{k.lower()}" for k in OPTIONS]
        output.extend(
            theorem(name, goal, "by decide")
            for name, goal in zip(names, goals, strict=True)
        )
        output.append(
            theorem(f"{stem}_gt", conjunction(goals), "⟨" + ", ".join(names) + "⟩")
        )
        if variant in archived and actual["answer"] != archived[variant]:
            raise ValueError("Archived label differs from the exact contact proof.")
    return output


def prove_option(name, data, trace, forced, option, idx, row):
    f = row["face"]
    t = f"(transport {trace})"
    goal = target("other", idx, row["touches"])
    header = [
        "by",
        "  intro other seen",
        f"  have trace_eq := forcedUnique {forced} seen.route",
        f"  have face : chooseFace {t} (probeAxis {idx}) = some {f} := by decide",
        f"  have within := pullContains ({data}.probes {idx}) other.scale (other.probes {idx}) {t} (seen.probes {idx})",
        "  unfold touches",
        "  rw [trace_eq, face]",
    ]
    pb = f"(transported {t} ({data}.probes {idx}))"
    ps = f"(⟨pull {t} (other.probes {idx}).xyz, (other.probes {idx}).radius⟩ : Disc)"
    if row["touches"]:
        k = row["witness"]
        header.extend(
            [
                f"  apply onePad {ps} (other.pads {f}) {k}",
                f"  exact nearPadHits {pb} ({data}.pads {f} {k}) {ps} (other.pads {f} {k}) other.scale seen.positive within (seen.pads {f} {k}) (by decide)",
            ]
        )
    else:
        header.append(f"  apply noPads {ps} (other.pads {f})")
        header.extend(
            f"  · exact farPadMisses {pb} ({data}.pads {f} {k}) {ps} (other.pads {f} {k}) other.scale seen.positive within (seen.pads {f} {k}) (by decide)"
            for k in range(3)
        )
    return theorem(
        option_name(name, option),
        f"∀ other, Admits {data} other → {goal}",
        "\n".join(header),
    )


def source_verdicts(options, archived, report):
    if options != OPTIONS:
        raise ValueError("Contact option semantics changed.")
    output = []
    for variant, readings in report["readings"].items():
        for tolerance in (2, 3):
            rec = readings[f"within_{tolerance}px"]
            main = f"{PREFIX}_{variant}"
            stem = main if tolerance == 3 else main + "_px2"
            data = f"{stem}_evidence"
            trace = f"{stem}_trace"
            forced = f"{stem}_forced"
            pictured = f"{main}_world"
            gate = rec["selector"]
            output.extend(
                [
                    f"def {data} : Evidence := {evidence(rec)}",
                    f"def {trace} : List Cell := {list_ids(rec['trace'])}",
                    theorem(
                        f"{stem}_gate",
                        "SelectorReceipt "
                        + band(gate["confirmed_solid_um"])
                        + " "
                        + band(gate["footprint_um"]),
                        "by decide",
                    ),
                    theorem(forced, f"Forced {data}.chart 0 0 {trace}", "by decide"),
                    theorem(
                        f"{stem}_unique",
                        f"∀ other, Follow {data}.chart 0 0 other → other = {trace}",
                        f"fun _ legal => forcedUnique {forced} legal",
                    ),
                    theorem(
                        f"{stem}_pose",
                        f"∀ other, Follow {data}.chart 0 0 other → transport other = transport {trace}",
                        f"fun other legal => congrArg transport ({stem}_unique other legal)",
                    ),
                    theorem(
                        f"{stem}_compatible",
                        f"Admits {data} {pictured}",
                        f"⟨by decide, forcedFits {forced}, by decide, by decide⟩",
                    ),
                    theorem(
                        f"{stem}_exists",
                        f"∃ w, Admits {data} w",
                        f"⟨{pictured}, {stem}_compatible⟩",
                    ),
                ]
            )
            names = []
            goals = []
            for idx, (k, row) in enumerate(rec["answers"].items()):
                output.append(prove_option(stem, data, trace, forced, k, idx, row))
                names.append(option_name(stem, k))
                goals.append(target("other", idx, row["touches"]))
            terms = ", ".join(f"{n} other seen" for n in names)
            output.append(
                theorem(
                    f"{stem}_source",
                    f"∀ other, Admits {data} other → " + conjunction(goals),
                    f"fun other seen => ⟨{terms}⟩",
                )
            )
    return output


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

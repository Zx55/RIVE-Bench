"""Check visible ceramic refit constraints and registered paint seam intervals."""

from itertools import pairwise, permutations
from pathlib import Path

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.dataset.packets.originals import image_path, original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import interval, theorem
from spatial_benchmark.verification.recipe import Recipe

from spatial_benchmark.dataset.cases.case_061_ceramic_sign_refit.geometry import (
    OPTIONS,
    PARTS,
    Record,
    audit,
    boundary,
    feasibility,
)
from spatial_benchmark.dataset.cases.case_061_ceramic_sign_refit.layout import (
    CORE,
    QUERY,
    TWIN,
    WORLD_NAMES,
    layout,
    role_state,
)
from .rgb import SCALE, read_packet

PREFIX = "ceramic_refit"
STATES = {"base": "base", "twin": TWIN} | {
    w: w for w in WORLD_NAMES if w not in ("base", TWIN)
}
NOTES = [
    "The glazed piece silhouettes share their width and their rigid lower and upper datums. The red rail and the notch orient the photographs with the same physical top. An off-center square bore and distinct round bore resolve the signed reversal and piece identity.",
    "Rear positive-depth lip and shelf observations give all categorical stations. The evaluated rendered first hits on ceramic shelf, solid backing and the unoccluded empty bed check the finite part surfaces. Matching widths and depths are feasible while the end shoe is slid out.",
    "The letter labels identify four independent glazed strokes. The camera reader uses visible ceramic edges, samples the actual teal strip within 3 mm of each seam, and includes slope, scale and RGB allowances in both edge intervals. The photograph records of separate strokes are checked for far wider inter-row gaps than their worst interior excursions.",
    "Assembling the four intact faces with the notch up forces one physical order. Once assembled, continuous painted support on one lettered track is equivalent to overlap of its closed paint intervals at all five transverse seam planes.",
]


def validate(authored: Record, native: Record) -> list[str]:
    if (
        authored != layout()
        or native["authored_layout"] != authored
        or native["stage"] != "dressed"
    ):
        raise ValueError(
            "The rendered arrangement differs from the registered ceramic layout."
        )
    data = audit()
    for row in native["captures"]:
        info = row["findings"]
        role, state = role_state(row["variant"], row["view"])
        scene = authored["worlds"][state]
        if (
            (role, state) != (info["role"], info["world"])
            or info["device"] != "CPU"
            or info["engine"] != "CYCLES"
            or info["size_px"] != [1810, 1210]
            or feasibility(scene) != data[state]["interface"]
        ):
            raise ValueError("Unexpected crop, renderer or finite backing geometry.")
        for key, body in info["bodies"].items():
            dims = [
                scene["front_thickness"],
                scene["front_thickness"] + scene["back_thickness"],
            ]
            if body["depth_mm"] != dims:
                raise ValueError(
                    "The rear and glazed captures no longer show the same thicknesses."
                )
            if key in PARTS and (
                body["through_holes"]["square"]["mm"] != scene["common_key"]
                or body["through_holes"]["round"]["mm"] != scene["id_round_hole"][key]
            ):
                raise ValueError(
                    "A flipped fragment does not carry the same real through-holes."
                )
        for hit in info["first_hits"]:
            name = hit["hit_object"]
            depth = hit["top_distance_mm"]
            if hit["side"] == "recess" and hit["expected"]:
                good = (
                    name.startswith("Glazed ceramic slab")
                    and abs(depth - scene["back_thickness"]) < 0.02
                )
            elif hit["side"] == "lip" and not hit["expected"]:
                good = (
                    name.startswith("Planar fitted body seat")
                    or name.startswith("Continuous fitted rubber bed")
                ) and depth > 15
            else:
                good = name.startswith("Solid fireclay backing") and abs(depth) < 0.02
            if not good:
                raise ValueError(f"Missing physical depth or visible first hit: {hit}.")
        count = {1: 8, 2: 16, 3: 16}.get(role, 0)
        if len(info["first_hits"]) != count:
            raise ValueError("The rear render omitted a claimed seat witness.")
    return NOTES


def labels(_native: Record) -> dict[str, str]:
    data = audit()
    return {key: data[STATES[key]]["answer"] for key in ("base", "twin")}


def mask(node: Record, profile: str) -> int:
    return sum(1 << j for j in node["profiles"][profile])


def exact(node: Record) -> Record:
    def span(letter: str, bit: int) -> list[int]:
        y = boundary(letter, bit, node)
        h = node["stripe_halfwidth"]
        return [round((y - h) * SCALE), round((y + h) * SCALE)]

    return {
        "fixtures": [mask(node, p) for p in node["fixture"]],
        "pieces": [[mask(node, p) for p in node["part_edges"][key]] for key in PARTS],
        "paint": {
            key: {
                r: [span(r, p) for p in node["face_stripes"][key][r]] for r in OPTIONS
            }
            for key in PARTS
        },
        "terminals": {
            r: [span(r, node[field][r]) for field in ("starts", "ends")]
            for r in OPTIONS
        },
    }


def to_intervals(value: Record | list | int) -> Record | list:
    if isinstance(value, dict):
        return {
            k: to_intervals(v) if k not in ("fixtures", "pieces") else v
            for k, v in value.items()
        }
    if isinstance(value, list):
        return [to_intervals(a) for a in value]
    return [value, value]


def bands(decoded: Record) -> Record:
    rear = decoded["2"] | decoded["3"]
    fixtures = [
        decoded["1"][any_end]["seats"][side]["mask"]
        for any_end, side in (("left_end", "lip"), ("right_end", "recess"))
    ]
    return {
        "fixtures": fixtures,
        "pieces": [
            [rear[k]["seats"][side]["mask"] for side in ("recess", "lip")]
            for k in PARTS
        ],
        "paint": {
            key: {
                r: [
                    decoded["4"][key]["paint"][r][side]["bounds"]
                    for side in ("left", "right")
                ]
                for r in OPTIONS
            }
            for key in PARTS
        },
        "terminals": {
            r: [
                decoded["5"][side + "_end"]["paint"][r][other]["bounds"]
                for side, other in (("left", "right"), ("right", "left"))
            ]
            for r in OPTIONS
        },
    }


def decisions(data: Record) -> Record:
    edges = dict(zip(PARTS, data["pieces"], strict=True))
    left, right = data["fixtures"]
    orders = [
        "".join(o)
        for o in permutations(PARTS)
        if edges[o[0]][0] == left
        and edges[o[-1]][1] == right
        and all(edges[a][1] == edges[b][0] for a, b in pairwise(o))
    ]
    if len(orders) != 1:
        raise ValueError(f"The recorded seats permit {orders}.")
    order = orders[0]
    options = {}
    for r in OPTIONS:
        a, b = data["terminals"][r]
        paint = [data["paint"][j][r] for j in order]
        seams = zip(
            [a, *(u[1] for u in paint)], [*(u[0] for u in paint), b], strict=True
        )
        hits = []
        misses = []
        for c, d in seams:
            hits.append(min(c[1][0] - d[0][1], d[1][0] - c[0][1]))
            misses.append(max(d[0][0] - c[1][1], c[0][0] - d[1][1]))
        present = min(hits) > 0
        witness = max(range(5), key=lambda i: misses[i])
        margin = min(hits) if present else misses[witness]
        if margin <= 0:
            raise ValueError(f"Evidence for {r} crosses an overlap decision boundary.")
        options[r] = {
            "connected": present,
            "witness_seam": None if present else witness,
            "guard_mm": margin / SCALE,
            "hit_guards_mm": [k / SCALE for k in hits],
            "miss_guards_mm": [k / SCALE for k in misses],
        }
    return {
        "order": order,
        "answer": "".join(r for r, details in options.items() if details["connected"]),
        "options": options,
    }


def source(root: Path, _authored: Record, native: Record) -> Record:
    bound = {(r["variant"], r["view"]): r for r in native["captures"]}
    paths = {}
    for name, rows in original_images(root).items():
        if [r["view"] for r in rows] != list(CORE):
            raise ValueError("The five source captures changed scope or order.")
        for row in rows:
            file = bound[name, row["view"]]
            if file["sha256"] != row["sha256"]:
                raise ValueError("A selected original changed its bound capture hash.")
            paths.setdefault(name, {})[row["view"]] = (
                image_path(root, row["path"]),
                file["findings"],
            )
    held = root / "private/control-originals"
    if held.is_dir():
        for capture in native["captures"]:
            if capture["view"] in CORE:
                continue
            info = capture["findings"]
            key, role = info["world"], info["role"]
            file = held / key / f"{role:02d}.png"
            if sha(file.read_bytes()) != capture["sha256"]:
                raise ValueError(
                    "A retained-source control changed its bound capture hash."
                )
            paths.setdefault(key, {})[role] = file, info
    expected = audit()
    result = {}
    for key, row in paths.items():
        target = {role: file for role, (file, _) in row.items()}
        native_facts = {role: facts for role, (_, facts) in row.items()}
        result[key] = {}
        for width in (2, 3):
            rgb = read_packet(target, native_facts, width)
            evidence = bands(rgb)
            geometry = decisions(evidence)
            if (
                geometry["answer"] != expected[STATES[key]]["answer"]
                or geometry["order"] != expected[STATES[key]]["order"]
            ):
                raise ValueError(
                    "The rendered observations disagree with the original arrangement."
                )
            result[key][f"within_{width}px"] = {
                "decoded": rgb,
                "bounds": evidence,
                **geometry,
            }
    return {"assumptions": NOTES, "readings": result}


def pair(args: list[str]) -> str:
    return "⟨" + ", ".join(args) + "⟩"


def vec(args: list[str]) -> str:
    return "(fun i => #v[" + ", ".join(args) + "].get i)"


def term(data: Record, node: Record | None = None) -> str:
    item = interval if node is None else str

    def serialize_painted(stripes: Record) -> str:
        return vec(
            [
                pair([pair([item(a) for a in side]) for side in stripes[r]])
                for r in OPTIONS
            ]
        )

    edge = pair(
        [
            pair(list(map(str, data["fixtures"]))),
            vec([pair(list(map(str, p))) for p in data["pieces"]]),
        ]
    )
    paint = pair(
        [
            vec([serialize_painted(data["paint"][p]) for p in PARTS]),
            serialize_painted(data["terminals"]),
        ]
    )
    if node is None:
        return pair([edge, paint])
    seat = [
        *[
            node[k]
            for k in (
                "tongue_width",
                "slot_clear_width",
                "tongue_depth",
                "pocket_depth",
                "back_thickness",
                "front_thickness",
            )
        ],
        min(b - a for a, b in pairwise(node["slot_stations"])),
    ]
    return pair(["1", edge, paint, pair([str(k * SCALE) for k in seat])])


def pred(w: str, r: int, p: Record) -> str:
    return ("" if p["connected"] else "¬ ") + f"Connected {w} {r}"


def all_of(parts: list[str]) -> str:
    return " ∧ ".join(f"({v})" for v in parts)


def order_term(order: str) -> str:
    return pair([str(PARTS.index(p)) for p in order])


def emit_guards(
    lines: list[str], prefix: str, evidence: str, r: int, verdict: Record, order: str
) -> str:
    name = prefix + "_seam_certificate"
    expr = f"seam {evidence}.paint {order} {r}"
    if verdict["connected"]:
        lines.append(theorem(name, f"∀ i, hitGuard ({expr} i)"))
        return "certifyConnected"
    lines.append(theorem(name, f"missGuard ({expr} {verdict['witness_seam']})"))
    return "certifyDisconnected"


def emit_world(authored: Record, archive: dict[str, str], _source: Record) -> list[str]:
    lines = [
        "open CeramicRefit",
        "set_option maxRecDepth 8192",
        "set_option maxHeartbeats 5000000",
        "#print axioms CeramicRefit.enumerateDistinct",
        "#print axioms CeramicRefit.separateTrackEnvelopes",
    ]
    for key, name in STATES.items():
        node = authored["worlds"][name]
        data = exact(node)
        e = to_intervals(data)
        result = decisions(e)
        if key in archive and result["answer"] != archive[key]:
            raise ValueError(
                "The frozen correct options differ from the geometric check."
            )
        base = f"{PREFIX}_{key}"
        world = base + "_world"
        rgb = base + "_exact"
        order = base + "_fitted"
        forced = base + "_unique"
        good = base + "_exact_admits"
        lines.extend(
            [
                f"def {world} : World := {term(data, node)}",
                f"def {rgb} : Evidence := {term(e)}",
                f"def {order} : Order := {order_term(result['order'])}",
                theorem(base + "_physical", f"Physical {world}"),
                theorem(forced, f"fitting {rgb}.assembly = [{order}]"),
                theorem(good, f"Admits {rgb} {world}"),
            ]
        )
        clauses = []
        proofs = []
        for i, r in enumerate(OPTIONS):
            stem = f"{base}_world_{r.lower()}"
            status = result["options"][r]
            fn = emit_guards(lines, stem, rgb, i, status, order)
            q = pred(world, i, status)
            lines.append(
                theorem(stem, q, f"{fn} {good} {forced} {stem}_seam_certificate")
            )
            clauses.append(q)
            proofs.append(stem)
        lines.append(theorem(base + "_gt", all_of(clauses), pair(proofs)))
    return lines


def emit_source(
    options: dict[str, str], _archive: dict[str, str], report: Record
) -> list[str]:
    if options != OPTIONS:
        raise ValueError("The public four geometric predicates changed.")
    lines = []
    reads = report["readings"]
    for key, bands_given in reads.items():
        case = f"{PREFIX}_{key}"
        actual = case + "_world"
        for band, facts in bands_given.items():
            stem = case + ("_px2" if band == "within_2px" else "")
            e = stem + "_rgb"
            order = case + "_fitted"
            good = stem + "_admitted"
            forced = stem + "_unique_fit"
            lines.extend(
                [
                    f"def {e} : Evidence := {term(facts['bounds'])}",
                    theorem(forced, f"fitting {e}.assembly = [{order}]"),
                    theorem(good, f"Admits {e} {actual}"),
                    theorem(
                        stem + "_exists",
                        f"∃ w, Physical w ∧ Admits {e} w",
                        pair([actual, case + "_physical", good]),
                    ),
                ]
            )
            clauses, proofs = [], []
            hyp = f"∀ w, Physical w → Admits {e} w → "
            for i, r in enumerate(OPTIONS):
                label = option_name(stem, r)
                p = facts["options"][r]
                method = emit_guards(lines, label, e, i, p, order)
                q = pred("w", i, p)
                lines.append(
                    theorem(
                        label,
                        hyp + q,
                        f"fun _ _ h => {method} h {forced} {label}_seam_certificate",
                    )
                )
                clauses.append(q)
                proofs.append(f"{label} w phy obs")
            lines.append(
                theorem(
                    stem + "_source",
                    hyp + all_of(clauses),
                    "fun w phy obs => " + pair(proofs),
                )
            )

    for role in CORE:
        key = "twin" if role == 5 else f"omit_{role}"
        if key not in reads:
            continue
        for width in (2, 3):
            suffix = "_px2" if width == 2 else ""
            band = f"within_{width}px"
            left = f"{PREFIX}_base"
            right = f"{PREFIX}_{key}"
            a, b = left + suffix, right + suffix
            p, q = reads["base"][band], reads[key][band]
            i, letter = next(
                (j, r)
                for j, r in enumerate(OPTIONS)
                if (r in p["answer"]) != (r in q["answer"])
            )
            held = f"heldRoles {role} {a}_rgb {b}_rgb"
            name = b + "_held"
            lines.append(theorem(name, held))
            statement = (
                f"∃ v w, Physical v ∧ Physical w ∧ Admits {a}_rgb v ∧ Admits {b}_rgb w ∧ "
                + held
                + " ∧ "
                + pred("v", i, p["options"][letter])
                + " ∧ "
                + pred("w", i, q["options"][letter])
            )
            witnesses = [
                left + "_world",
                right + "_world",
                left + "_physical",
                right + "_physical",
                a + "_admitted",
                b + "_admitted",
                name,
                left + "_world_" + letter.lower(),
                right + "_world_" + letter.lower(),
            ]
            lines.append(theorem(name + "_disagrees", statement, pair(witnesses)))
    return lines


RECIPE = Recipe(
    QUERY,
    PREFIX,
    source,
    emit_world,
    validate,
    labels,
    option_proofs=emit_source,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
    multiple_select=True,
)

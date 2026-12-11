"""Certify all option clearances from source-bound focus classes and geometric intervals."""

from pathlib import Path

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.dataset.packets.originals import image_path, original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import interval, theorem
from spatial_benchmark.verification.recipe import Recipe

from spatial_benchmark.dataset.cases.case_064_specimen_hood.geometry import (
    OPTIONS,
    Record,
    audit,
)
from spatial_benchmark.dataset.cases.case_064_specimen_hood.layout import (
    CORE,
    QUERY,
    RELEASE,
    TWIN,
    WORLD_NAMES,
    layout,
    role_state,
)
from .rgb import LENGTH, WIDTH, read_packet

PREFIX = "specimen_hood"
STATES = {"base": "base", "twin": TWIN} | {
    w: w for w in WORLD_NAMES if w not in ("base", TWIN)
}
NOTES = [
    "The calibrated orthographic CPU camera uses native finite aperture and records one focal height in each group. The physical upper and lower checkers have the very same markings as the specimen faces. Sharp versus soft is classified independently with the two actual RGB reference distributions in each exposure.",
    "The matte well assemblies hide the elevation mounts. Their round brass and square steel datums yield the signed left and right of the actual support. No specimen is present in the hood or adapter photos.",
    "The fitted hood has a physically positive stepped roof, vertical side skirts, a single locating key and an open recess in the adapter. The socket can move to its proper rigid 180-degree counterpart while all photographed well levels remain unchanged. The spare uses an incompatible round boss and supplies no premise in the four-original proof.",
    "The query uses each whole finite disc. Actual specimens are convex cylindrical discs with their x extrema on surveyed lateral lines. The rectangular low roof spans the full well length and the analytic interval check is equivalent to whole-disc clearance. Pure vertical descent only increases the roof clearance before final seating.",
]


def validate(authored: Record, native: Record) -> list[str]:
    if (
        authored != layout()
        or native["authored_layout"] != authored
        or native["stage"] != "dressed"
    ):
        raise ValueError("The dressed CPU arrangement changed its approved geometry.")
    audit()
    for row in native["captures"]:
        f = row["findings"]
        role, state = role_state(row["variant"], row["view"])
        world = authored["worlds"][state]
        scale = world["unit_mm"] * 0.001
        if (
            (f["role"], f["world"]) != (role, state)
            or f["device"] != "CPU"
            or f["engine"] != "CYCLES"
            or f["size_px"] != [1810, 1210]
            or f["dof"] != (role in (1, 2))
        ):
            raise ValueError("Expected a real native 1810×1210 CPU Cycles exposure.")
        if role in (1, 2):
            groups = world["witness_groups"][str(role)]
            if (
                f["fstop"] != 22
                or f["focus"] != groups["focus"]
                or f["focus_m"] != world[groups["focus"] + "_z"] * scale
            ):
                raise ValueError(
                    "The physical aperture or focus-plane witness changed."
                )
            if list(f["specimens"]) != groups["samples"]:
                raise ValueError("A focus crop showed the wrong specimen pair.")
            for key, p in f["specimens"].items():
                s = world["specimens"][key]
                z = world[s["level"] + "_z"] * scale
                if p["level"] != s["level"] or any(
                    abs(q[2] - z) > 1e-7 for q in p["extrema_xyz"]
                ):
                    raise ValueError(
                        "A specimen is outside its declared optical level."
                    )
        if role in (3, 5):
            heights = [world["low_ceiling"] * scale, world["high_ceiling"] * scale]
            cast = f["ray_witnesses"]["roof_hits"]
            for i, h in enumerate(cast):
                if (
                    not h["hit"]
                    or not h["name"].startswith(
                        ("Positive-depth depressed shelf", "Physical open hood top")[i]
                    )
                    or abs(h["xyz"][2] - heights[i]) > 0.00015
                ):
                    raise ValueError(
                        "The hood does not implement its actual finite roof."
                    )
            chosen = (
                world["spare"]["ceiling_break"] if role == 5 else world["ceiling_break"]
            )
            if f["spare"] != (role == 5) or abs(f["step_m"] - chosen * scale) > 1e-7:
                raise ValueError(
                    "A hood shelf does not match the corresponding physical part."
                )
        if role == 4:
            ray = f["ray_witnesses"]["socket_ray"]
            if (
                not ray["hit"]
                or not ray["name"].startswith("Solid reversible adapter body")
                or f["socket_xyz"][0][2] - ray["xyz"][2]
                <= world["adapter_socket"]["depth"] * scale
                or f["side"] != world["well_key"]
            ):
                raise ValueError("The camera did not see into a truly open socket.")
            dimensions = [
                (b - a) * scale
                for a, b in (world["adapter_socket"][k] for k in ("x_span", "y_span"))
            ]
            if any(
                abs(a - b) > 1e-7
                for a, b in zip(dimensions, f["socket_clear_span_m"], strict=True)
            ):
                raise ValueError("The actual positive key and aperture size changed.")
    return NOTES


def labels(_native: Record) -> dict[str, str]:
    expected = audit()
    return {key: expected[STATES[key]]["answer"] for key in ("base", "twin")}


def observations_to_evidence(data: Record) -> Record:
    profiles = data["3"]
    return {
        "reverse": profiles["key_at_left"] != data["4"]["brass_side"],
        "step": profiles["split_um"],
        "skirt": profiles["skirt_um"],
        "z": profiles["bounds"],
        "rims": {
            r: {
                "elevated": p["level"] == "high",
                "left": p["x_span_um"][0],
                "right": p["x_span_um"][1],
            }
            for i in ("1", "2")
            for r, p in data[i]["records"].items()
        },
    }


def uniform_verdicts(e: Record) -> Record:
    opts = {}
    for mark, p in e["rims"].items():
        roof = e["z"]
        z = roof["high_ref" if p["elevated"] else "low_ref"]
        high = roof["hi"][0] - z[1]
        low = roof["lo"][0] - z[1]
        wall = min(p["left"][0] - e["skirt"][1], WIDTH - e["skirt"][1] - p["right"][1])
        if e["reverse"]:
            avoid = WIDTH - e["step"][1] - p["right"][1]
            enters = p["right"][0] - (WIDTH - e["step"][0])
        else:
            avoid = p["left"][0] - e["step"][1]
            enters = e["step"][0] - p["left"][1]
        vheight = z[0] - roof["lo"][1]
        passing = min(wall, high, max(avoid, low))
        blocked = min(enters, vheight)
        if max(passing, blocked) <= 0:
            raise ValueError(
                f"Calibrated {mark} overlaps the clear/contact decision boundary."
            )
        safe = passing > 0
        opts[mark] = {
            "clear": safe,
            "guard_mm": (passing if safe else blocked) / 1000,
            "low_roof_lateral_overlap_guard_mm": enters / 1000,
            "low_roof_avoidance_guard_mm": avoid / 1000,
            "low_roof_vertical_clearance_guard_mm": low / 1000,
            "high_roof_clearance_guard_mm": high / 1000,
            "side_skirt_clearance_guard_mm": wall / 1000,
        }
    return {"answer": "".join(k for k in OPTIONS if opts[k]["clear"]), "options": opts}


def exact(scene: Record) -> Record:
    unit = round(scene["unit_mm"] * 1000)
    coords = {}
    for k, p in scene["specimens"].items():
        coords[k] = {
            "x": p["center"][0] * unit,
            "y": p["center"][1] * unit,
            "r": p["radius"] * unit,
            "elevated": p["level"] == "high",
        }
    return {
        "reverse": scene["well_key"] == "steel",
        "step": scene["ceiling_break"] * unit,
        "skirt": 3500,
        "z": {
            key: scene[field] * unit
            for key, field in zip(
                ("low_ref", "high_ref", "lo", "hi"),
                ("low_z", "high_z", "low_ceiling", "high_ceiling"),
                strict=True,
            )
        },
        "discs": coords,
    }


def point_band(data: Record) -> Record:
    a = {name: data[name] for name in ("reverse",)}
    a.update({name: [data[name], data[name]] for name in ("step", "skirt")})
    a["z"] = {k: [z, z] for k, z in data["z"].items()}
    a["rims"] = {}
    for k, p in data["discs"].items():
        u, v = p["x"] - p["r"], p["x"] + p["r"]
        a["rims"][k] = {"left": [u, u], "right": [v, v], "elevated": p["elevated"]}
    return a


def confirm_realized_bands(obs: Record, world: Record) -> None:
    ground = exact(world)
    boxes = point_band(ground)

    def contains(span: list[int], point: int) -> bool:
        return span[0] <= point <= span[1]

    if ground["reverse"] != obs["reverse"] or not all(
        contains(obs[k], ground[k]) for k in ("step", "skirt")
    ):
        raise ValueError("Source key or roof edge does not enclose the physical model.")
    for k, p in obs["rims"].items():
        q = boxes["rims"][k]
        if p["elevated"] != q["elevated"] or not all(
            contains(p[end], q[end][0]) for end in ("left", "right")
        ):
            raise ValueError(
                f"RGB-calibrated contour or focus for {k} fails realization."
            )
    if not all(contains(obs["z"][k], p) for k, p in ground["z"].items()):
        raise ValueError("A measured height interval misses the rendered surface.")


def source(root: Path, authored: Record, native: Record) -> Record:
    cap = {(p["variant"], p["view"]): p for p in native["captures"]}
    targets = {}
    for name, rows in original_images(root).items():
        if [r["view"] for r in rows] != list(CORE):
            raise ValueError("The four reference originals changed exact proof scope.")
        for r in rows:
            p = cap[name, r["view"]]
            if r["sha256"] != p["sha256"]:
                raise ValueError("A bound selected original has changed.")
            targets.setdefault(name, {})[r["view"]] = (
                image_path(root, r["path"]),
                p["findings"],
            )
    pocket = root / "private/control-originals"
    if pocket.is_dir():
        for row in native["captures"]:
            a = row["findings"]
            role, key = a["role"], a["world"]
            if row["view"] in RELEASE or role not in CORE:
                continue
            p = pocket / key / f"{role:02d}.png"
            if sha(p.read_bytes()) != row["sha256"]:
                raise ValueError("An archived control image changed its bound bytes.")
            targets.setdefault(key, {})[role] = p, a
    outcomes = {}
    want = audit()
    for name, rows in targets.items():
        paths = {i: p for i, (p, _) in rows.items()}
        meta = {i: f for i, (_, f) in rows.items()}
        answers = {}
        for err in (3, 4):
            decoded = read_packet(paths, meta, err)
            e = observations_to_evidence(decoded)
            confirm_realized_bands(e, authored["worlds"][STATES[name]])
            hypotheses = uniform_verdicts(e)
            if hypotheses["answer"] != want[STATES[name]]["answer"]:
                raise ValueError(
                    "Clearance computed from measured pixels disagrees with the matched world."
                )
            answers[f"within_{err}px"] = {"decoded": decoded, "bounds": e, **hypotheses}
        outcomes[name] = answers
    return {"assumptions": NOTES, "readings": outcomes}


def struct(items: list[str]) -> str:
    return "⟨" + ", ".join(items) + "⟩"


def vec(items: list[str]) -> str:
    return "(fun i => #v[" + ", ".join(items) + "].get i)"


def bits(a: bool) -> str:
    return str(a).lower()


def term(data: Record, node: Record | None = None) -> str:
    leaf = interval if node is None else str
    side = bits(data["reverse"])
    dimensions = [leaf(data[k]) for k in ("step", "skirt")]
    levels = struct([leaf(data["z"][k]) for k in ("low_ref", "high_ref", "lo", "hi")])
    if node is None:
        rims = vec(
            [
                struct(
                    [
                        *(leaf(data["rims"][mark][k]) for k in ("left", "right")),
                        bits(data["rims"][mark]["elevated"]),
                    ]
                )
                for mark in OPTIONS
            ]
        )
        return struct([side, *dimensions, levels, rims])
    discs = vec(
        [
            struct(
                [
                    *(str(data["discs"][mark][k]) for k in ("x", "y", "r")),
                    bits(data["discs"][mark]["elevated"]),
                ]
            )
            for mark in OPTIONS
        ]
    )
    p, q = node["hood_key"], node["adapter_socket"]
    key_measurements = [
        p["x_span"][1] - p["x_span"][0],
        q["x_span"][1] - q["x_span"][0],
        p["y_span"][1] - p["y_span"][0],
        q["y_span"][1] - q["y_span"][0],
        p["top"],
        q["depth"],
        node["spare"]["lug_diameter"],
    ]
    u = round(node["unit_mm"] * 1000)
    return struct(
        [
            "1",
            side,
            str(WIDTH),
            str(LENGTH),
            *dimensions,
            levels,
            discs,
            struct([str(u * t) for t in key_measurements]),
        ]
    )


def pred(name: str, i: int, truth: bool) -> str:
    return ("" if truth else "¬ ") + f"GeometricallySafe {name} {i}"


def conjoined(xs: list[str]) -> str:
    return " ∧ ".join(f"({u})" for u in xs)


def certificate(lines: list[str], name: str, e: str, i: int, truth: bool) -> str:
    guard = "passGuard" if truth else "blockGuard"
    chk = name + "_guard"
    lines.append(theorem(chk, f"{guard} {e} {i}"))
    return chk


def actual_proof(truth: bool, physical: str, admitted: str, guard: str) -> str:
    if truth:
        return f"(supportEquivalent {physical}).mp (certifySafe {admitted} {guard})"
    return f"fun x => certifyBlock {admitted} {guard} ((supportEquivalent {physical}).mpr x)"


def world_proofs(authored: Record, archive: Record, _source: Record) -> list[str]:
    lines = [
        "open SpecimenHood",
        "set_option maxHeartbeats 3000000",
        "#print axioms SpecimenHood.supportEquivalent",
        "#print axioms SpecimenHood.belowWhileLifted",
    ]
    for key, name in STATES.items():
        node = authored["worlds"][name]
        d = exact(node)
        e = point_band(d)
        result = uniform_verdicts(e)
        if key in archive and archive[key] != result["answer"]:
            raise ValueError("The exact geometry and archive answer diverged.")
        stem = f"{PREFIX}_{key}"
        w, p, ev, h = [
            stem + "_" + v for v in ("world", "physical", "exact", "exact_admits")
        ]
        lines.extend(
            [
                f"def {w} : World := {term(d, node)}",
                f"def {ev} : Evidence := {term(e)}",
                theorem(p, f"Physical {w}"),
                theorem(h, f"Admits {ev} {w}"),
            ]
        )
        statements, names = [], []
        for i, letter in enumerate(OPTIONS):
            status = result["options"][letter]["clear"]
            st = stem + "_world_" + letter.lower()
            guard = certificate(lines, st, ev, i, status)
            statement = pred(w, i, status)
            lines.append(theorem(st, statement, actual_proof(status, p, h, guard)))
            statements.append(statement)
            names.append(st)
        lines.append(theorem(stem + "_gt", conjoined(statements), struct(names)))
    return lines


def source_proofs(
    options: Record, _archive: Record, source_report: Record
) -> list[str]:
    if options != OPTIONS:
        raise ValueError("The solver-visible clearances changed.")
    lines = []
    reads = source_report["readings"]
    for key, precisions in reads.items():
        base = f"{PREFIX}_{key}"
        w = base + "_world"
        p = base + "_physical"
        for band, report in precisions.items():
            stem = base + ("_px3" if band == "within_3px" else "")
            e = stem + "_rgb"
            h = stem + "_adm"
            lines.extend(
                [
                    f"def {e} : Evidence := {term(report['bounds'])}",
                    theorem(h, f"Admits {e} {w}"),
                    theorem(
                        stem + "_exists",
                        f"∃ w, Physical w ∧ Admits {e} w",
                        struct([w, p, h]),
                    ),
                ]
            )
            statements, names = [], []
            prefix = f"∀ w, Physical w → Admits {e} w → "
            for i, option in enumerate(OPTIONS):
                go = option_name(stem, option)
                truth = report["options"][option]["clear"]
                certified = certificate(lines, go, e, i, truth)
                clause = pred("w", i, truth)
                proof = actual_proof(truth, "phy", "adm", certified)
                lines.append(theorem(go, prefix + clause, "fun _ phy adm => " + proof))
                statements.append(clause)
                names.append(f"{go} w phy adm")
            lines.append(
                theorem(
                    stem + "_source",
                    prefix + conjoined(statements),
                    "fun w phy adm => " + struct(names),
                )
            )

    for role in CORE:
        key = "twin" if role == 4 else f"omit_{role}"
        if key not in reads:
            continue
        for px in (3, 4):
            role_band = f"within_{px}px"
            suffix = "_px3" if px == 3 else ""
            a, b = f"{PREFIX}_base", f"{PREFIX}_{key}"
            base, twin = a + suffix, b + suffix
            x, y = reads["base"][role_band], reads[key][role_band]
            i, letter = next(
                (j, o)
                for j, o in enumerate(OPTIONS)
                if (o in x["answer"]) != (o in y["answer"])
            )
            holds = f"heldRoles {role} {base}_rgb {twin}_rgb"
            label = twin + "_held"
            lines.append(theorem(label, holds))
            stmt = (
                f"∃ w v, Physical w ∧ Physical v ∧ Admits {base}_rgb w ∧ Admits {twin}_rgb v ∧ {holds} ∧ "
                + pred("w", i, letter in x["answer"])
                + " ∧ "
                + pred("v", i, letter in y["answer"])
            )
            lines.append(
                theorem(
                    label + "_disagrees",
                    stmt,
                    struct(
                        [
                            a + "_world",
                            b + "_world",
                            a + "_physical",
                            b + "_physical",
                            base + "_adm",
                            twin + "_adm",
                            label,
                            a + "_world_" + letter.lower(),
                            b + "_world_" + letter.lower(),
                        ]
                    ),
                )
            )
    return lines


RECIPE = Recipe(
    QUERY,
    PREFIX,
    source,
    world_proofs,
    validate,
    labels,
    option_proofs=source_proofs,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
    multiple_select=True,
)

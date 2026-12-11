"""Verify four image-derived directed word routes and their finite physical bounds."""

from itertools import pairwise
from math import floor, hypot
from pathlib import Path

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.dataset.packets.originals import image_path, original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe

from spatial_benchmark.dataset.cases.case_067_tender_cord_routes.geometry import (
    OPTIONS,
    Record,
    audit,
    feasibility,
    order,
    reduce_turns,
)
from spatial_benchmark.dataset.cases.case_067_tender_cord_routes.layout import (
    CORE,
    QUERY,
    TWIN,
    WORLD_NAMES,
    layout,
    role_state,
)
from .rgb import read_packet

PREFIX = "tender_cords"
STATES = {"base": "base", "twin": TWIN} | {
    key: key for key in WORLD_NAMES if key not in ("base", TWIN)
}
BRANCHES = ("LO", "LI", "RO", "RI")
MATE = (0, 4, 3, 2, 1, 8, 7, 6, 5, 9)
BRANCH_BY_PORT = (0, 0, 1, 1, 0, 2, 3, 3, 2, 0)
NOTES = [
    "The viewed turn order is the physical route through four nested outer bows and five dyed return sections on each separate board. The printed mouths bind both cameras to the same section endpoints, and photo covers obscure the alternate half.",
    "The continuous 5 mm tube is guarded within the tray and below the cap undersides, with an actual shared bow height, parallel isolated mouth ramps and separated lower return crossing heights. The two tilted brass eyelets have room for the same fixed endpoints of both the initial lead and the straight chord.",
    "A long bow crosses exactly its own north cut once. The short visible return crosses neither cut. The A/C and B/D return-bay diagrams contain the actual dyed leads and their physical crossings, and the clear dashed chord has no cut crossing.",
    "For the ideal allowed-motion rule, projecting into the board with two persistent capped posts gives paths in a rectangle with two holes. The two cuts make a simply connected chart. Deformation induces only adjacent inverse crossings. The accepted adjacent return pairs are all actual neighboring mouths with projected annular room and positive stage height separation after lifting. This geometric bridge to the checked word relation is part of the author review.",
]


def validate(authored: Record, frozen: Record) -> list[str]:
    if (
        authored != layout()
        or frozen["authored_layout"] != authored
        or frozen["stage"] != "dressed"
    ):
        raise ValueError("The late photographed tube differs from the frozen case.")
    audit()
    for row in frozen["captures"]:
        f = row["findings"]
        role, key = role_state(row["variant"], row["view"])
        node = authored["worlds"][key]
        if (
            (f["role"], f["world"]) != (role, key)
            or f["engine"] != "CYCLES"
            or f["device"] != "CPU"
            or f["size_px"] != [1510, 1960]
        ):
            raise ValueError(
                "The recipe requires the real 1510 by 1960 CPU source images."
            )
        for mark, t in f["trays"].items():
            stages = t["stages"]
            if len(stages) != 9 or t["continuous_tube_vertices"] < 10000:
                raise ValueError("An initial route is disconnected or undersampled.")
            if any(
                max(
                    abs(a - b)
                    for a, b in zip(x["end_xyz"][-1], y["end_xyz"][0], strict=True)
                )
                > 1e-6
                for x, y in pairwise(stages)
            ):
                raise ValueError(
                    "Real photographed sections do not share each mouth position."
                )
            if any(
                not (10 <= u <= v < node["cap_bottom_mm"] - node["cord_radius_mm"])
                for u, v in [p["bounds_z_mm"] for p in stages]
            ):
                raise ValueError("A finite cord leaves its below-cap slab.")
            if t["guide_setup"] != {
                "mid_torus_radius_mm": 12.6,
                "metal_radius_mm": 1.9,
                "bore_angle_deg": 45,
            }:
                raise ValueError(
                    "The realized guides do not permit the stated straight chord."
                )
            seam = t["seam_transition"]
            if (
                seam["bow_height_mm"] != 105
                or not seam["all_ramps_parallel"]
                or seam["ramp_strip_mm"] != [-72, -48]
            ):
                raise ValueError(
                    "The under-cover height transition is not the checked one."
                )
            rays = f["ray_hits"][mark]
            if not rays["occluding_cover"]["entity"].startswith(
                "Removable opaque survey cover"
            ):
                raise ValueError(
                    "An unmeasured far route is directly visible through a survey cover."
                )
            for branch, hit in rays["bows"].items():
                wanted = "Removable opaque survey cover"
                if role in (1, 2):
                    wanted = (
                        "Flat green tray deck"
                        if node["bypasses"].get(mark) == branch
                        else "Continuous braided cord"
                    )
                if not hit["entity"].startswith(wanted):
                    raise ValueError(
                        f"Wrong physical source scope for {mark}/{branch}: {hit}."
                    )
    return NOTES


def labels(_native: Record) -> dict[str, str]:
    truth = audit()
    return {v: truth[STATES[v]]["answer"] for v in ("base", "twin")}


def exact(node: Record) -> Record:
    pairs = {}
    for k in OPTIONS:
        partners = {}
        for a, b in order(node, k):
            partners.update({a: b, b: a})
        pairs[k] = [partners[i] for i in range(10)]
    return {
        "arcs": {
            k: [node["bypasses"].get(k) != name for name in BRANCHES] for k in OPTIONS
        },
        "pairs": pairs,
    }


def visible(data: Record) -> Record:
    north = data["1"] | data["2"]
    results = data["3"] | data["4"]
    return {
        "arcs": {
            k: [north[k][b]["crosses_north_cut"] for b in BRANCHES] for k in OPTIONS
        },
        "pairs": {k: results[k]["matches"] for k in OPTIONS},
    }


def geometric_result(g: Record) -> Record:
    answer = {}
    for k in OPTIONS:
        partner = g["pairs"][k]
        start = partner[0]
        word = ""
        trace = []
        for _ in range(4):
            if not 1 <= start <= 8:
                raise ValueError(f"{k} reached a terminal early.")
            end = MATE[start]
            branch = BRANCH_BY_PORT[start]
            if g["arcs"][k][branch]:
                token = "l" if start < 5 else "r"
                word += token if start < end else token.upper()
            trace.append(branch)
            start = partner[end]
        if (
            start != 9
            or len(set(trace)) != 4
            or any(p == j or partner[p] != j for j, p in enumerate(partner))
        ):
            raise ValueError(
                f"{k} does not have one complete physically paired source cord."
            )
        reduced, history = reduce_turns(word)
        answer[k] = {
            "word": word,
            "reduced": reduced,
            "straight": not reduced,
            "history": history,
        }
    return {
        "options": answer,
        "answer": "".join(k for k, p in answer.items() if p["straight"]),
    }


def source(root: Path, authored: Record, native: Record) -> Record:
    by = {(a["variant"], a["view"]): a for a in native["captures"]}
    output = {}
    for key, images in original_images(root).items():
        if [q["view"] for q in images] != list(CORE):
            raise ValueError("The four checked scope roles changed.")
        for q in images:
            c = by[key, q["view"]]
            if c["sha256"] != q["sha256"]:
                raise ValueError(
                    "An archived original changed its recorded source bytes."
                )
            output.setdefault(key, {})[q["view"]] = (
                image_path(root, q["path"]),
                c["findings"],
            )
    hidden = root / "private/control-originals"
    if hidden.is_dir():
        for q in native["captures"]:
            if q["view"] in CORE:
                continue
            p = q["findings"]
            f = hidden / p["world"] / f"{p['role']:02d}.png"
            if sha(f.read_bytes()) != q["sha256"]:
                raise ValueError("The independently captured alternate changed bytes.")
            output.setdefault(p["world"], {})[p["role"]] = f, p
    result = {}
    for key, rows in output.items():
        obs = read_packet(
            {r: p for r, (p, _) in rows.items()}, {r: q for r, (_, q) in rows.items()}
        )
        tab = visible(obs)
        if tab != exact(authored["worlds"][STATES[key]]):
            raise ValueError(
                "The categorical RGB route differs from the corresponding native mesh."
            )
        result[key] = {"obs": obs, "chart": tab, **geometric_result(tab)}
    return {"assumptions": NOTES, "readings": result}


def pair(xs: list[str]) -> str:
    return "⟨" + ", ".join(xs) + "⟩"


def vector(xs: list[str]) -> str:
    return "(fun i => #v[" + ", ".join(xs) + "].get i)"


def lean_chart(data: Record) -> str:
    return pair(
        [
            vector(
                [vector([str(p).lower() for p in data["arcs"][k]]) for k in OPTIONS]
            ),
            vector([vector(list(map(str, data["pairs"][k]))) for k in OPTIONS]),
        ]
    )


def lean_geometry(node: Record) -> str:
    a, b = node["post_centers_mm"].values()
    c, d = node["guide_endpoints_mm"]
    values = feasibility(node)
    dims = [
        round(1000 * hypot(a[0] - b[0], a[1] - b[1])),
        round(min(a[1], b[1]) * 1000),
        *[round(node[k] * 1000) for k in ("cap_radius_mm", "cap_bottom_mm")],
        *[round(node["loop_radii_mm"][k] * 1000) for k in ("inner", "outer")],
        round(node["cord_radius_mm"] * 1000),
        round(c[2] * 1000),
        round(d[2] * 1000),
        round(c[1] * 1000),
        floor(values["minimum_port_spacing_mm"] * 1000),
    ]
    return pair([str(k) for k in dims])


TURN = {
    "l": "Turn.leftCW",
    "L": "Turn.leftCCW",
    "r": "Turn.rightCW",
    "R": "Turn.rightCCW",
}


def route(xs: str) -> str:
    return "[" + ", ".join(TURN[t] for t in xs) + "]"


def erasures(w: str) -> str:
    if not w:
        return "Moves.stay []"
    j = next(k for k, (a, b) in enumerate(pairwise(w)) if a == b.swapcase())
    command = f"Moves.erase {route(w[:j])} {route(w[j + 2 :])} {TURN[w[j]]}"
    s = w[:j] + w[j + 2 :]
    return f"Moves.compose ({command}) ({erasures(s)})" if s else command


def verdict(name: str, i: int, passed: bool) -> str:
    return ("" if passed else "¬ ") + f"Straight {name} {i}"


def guard(
    lines: list[str], name: str, photo: str, i: int, data: Record
) -> tuple[str, str]:
    label = name + "_ordered"
    expr = f"(tracing {photo} {i})"
    if data["straight"]:
        lines.append(theorem(label, f"Moves {expr} []", erasures(data["word"])))
        return "guaranteedStraight", label
    lines.append(theorem(label, f"normalized {expr} ≠ []"))
    return "guaranteedTrapped", label


def world_steps(authored: Record, archive: Record, _source: Record) -> list[str]:
    lines = [
        "open TenderRoutes",
        "set_option maxRecDepth 8192",
        "set_option maxHeartbeats 3000000",
        "#print axioms TenderRoutes.insertionInvariant",
        "#print axioms TenderRoutes.deformationInvariant",
    ]
    for key, state in STATES.items():
        node = authored["worlds"][state]
        tab = exact(node)
        query = geometric_result(tab)
        if key in archive and archive[key] != query["answer"]:
            raise ValueError("The geometry-based answer differs from the archive.")
        s = f"{PREFIX}_{key}"
        chart, w, adm = s + "_chart", s + "_world", s + "_exact_adm"
        lines.extend(
            [
                f"def {chart} : Chart := {lean_chart(tab)}",
                f"def {w} : World := {pair([chart, lean_geometry(node)])}",
                theorem(s + "_physical", f"Physical {w}"),
                theorem(adm, f"Observes {chart} {w}"),
            ]
        )
        clauses, names = [], []
        for i, k in enumerate(OPTIONS):
            sname = s + "_world_" + k.lower()
            answer = query["options"][k]
            method, witness = guard(lines, sname, chart, i, answer)
            prop = verdict(w, i, answer["straight"])
            lines.append(theorem(sname, prop, f"{method} {adm} {witness}"))
            names.append(sname)
            clauses.append(f"({prop})")
        lines.append(theorem(s + "_gt", " ∧ ".join(clauses), pair(names)))
    return lines


def source_steps(options: Record, _archive: Record, report: Record) -> list[str]:
    if options != OPTIONS:
        raise ValueError("The final query labels differ from the checked options.")
    lines = []
    reads = report["readings"]
    for key, obs in reads.items():
        s = f"{PREFIX}_{key}"
        chart, w, adm = s + "_rgb", s + "_world", s + "_adm"
        lines.extend(
            [
                f"def {chart} : Chart := {lean_chart(obs['chart'])}",
                theorem(adm, f"Observes {chart} {w}"),
                theorem(
                    s + "_source_exists",
                    f"∃ w, Physical w ∧ Observes {chart} w",
                    pair([w, s + "_physical", adm]),
                ),
            ]
        )
        clauses, names = [], []
        prefix = f"∀ w, Physical w → Observes {chart} w → "
        for i, k in enumerate(OPTIONS):
            q = obs["options"][k]
            label = option_name(s, k)
            method, witness = guard(lines, label, chart, i, q)
            prop = verdict("w", i, q["straight"])
            lines.append(
                theorem(label, prefix + prop, f"fun _ _ a => {method} a {witness}")
            )
            clauses.append(f"({prop})")
            names.append(f"{label} w phy obs")
        lines.append(
            theorem(
                s + "_source",
                prefix + " ∧ ".join(clauses),
                "fun w phy obs => " + pair(names),
            )
        )
    for role in CORE:
        key = "twin" if role == 4 else f"omit_{role}"
        if key not in reads:
            continue
        a, b = f"{PREFIX}_base", f"{PREFIX}_{key}"
        x, y = reads["base"]["answer"], reads[key]["answer"]
        i, k = next((n, c) for n, c in enumerate(OPTIONS) if (c in x) != (c in y))
        held = f"heldRoles {role} {a}_rgb {b}_rgb"
        lines.append(theorem(b + "_held", held))
        proposition = (
            f"∃ w v, Physical w ∧ Physical v ∧ Observes {a}_rgb w ∧ Observes {b}_rgb v ∧ {held} ∧ "
            + verdict("w", i, k in x)
            + " ∧ "
            + verdict("v", i, k in y)
        )
        lines.append(
            theorem(
                b + "_held_disagrees",
                proposition,
                pair(
                    [
                        a + "_world",
                        b + "_world",
                        a + "_physical",
                        b + "_physical",
                        a + "_adm",
                        b + "_adm",
                        b + "_held",
                        a + "_world_" + k.lower(),
                        b + "_world_" + k.lower(),
                    ]
                ),
            )
        )
    return lines


RECIPE = Recipe(
    QUERY,
    PREFIX,
    source,
    world_steps,
    validate,
    labels,
    option_proofs=source_steps,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
    multiple_select=True,
)

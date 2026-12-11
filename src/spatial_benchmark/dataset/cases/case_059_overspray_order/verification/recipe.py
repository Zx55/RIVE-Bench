"""Bind native first-hit paint observations and full opaque-union proofs."""

from math import hypot
from pathlib import Path

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.dataset.packets.originals import image_path, original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import interval, theorem
from spatial_benchmark.verification.recipe import Recipe

from spatial_benchmark.dataset.cases.case_059_overspray_order.geometry import (
    COLORS,
    OPTIONS,
    SPRAY_OPENING,
    Record,
    audit,
    exact as number,
    validate_physical,
)
from spatial_benchmark.dataset.cases.case_059_overspray_order.layout import (
    CORE,
    QUERY,
    TWIN,
    WORLD_NAMES,
    layout,
    role_state,
)
from .rgb import read_packet

PREFIX = "overspray_order"
STATES = {"base": "base", "twin": TWIN}
STATES.update({w: w for w in WORLD_NAMES if w not in STATES.values()})
NOTES = [
    "The three saved pairs share equal corresponding ear footprints, equivalent locating bores and a common aperture with their real through-cut opaque collar. The same face geometry carries the cured pigment.",
    "A closable straight-down spray field is restricted to each aperture, whose entire domain is clear of the other assembled masks. The first opaque surface in the two-ear stack receives pigment throughout that aperture.",
    "A fresh unpainted duplicate and cleaned cover pieces retain gauge pegs in the same square grid frame. The cleaned plates have actual opaque outlines and separate engravings; the print has complete circular ink contours.",
    "Upper green/amber/rust membership is categorical. Nine closed rectangles represent the covers including their two ear/neck pieces, and full-disc hiding is actual union coverage over all planar points.",
]


def validate(authored: Record, native: Record) -> list[str]:
    if (
        authored != layout()
        or native["stage"] != "dressed"
        or native["authored_layout"] != authored
    ):
        raise ValueError(
            "The inspected CPU world differs from the authored registered arrangement."
        )
    for cap in native["captures"]:
        f = cap["findings"]
        role, state = role_state(cap["variant"], cap["view"])
        node = authored["worlds"][state]
        if (
            (role, state) != (f["role"], f["world"])
            or f["device"] != "CPU"
            or f["engine"] != "CYCLES"
            or not f["axis"]
            or f["size_px"] != [1810, 1280]
        ):
            raise ValueError("Expected actual axial 1810 × 1280 CPU Cycles originals.")
        if role < 4:
            name = COLORS[role - 1]
            if (
                list(map(float, SPRAY_OPENING)) != f["opening_local"]
                or f["paint_transfer"] != validate_physical(node)[name]
            ):
                raise ValueError(
                    "A registered spray aperture or historical first surface changed."
                )
            members = list(f["local_members"].values())
            for member in members[1:]:
                for k in ("outline_xyz", "bores_xyz", "window_xyz"):
                    a, b = member[k], members[0][k]
                    diffs = [
                        (q[0] - r[0], q[1] - r[1]) for q, r in zip(a, b, strict=True)
                    ]
                    if any(
                        hypot(x - diffs[0][0], y - diffs[0][1]) > 1e-10
                        for x, y in diffs
                    ):
                        raise ValueError(
                            "The witness collar and coupons have different registered dimensions."
                        )
        if role == 4 and not f["opacity"]:
            raise ValueError("The trays must show finite opaque material.")
        if role == 5:
            for mark, entry in f["medallions"].items():
                if entry["radius_grid"] != node["medallions"][mark][2]:
                    raise ValueError(
                        "The restored print carries different ink proportions."
                    )
    return NOTES


def labels(_native: Record) -> dict[str, str]:
    data = audit()
    return {a: data[STATES[a]]["answer"] for a in ("base", "twin")}


def units(n: float | int) -> int:
    scaled = number(n) * 1000
    if scaled.denominator != 1:
        raise ValueError("Expected integer thousandths of one grid square.")
    return scaled.numerator


def exact(node: Record) -> Record:
    areas = []
    for color in COLORS:
        body = node["cover_footprints"][color]
        ear = node["ear_layouts"][color]["witness"]
        neck = node["ear_layouts"][color]["neck"][:]
        if color == "rust":
            # The remainder of this neck is interior to the main plate.
            # Trimming that redundant overlap preserves the exact union.
            neck[3] = body[1]
        areas.append([list(map(units, e)) for e in (body, neck, ear)])
    return {
        "upper": [node["cover_order_above_print"][c] for c in COLORS],
        "parts": areas,
        "discs": {c: list(map(units, v)) for c, v in node["medallions"].items()},
    }


def enclose(data: Record) -> Record:
    return {
        "upper": data["upper"],
        "parts": [[[[a, a] for a in r] for r in p] for p in data["parts"]],
        "discs": {c: [[a, a] for a in v] for c, v in data["discs"].items()},
    }


def bands(decoded: Record) -> Record:
    return {
        "upper": [decoded[str(i)]["upper"] for i in (1, 2, 3)],
        "parts": [decoded["4"][c]["rects_bands"] for c in COLORS],
        "discs": {k: d["circle_bounds"] for k, d in decoded["5"]["discs"].items()},
    }


def inner(e: list[list[int]]) -> list[int]:
    return [e[0][1], e[1][1], e[2][0], e[3][0]]


def outer(e: list[list[int]]) -> list[int]:
    return [e[0][0], e[1][0], e[2][1], e[3][1]]


def find_gap(parts: list[list[int]], disc: list[list[int]]) -> Record | None:
    (ax, bx), (ay, by), (r, _) = disc
    center_x, center_y = (ax + bx) // 2, (ay + by) // 2
    best = None
    for x in range(center_x - r, center_x + r + 1, 29):
        for y in range(center_y - r, center_y + r + 1, 29):
            dx, dy = max(abs(x - ax), abs(x - bx)), max(abs(y - ay), abs(y - by))
            if dx * dx + dy * dy >= r * r:
                continue
            gaps = [max(a - x, b - y, x - c, y - d) for a, b, c, d in parts]
            if min(gaps, default=10**6) <= 0:
                continue
            disk = r - hypot(dx, dy)
            spare = min([disk, *gaps])
            if best is None or spare > best["smallest_guard_grid_thousandths"]:
                best = {"point": [x, y], "smallest_guard_grid_thousandths": spare}
    return best


def decisions(e: Record) -> Record:
    result = {}
    active = [i for i, v in enumerate(e["upper"]) if v]
    extremal = [outer(p) for i in active for p in e["parts"][i]]
    for code, dis in e["discs"].items():
        x, y, r = dis
        u, v = x[0] - r[1], y[0] - r[1]
        s, t = x[1] + r[1], y[1] + r[1]
        pos = []
        for i in active:
            a, b, c, d = inner(e["parts"][i][0])
            if a > u or b > v or d < t:
                continue
            for j in active:
                w, p, q, h = inner(e["parts"][j][0])
                if w > c or p > v or q < s or h < t:
                    continue
                k = (w + c) // 2
                g = min(u - a, v - b, d - t, c - k, k - w, v - p, h - t, q - s)
                pos.append((g, i, j, k))
        if pos:
            guard, i, j, k = max(pos)
            result[code] = {
                "hidden": True,
                "left_plate": i,
                "right_plate": j,
                "split": k,
                "smallest_guard_grid_thousandths": guard,
            }
            continue
        found = find_gap(extremal, dis)
        if found is None:
            raise ValueError(f"No validated coverage or exposed witness for {code}.")
        result[code] = {"hidden": False, **found}
    return {
        "answer": "".join(a for a, d in result.items() if d["hidden"]),
        "options": result,
    }


def source(root: Path, authored: Record, native: Record) -> Record:
    caps = {(r["variant"], r["view"]): r for r in native["captures"]}
    paths = {}
    for name, rows in original_images(root).items():
        if [r["view"] for r in rows] != list(CORE):
            raise ValueError("The five originals changed scope or order.")
        for r in rows:
            capture = caps[name, r["view"]]
            if capture["sha256"] != r["sha256"]:
                raise ValueError("A source changed its bound capture hash.")
            paths.setdefault(name, {})[r["view"]] = (
                image_path(root, r["path"]),
                capture["findings"],
            )
    ground = root / "private/control-originals"
    if ground.is_dir():
        for row in native["captures"]:
            if row["view"] in CORE:
                continue
            f = row["findings"]
            name, role = f["world"], f["role"]
            path = ground / name / f"{role:02d}.png"
            if sha(path.read_bytes()) != row["sha256"]:
                raise ValueError("An archived held-world original changed.")
            paths.setdefault(name, {})[role] = (path, f)
    result = {}
    expected = audit()
    for name, files in paths.items():
        result[name] = {}
        target = {role: p for role, (p, _) in files.items()}
        meta = {role: f for role, (_, f) in files.items()}
        for wide in (2, 3):
            obs = read_packet(target, meta, wide)
            e = bands(obs)
            measure = decisions(e)
            if measure["answer"] != expected[STATES[name]]["answer"]:
                raise ValueError(
                    "Source observations disagree with the exact geometry."
                )
            result[name][f"within_{wide}px"] = {"decoded": obs, "bounds": e, **measure}
    return {"assumptions": NOTES, "readings": result}


def pair(items: list[str]) -> str:
    return "⟨" + ", ".join(items) + "⟩"


def vector(items: list[str]) -> str:
    return "(fun i => #v[" + ", ".join(items) + "].get i)"


def term(data: Record, world: bool) -> str:
    item = str if world else interval
    table = vector(
        [vector([pair([item(c) for c in r]) for r in p]) for p in data["parts"]]
    )
    discs = vector([pair([item(k) for k in data["discs"][c]]) for c in OPTIONS])
    statement = pair([vector([str(v).lower() for v in data["upper"]]), table, discs])
    return pair(["1", statement]) if world else statement


def pred(w: str, i: int, yes: bool) -> str:
    return ("" if yes else "¬ ") + f"Hidden {w} {i}"


def all_of(items: list[str]) -> str:
    return " ∧ ".join(f"({v})" for v in items)


def guards(
    lines: list[str], stem: str, evidence: str, i: int, p: Record
) -> tuple[str, list[str]]:
    if p["hidden"]:
        left, right = stem + "_left", stem + "_right"
        lines.append(
            theorem(left, f"leftGuard {evidence} {i} {p['left_plate']} {p['split']}")
        )
        lines.append(
            theorem(right, f"rightGuard {evidence} {i} {p['right_plate']} {p['split']}")
        )
        return "certifyIn", [left, right]
    x, y = p["point"]
    w, miss = stem + "_ink_witness", stem + "_outside_all"
    lines.append(theorem(w, f"witnessIn {evidence} {i} {x} {y}"))
    lines.append(theorem(miss, f"∀ c r, missRect {evidence} c r {x} {y}"))
    return "certifyOut", [w, miss]


def emit_world(authored: Record, archive: dict[str, str], _source: Record) -> list[str]:
    lean = [
        "open Overspray",
        "set_option maxRecDepth 8192",
        "set_option maxHeartbeats 3000000",
        "#print axioms Overspray.diskSquare",
    ]
    expected = audit()
    for name, actual in STATES.items():
        pre = f"{PREFIX}_{name}"
        world_name = pre + "_world"
        data = exact(authored["worlds"][actual])
        e = enclose(data)
        result = decisions(e)
        answer = result["answer"]
        if answer != expected[actual]["answer"] or (
            name in archive and archive[name] != answer
        ):
            raise ValueError(
                "The archived answer differs from the formal geometric reconstruction."
            )
        ev = pre + "_exact_bounds"
        mesh = pre + "_physical"
        admit = pre + "_exact_admits"
        lean.extend(
            [
                f"def {world_name} : World := {term(data, True)}",
                f"def {ev} : Evidence := {term(e, False)}",
                theorem(mesh, f"Physical {world_name}"),
                theorem(admit, f"Admits {ev} {world_name}"),
            ]
        )
        goals, proofs = [], []
        for i, a in enumerate(OPTIONS):
            stem = pre + "_world_" + a.lower()
            info = result["options"][a]
            fn, params = guards(lean, stem, ev, i, info)
            use = [admit, mesh, *params] if info["hidden"] else [admit, *params]
            goal = pred(world_name, i, info["hidden"])
            lean.append(theorem(stem, goal, fn + " " + " ".join(use)))
            goals.append(goal)
            proofs.append(stem)
        lean.append(theorem(pre + "_gt", all_of(goals), pair(proofs)))
    return lean


def emit_source(
    options: dict[str, str], _archive: dict[str, str], report: Record
) -> list[str]:
    if options != OPTIONS:
        raise ValueError("The four released geometric option labels changed.")
    lean = []
    for name, readings in report["readings"].items():
        for band, r in readings.items():
            stem = f"{PREFIX}_{name}" + ("_px2" if band == "within_2px" else "")
            evidence = stem + "_rgb"
            exact_world = f"{PREFIX}_{name}_world"
            physical = f"{PREFIX}_{name}_physical"
            admitted = stem + "_admitted"
            lean.extend(
                [
                    f"def {evidence} : Evidence := {term(r['bounds'], False)}",
                    theorem(admitted, f"Admits {evidence} {exact_world}"),
                    theorem(
                        stem + "_exists",
                        f"∃ w, Physical w ∧ Admits {evidence} w",
                        pair([exact_world, physical, admitted]),
                    ),
                ]
            )
            clauses, proofs = [], []
            hyp = f"∀ w, Physical w → Admits {evidence} w → "
            for i, a in enumerate(OPTIONS):
                info = r["options"][a]
                fn, params = guards(lean, stem + "_" + a.lower(), evidence, i, info)
                args = ["obs", "phy", *params] if info["hidden"] else ["obs", *params]
                label = option_name(stem, a)
                goal = pred("w", i, info["hidden"])
                lean.append(
                    theorem(
                        label,
                        hyp + goal,
                        "fun _ phy obs => " + fn + " " + " ".join(args),
                    )
                )
                clauses.append(goal)
                proofs.append(f"{label} w phy obs")
            lean.append(
                theorem(
                    stem + "_source",
                    hyp + all_of(clauses),
                    "fun w phy obs => " + pair(proofs),
                )
            )

    if "base" in report["readings"]:
        for role in CORE:
            name = "twin" if role == 5 else f"omit_{role}"
            if name not in report["readings"]:
                continue
            for band in ("within_2px", "within_3px"):
                suffix = "_px2" if band == "within_2px" else ""
                p = f"{PREFIX}_base{suffix}"
                q = f"{PREFIX}_{name}{suffix}"
                first = report["readings"]["base"][band]["answer"]
                alt = report["readings"][name][band]["answer"]
                i, option = next(
                    (i, x) for i, x in enumerate(OPTIONS) if (x in first) != (x in alt)
                )
                held = q + "_held"
                formula = f"heldRoles {role} {p}_rgb {q}_rgb"
                lean.append(theorem(held, formula))
                claim = (
                    f"∃ w z, Admits {p}_rgb w ∧ Admits {q}_rgb z ∧ {formula} ∧ "
                    + pred("w", i, option in first)
                    + " ∧ "
                    + pred("z", i, option in alt)
                )
                lean.append(
                    theorem(
                        q + "_held_disagrees",
                        claim,
                        pair(
                            [
                                f"{PREFIX}_base_world",
                                f"{PREFIX}_{name}_world",
                                p + "_admitted",
                                q + "_admitted",
                                held,
                                f"{PREFIX}_base_world_{option.lower()}",
                                f"{PREFIX}_{name}_world_{option.lower()}",
                            ]
                        ),
                    )
                )
    return lean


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

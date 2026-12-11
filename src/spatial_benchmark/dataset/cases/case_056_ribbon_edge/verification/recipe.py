"""Check local rim connections, finite length certificates and held-source alternatives."""

from math import isclose
from pathlib import Path

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.dataset.packets.originals import image_path, original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import interval, theorem
from spatial_benchmark.verification.recipe import Recipe

from spatial_benchmark.dataset.cases.case_056_ribbon_edge.geometry import (
    OPTIONS,
    Record,
    audit,
    cuff_rows,
    extended_mm,
)
from spatial_benchmark.dataset.cases.case_056_ribbon_edge.layout import (
    CORE,
    QUERY,
    TWIN,
    WORLD_NAMES,
    layout,
    role_state,
)
from .rgb import read_packet

PREFIX = "ribbon_edge"
STATES = {"base": "base", "twin": TWIN}
STATES.update({world: world for world in WORLD_NAMES if world not in STATES.values()})
ASSUMPTIONS = [
    "Both neutral, parallel banks are portions of the stipulated closed band. Each keyed mouth has a single or double green bore and a unique fixed green side visible in the corresponding bank survey.",
    "The temporary tracers run continuously along the local edges and end at the two full-width bars. The orange/blue sample beside the same green fixture therefore binds the physical edge across the return.",
    "A simple route reaches the lower bank after one or three returns. Along one rim, repeated vertices or complete laps can only add length. Three returns alternate and take two full straight-bank spans between them.",
    "The measured plaques and calibrated rulers bound all four return lengths, independent clasp positions and the length of detached stock. The band continues flat from each measured clasp to either keyed mouth.",
]


def validate(authored: Record, native: Record) -> list[str]:
    if (
        authored != layout()
        or native["authored_layout"] != authored
        or native["stage"] != "dressed"
    ):
        raise ValueError("The native scene does not match the approved band layout.")
    for capture in native["captures"]:
        submit = capture["findings"]
        role, state = role_state(capture["variant"], capture["view"])
        node = authored["worlds"][state]
        if (
            (submit["role"], submit["world"]) != (role, state)
            or submit["size_px"] != [1640, 1230]
            or not submit["orthographic"]
            or submit["engine"] != "CYCLES"
            or submit["device"] != "CPU"
        ):
            raise ValueError(
                "Expected actual calibrated native-resolution CPU captures."
            )
        if role in (1, 2):
            index = role - 1
            expected = cuff_rows(node, index)
            expected = [
                [[v * 0.001 for v in p] for p in pair]
                for pair in (expected[0], expected[-1])
            ]
            w = node["band_width"] / 2
            radius = node["return_radius"]
            hub = submit["axial_hub_radius_m"] * 1000
            clear = radius - w - hub - 0.60
            if (
                clear < 10
                or 66 - w - 0.6 < 12
                or 2 * radius - w - 1.2 < 100
                or submit["shoe_radius_m"] * 1000 + 0.6 >= radius
                or submit["row_endpoints_m"] != expected
                or not isclose(
                    submit["extension_mm"], extended_mm(node, index), abs_tol=1e-6
                )
                or not submit["mouth_complete"]
            ):
                raise ValueError(
                    "A twisted leg, curved return or mouth does not clear and join its physical guide."
                )
        if role in (3, 4):
            side = "upper" if role == 3 else "lower"
            for letter, clip in submit["clasps"].items():
                if [clip["run_edge"], clip["at_mm"]] != node[f"{side}_clasps"][letter]:
                    raise ValueError(
                        "The photographed clasp is displaced relative to its rim."
                    )
        if role == 5 and submit["tape_length_mm"] != node["tape_length"]:
            raise ValueError(
                "The pictured straight tape differs from its measured stock."
            )
    return ASSUMPTIONS + [
        "The smallest upstream radial gap from the fabric to the 16 mm hub is 11.4 mm. The fixed convex return shoe occupies only the outward semicircle. The axle posts stand at least 13.4 mm laterally outside the ribbon thickness, and the approach strips retain over 106 mm between levels.",
    ]


def labels(_world: Record) -> dict[str, str]:
    truth = audit()
    return {a: truth[STATES[a]]["answer"] for a in ("base", "twin")}


def exact(node: Record) -> Record:
    return {
        "span": node["straight_length"],
        "left": node["return_lengths"][0],
        "right": node["return_lengths"][1],
        "tape": node["tape_length"],
        "leftSwap": node["swaps"][0],
        "rightSwap": node["swaps"][1],
        "pairs": {
            k: [
                [bool(e), x]
                for e, x in (node["upper_clasps"][k], node["lower_clasps"][k])
            ]
            for k in OPTIONS
        },
    }


def enclose(data: Record) -> Record:
    def box(n: int) -> list[int]:
        return [n, n]

    return {k: box(data[k]) for k in ("span", "left", "right", "tape")} | {
        "leftSwap": data["leftSwap"],
        "rightSwap": data["rightSwap"],
        "pairs": {
            code: [[e, box(x)] for e, x in values]
            for code, values in data["pairs"].items()
        },
    }


def observations(rows: Record) -> Record:
    upper_span, lower_span = (rows[i]["bank_span_mm"] for i in ("3", "4"))
    span = [max(upper_span[0], lower_span[0]), min(upper_span[1], lower_span[1])]
    if span[0] >= span[1]:
        raise ValueError("The upper and lower surveys disagree on scale.")
    return {
        "span": span,
        "left": [rows["1"]["edge_length"]["mm"] + x for x in (-7, 7)],
        "right": [rows["2"]["edge_length"]["mm"] + x for x in (-7, 7)],
        "tape": rows["5"]["stock_band_mm"],
        "leftSwap": rows["1"]["swaps_fixed_green_side"],
        "rightSwap": rows["2"]["swaps_fixed_green_side"],
        "pairs": {
            code: [
                [
                    rows[i]["clasps"][code]["plain_side"],
                    rows[i]["clasps"][code]["x_band_mm"],
                ]
                for i in ("3", "4")
            ]
            for code in OPTIONS
        },
    }


def decisions(chart: Record) -> Record:
    routes = {}
    left, right, span, tape = (chart[k] for k in ("left", "right", "span", "tape"))
    long_cost = min(2 * left[0] + right[0], left[0] + 2 * right[0]) + 2 * span[0]
    if long_cost <= tape[1]:
        raise ValueError("The long detour is no longer excluded by the stock length.")
    for code, ((ue, u), (le, v)) in chart["pairs"].items():
        costs = [
            [left[0] + u[0] + v[0], left[1] + u[1] + v[1]],
            [
                right[0] + 2 * span[0] - u[1] - v[1],
                right[1] + 2 * span[1] - u[0] - v[0],
            ],
        ]
        matches = [(ue != le) == chart["leftSwap"], (ue != le) == chart["rightSwap"]]
        yes = any(
            ok and cost[1] <= tape[0] for ok, cost in zip(matches, costs, strict=True)
        )
        no = all(
            not ok or cost[0] > tape[1] for ok, cost in zip(matches, costs, strict=True)
        )
        if yes == no:
            raise ValueError(f"Calibrated lengths fail to resolve option {code}.")
        distances = [c for c, ok in zip(costs, matches, strict=True) if ok]
        routes[code] = {
            "fits": yes,
            "one_return_compatible": matches,
            "one_return_length_bounds_mm": costs,
            "guard_mm": (
                tape[0] - min(c[1] for c in distances)
                if yes
                else min(c[0] for c in distances) - tape[1]
                if distances
                else None
            ),
        }
    return {
        "answer": "".join(a for a, r in routes.items() if r["fits"]),
        "three_return_lower_mm": long_cost,
        "options": routes,
    }


def source(root: Path, authored: Record, native: Record) -> Record:
    receipts = {(r["variant"], r["view"]): r for r in native["captures"]}
    images = {}
    for name, rows in original_images(root).items():
        if [row["view"] for row in rows] != list(CORE):
            raise ValueError("The five original roles changed order or membership.")
        images[name] = {}
        for row in rows:
            captured = receipts[name, row["view"]]
            if captured["sha256"] != row["sha256"]:
                raise ValueError("An original has lost its exact capture hash.")
            images[name][row["view"]] = (
                image_path(root, row["path"]),
                captured["findings"],
            )
    controls = root / "private/control-originals"
    if controls.is_dir():
        for r in native["captures"]:
            if r["view"] in CORE:
                continue
            f = r["findings"]
            name, role = f["world"], f["role"]
            p = controls / name / f"{role:02d}.png"
            if sha(p.read_bytes()) != r["sha256"]:
                raise ValueError(
                    "A held-original alternative changed its frozen capture bytes."
                )
            images.setdefault(name, {})[role] = (p, f)
    result = {}
    audited = audit()
    for name, items in images.items():
        result[name] = {}
        for allowance in (2, 3):
            paths = {r: p for r, (p, _) in items.items()}
            info = {r: d for r, (_, d) in items.items()}
            decoded = read_packet(paths, info, allowance)
            bounds = observations(decoded)
            checked = decisions(bounds)
            if checked["answer"] != audited[STATES[name]]["answer"]:
                raise ValueError(
                    "The rendered source and exact world yield different verdicts."
                )
            result[name][f"within_{allowance}px"] = {
                "metrology": decoded,
                "bounds": bounds,
                **checked,
            }
    return {"assumptions": ASSUMPTIONS, "readings": result}


def pair(words: list[str]) -> str:
    return "⟨" + ", ".join(words) + "⟩"


def vector(words: list[str]) -> str:
    return "(fun i => #v[" + ", ".join(words) + "].get i)"


def chart(data: Record, concrete: bool) -> str:
    numeric = str if concrete else interval
    columns = [numeric(data[k]) for k in ("span", "left", "right", "tape")]
    columns.extend(str(data[k]).lower() for k in ("leftSwap", "rightSwap"))
    loc = [
        pair([pair([str(e).lower(), numeric(x)]) for e, x in data["pairs"][c]])
        for c in OPTIONS
    ]
    columns.append(vector(loc))
    stat = pair(columns)
    return pair(["1", stat]) if concrete else stat


def pred(name: str, i: int, good: bool) -> str:
    target = f"Fits {name} {i}"
    return target if good else "¬ " + target


def all_of(items: list[str]) -> str:
    return " ∧ ".join(f"({v})" for v in items)


def emit_world(authored: Record, public: dict[str, str], _report: Record) -> list[str]:
    lean = [
        "open RibbonEdge",
        "set_option maxRecDepth 4096",
        "set_option maxHeartbeats 2500000",
        "#print axioms RibbonEdge.alternateReturns",
        "#print axioms RibbonEdge.threeCosts",
    ]
    truth = audit()
    for name, state in STATES.items():
        stem = f"{PREFIX}_{name}"
        w = stem + "_world"
        node = exact(authored["worlds"][state])
        v = decisions(enclose(node))["answer"]
        if v != truth[state]["answer"] or (name in public and public[name] != v):
            raise ValueError(
                "The finite four-route model disagrees with the geometric graph."
            )
        lean.append(f"def {w} : World := {chart(node, concrete=True)}")
        lean.append(theorem(stem + "_physical", f"Physical {w}"))
        findings = []
        for i, code in enumerate(OPTIONS):
            findings.append(pred(w, i, code in v))
            lean.append(theorem(f"{stem}_world_{code.lower()}", findings[-1]))
        lean.append(theorem(stem + "_gt", all_of(findings)))
    return lean


def emit_source(
    options: dict[str, str], _archive: dict[str, str], report: Record
) -> list[str]:
    if options != OPTIONS:
        raise ValueError("The four clasp-pair claims changed their released wording.")
    lean = []
    for name, readings in report["readings"].items():
        for band, r in readings.items():
            stem = f"{PREFIX}_{name}" + ("_px2" if band == "within_2px" else "")
            e = stem + "_rgb"
            w = f"{PREFIX}_{name}_world"
            adm = stem + "_admitted"
            lean.extend(
                [
                    f"def {e} : Evidence := {chart(r['bounds'], concrete=False)}",
                    theorem(adm, f"Admits {e} {w}"),
                    theorem(
                        stem + "_exists",
                        f"∃ w, Physical w ∧ Admits {e} w",
                        pair([w, f"{PREFIX}_{name}_physical", adm]),
                    ),
                ]
            )
            goals, ret = [], []
            h = f"∀ w, Physical w → Admits {e} w → "
            for i, code in enumerate(OPTIONS):
                yes = code in r["answer"]
                g = stem + "_" + code.lower() + "_route_guard"
                predicate = "guardIn" if yes else "guardOut"
                lean.append(theorem(g, f"{predicate} {e} {i}"))
                statement = pred("w", i, yes)
                name_option = option_name(stem, code)
                proof = (
                    f"fun _ _ obs => certifyIn obs {g}"
                    if yes
                    else f"fun _ phy obs => certifyOut obs phy {g}"
                )
                lean.append(theorem(name_option, h + statement, proof))
                goals.append(statement)
                ret.append(f"{name_option} w phy obs")
            lean.append(
                theorem(
                    stem + "_source", h + all_of(goals), "fun w phy obs => " + pair(ret)
                )
            )

    if "base" in report["readings"]:
        for i in CORE:
            name = "twin" if i == 5 else f"omit_{i}"
            if name not in report["readings"]:
                continue
            for band in ("within_2px", "within_3px"):
                sfx = "_px2" if band == "within_2px" else ""
                a = f"{PREFIX}_base{sfx}"
                b = f"{PREFIX}_{name}{sfx}"
                L = report["readings"]["base"][band]["answer"]
                R = report["readings"][name][band]["answer"]
                j, code = next(
                    (j, c) for j, c in enumerate(OPTIONS) if (c in L) != (c in R)
                )
                held = b + "_held_roles"
                formula = f"heldRoles {i} {a}_rgb {b}_rgb"
                lean.append(theorem(held, formula))
                claim = f"∃ w z, Admits {a}_rgb w ∧ Admits {b}_rgb z ∧ {formula} ∧ "
                claim += pred("w", j, code in L) + " ∧ " + pred("z", j, code in R)
                lean.append(
                    theorem(
                        b + "_held_underdetermined",
                        claim,
                        pair(
                            [
                                f"{PREFIX}_base_world",
                                f"{PREFIX}_{name}_world",
                                a + "_admitted",
                                b + "_admitted",
                                held,
                                "by decide",
                                "by decide",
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

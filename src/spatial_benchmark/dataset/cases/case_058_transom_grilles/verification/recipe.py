"""Connect the measured metal silhouettes and component certificates to Lean."""

from math import ceil, floor
from pathlib import Path

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.packets.originals import image_path, original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe

from spatial_benchmark.dataset.cases.case_058_transom_grilles.geometry import (
    ORDER,
    audit,
    reading,
    seated,
    survey_rear,
    translated,
)
from spatial_benchmark.dataset.cases.case_058_transom_grilles.layout import (
    ADDITIONAL_STATES,
    CORE,
    OPTIONS,
    QUERY,
    STATES,
    geometry,
    state_for,
)

from .rgb import read_packet

SCALE = 10000
EDGE_PAD = 0.029
KEY_PAD = 0.036
RING_PAD = 0.029
PREFIX = "transom_grille"
WORLDS = STATES | {f"omit_{s}": s for s in ADDITIONAL_STATES}


def serial(values: dict[str, set[tuple[int, int]]]) -> Record:
    return {name: [list(v) for v in sorted(values[name])] for name in ORDER}


def key_mode(actual_key: list[float], reflected: bool) -> list[float]:
    return [11 - x if reflected else x for x in actual_key]


def check_geometry(plan: Record, rendered: Record) -> list[str]:
    if (
        plan != geometry()
        or rendered["authored_layout"] != plan
        or rendered["stage"] != "dressed"
    ):
        raise ValueError("Native camera pool and checked grille layout differ.")
    audit()
    found = set()
    for row in rendered["captures"]:
        role, state = state_for(row["variant"], row["view"])
        facts = row["findings"]
        if (facts["role"], facts["state"], facts["device"], facts["camera_type"]) != (
            role,
            state,
            "CPU",
            "ORTHO",
        ):
            raise ValueError(
                "A measured role is outside the locked square-on capture chart."
            )
        found.add((role, state))
        front, rear, flipped, marks = seated(state)
        parts = facts["parts"]
        if role < 4:
            sheets = [parts] if role < 3 else [parts["front"], parts["rear"]]
            for sheet in sheets:
                plate = sheet["plate"]
                right = role == 3 and plate == "rear" and flipped
                expect = (
                    front if plate == "front" else rear if right else survey_rear(rear)
                )
                if (
                    sheet["mask"] != serial(expect)
                    or not sheet["watertight"]
                    or not sheet["solid_connected"]
                    or sheet["signed_volume_m3"] <= 0
                ):
                    raise ValueError(
                        "A physical sheet does not realize its supported aperture shape."
                    )
                keys = [k[0] for k in sheet["through_keys"]]
                authored_keys = (
                    [0.44]
                    if plate == "front"
                    else [-1.04, -0.60]
                    if role == 3
                    else [0.24, 0.68]
                )
                if keys != key_mode(authored_keys, right):
                    raise ValueError(
                        "The actual through-hole tag does not match its seated face."
                    )
                if sheet["outline"][1][1] >= sheet["outline"][0][1]:
                    raise ValueError("The real top tongue no longer protrudes.")
            if role == 3 and (
                parts["seating_reflected"] != flipped
                or not parts["contact_faces"]
                or parts["upper_socket"] != [5.169, 5.831]
                or parts["rear"]["translation_rows"] != int(translated(state))
            ):
                raise ValueError(
                    "Both plates must seat flush with their true top tongue."
                )
        elif role == 6:
            if parts["lower"] != translated(state):
                raise ValueError(
                    "Installed locking pin and translated rear plate disagree."
                )
        else:
            for k, b in parts["bays"].items():
                (
                    x,
                    y,
                    _,
                ) = b["chart_corners"][0]
                if [[x + u + 0.5, y + v + 0.5] for u, v in marks[k]] != [
                    p[:2] for p in b["ring_centers"]
                ]:
                    raise ValueError(
                        "The actual rings do not reference the queried plate cores."
                    )
    standard = {(r, s) for r in CORE for s in STATES.values()}
    extra = {(r, s) for r in CORE for s in ADDITIONAL_STATES}
    if not standard <= found or found - standard not in (set(), extra):
        raise ValueError("Missing a complete photographed source or alternate.")
    return [
        "Each grille is a single connected, manifold extrusion with real positive-width through-apertures and drilled tag holes.",
        "The two-hole side key fixes facing, the fitted vertical pin selects two of the three physically cut rear rows, and the two surveyed metal surfaces meet flush.",
        "The front bay labels and measured ring centers identify the same physical chart of the normal visible transom opening.",
        "Single-panel connectivity, equal union and matched ring-local exits cannot distinguish the options.",
    ]


def archive(_world: Record) -> dict[str, str]:
    return {name: reading(state)["answer"] for name, state in STATES.items()}


def authored(state: str) -> Record:
    a, b, flip, rings = seated(state)
    return {
        "front": serial(a),
        "rear": serial(survey_rear(b)),
        "rings": {k: sorted([list(p) for p in v]) for k, v in rings.items()},
        "dims": [3750, 2900, 0, 0, 0, -50400, 63200 if flip else -63200],
        "slide": translated(state),
    }


def interval(lo: float, hi: float, pad: float) -> list[int]:
    return [floor((lo - pad) * SCALE), ceil((hi + pad) * SCALE)]


def decoded(state: str, paths: dict[int, Path], views: dict[int, Record]) -> Record:
    data = read_packet(paths)
    a, b = data["front"], data["rear"]
    m = data["mounted"]
    rings = {k: v["cells"] for k, v in data["rings"].items()}
    exact = authored(state)
    if data["detent"]["lower"] != exact["slide"] or not b["repeated_row_verified"]:
        raise ValueError(
            "The raw lock or repeated outer row contradicts the registered aperture graph."
        )
    if (a["cells"], b["cells"], rings) != (
        exact["front"],
        exact["rear"],
        exact["rings"],
    ):
        raise ValueError(
            "Pixel aperture, bridge or ring result contradicts the exact photographed object."
        )
    for name in ("loose", "mounted"):
        actual = (
            views[2]["findings"]["pixels"]["keys"]
            if name == "loose"
            else views[3]["findings"]["pixels"]["rear"]["keys"]
        )
        for x, y in m[f"{name}_paired_holes_px"]:
            if min(max(abs(x - u), abs(y - v)) for u, v in actual) > 1.6:
                raise ValueError(
                    "The decoded through-key does not match its physical circular center."
                )
    for role in (4, 5):
        for key, row in views[role]["findings"]["pixels"].items():
            for u, v in data["rings"][key]["native_centers"]:
                if (
                    min(max(abs(x - u), abs(y - v)) for x, y in row["ring_centers"])
                    > 1.6
                ):
                    raise ValueError(
                        "The measured ring position misses its rendered physical center."
                    )
    core = interval(
        min(a["core_range"][0], b["core_range"][0]),
        max(a["core_range"][1], b["core_range"][1]),
        EDGE_PAD,
    )
    link = interval(
        min(a["bridge_range"][0], b["bridge_range"][0]),
        max(a["bridge_range"][1], b["bridge_range"][1]),
        EDGE_PAD,
    )
    key_lo, key_set = [interval(x, x, KEY_PAD) for x in m["signed_keys_grid"]]
    marker = max(q["max_center_error_cells"] for q in data["rings"].values())
    bands = [
        core,
        link,
        [0, 310],
        [0, 430],
        [0, ceil((marker + RING_PAD) * SCALE)],
        key_lo,
        key_set,
    ]
    if any(not q[0] <= v <= q[1] for q, v in zip(bands, exact["dims"], strict=True)):
        raise ValueError(
            "The measured intervals exclude their evaluated physical world."
        )
    shift = bands[2][1] + bands[3][1]
    divisors = 118 / SCALE
    if not (
        shift + bands[4][1] < core[0]
        and shift < link[0]
        and shift + max(core[1], link[1]) < 5000
    ):
        raise ValueError(
            "The complete measured geometry and shifts can no longer promise the same topology."
        )
    margins = {
        "common_clear_bridge_mm": 2 * (link[0] - shift) * divisors,
        "blocked_cell_gap_mm": (5000 - max(core[1], link[1]) - shift) * divisors,
        "marked_core_guard_mm": (core[0] - shift - bands[4][1]) * divisors,
    }
    if data["answer"] != reading(state)["answer"]:
        raise ValueError("Measured and exact aperture topology disagree.")
    return data | {
        "chart": {"front": a["cells"], "rear": b["cells"], "rings": rings},
        "dimension_bands": bands,
        "margins": margins,
    }


def source(root: Path, _layout: Record, native: Record) -> Record:
    items = original_images(root)
    extra = root / "private/control-originals"
    cases = {}
    for name, state in WORLDS.items():
        if name not in items and not extra.exists():
            continue
        v = {
            r["findings"]["role"]: r
            for r in native["captures"]
            if r["findings"]["state"] == state
        }
        if name in items:
            if [r["view"] for r in items[name]] != list(CORE):
                raise ValueError(
                    "The frozen source does not present the six necessary roles."
                )
            ps = {r["view"]: image_path(root, r["path"]) for r in items[name]}
        else:
            ps = {i: extra / state / f"{i:02}.png" for i in CORE}
        if any(sha(p.read_bytes()) != v[i]["sha256"] for i, p in ps.items()):
            raise ValueError("The source PNG does not match its evaluated scene.")
        cases[name] = decoded(state, ps, v)
    return {
        "scope": "Arbitrary admitted physical geometry and sign-bounded facing, with each registered visible aperture and marker fixed by the measured native classification.",
        "sources": cases,
    }


def tuple_term(xs: list[str]) -> str:
    return "⟨" + ", ".join(xs) + "⟩"


def vector(xs: list[str]) -> str:
    return "#v[" + ", ".join(xs) + "]"


def cell(a: list[int] | tuple[int, int]) -> str:
    return str(a[0] + 5 * a[1])


def cells(ps: list[list[int]] | list[tuple[int, int]]) -> str:
    return "[" + ", ".join(map(cell, ps)) + "]"


def chart(value: Record) -> str:
    fs = []
    for p in ("front", "rear"):
        fs.append(
            "(fun k c => ("
            + vector([cells(value[p][n]) for n in ORDER])
            + ".get k).contains c)"
        )
    for i in (0, 1):
        fs.append(
            "(fun k => "
            + vector([cell(value["rings"][n][i]) for n in ORDER])
            + ".get k)"
        )
    return tuple_term(fs)


def endpoints(values: list[list[int]]) -> str:
    return tuple_term([tuple_term(list(map(str, v))) for v in values])


def exact_trace(s: str) -> Record:
    r = reading(s)
    a = authored(s)
    # Reachability is symmetric, but the certificate starts at the first of the
    # sorted ring centers to match the shared chart representation.
    from spatial_benchmark.dataset.cases.case_058_transom_grilles.paths import path

    paths = {}
    scopes = {}
    for label, index in r["patches"].items():
        open_cells = set(map(tuple, index["common_cells"]))
        s_, t = map(tuple, a["rings"][label])
        paths[label] = path(open_cells, s_, t)
        scopes[label] = [p for p in sorted(open_cells) if path(open_cells, s_, p)]
    return {"answer": r["answer"], "path_witnesses": paths, "reachable": scopes}


def cert(t: str, label: str, trace: Record) -> str:
    i = ORDER.index(label)
    result = trace["path_witnesses"][label]
    if result:
        ans = f"(Reach.stay {cell(result[0])} (by decide))"
        for p in result[1:]:
            ans = f"(Reach.next {cell(p)} {ans} (by decide) (by decide))"
        return ans
    reg = (
        f"(fun c : Cell => ({cells(trace['reachable'][label])} : List Cell).contains c)"
    )
    return (
        "noReach (m := overlap "
        + t
        + ".chart (evidencePhase "
        + t
        + ") "
        + t
        + ".slide "
        + str(i)
        + ") (reg := "
        + reg
        + ") (by decide) (by decide) (by decide)"
    )


def verdicts(stem: str, world: str, data: Record, arbitrary: bool) -> list[str]:
    e = f"{stem}_evidence"
    h = "h" if arbitrary else f"{stem}_compatible"
    prefix = f"∀ w, Admits {e} w → " if arbitrary else ""
    intro = "fun w h => " if arbitrary else ""
    output = []
    goals = []
    arguments = []
    for i, label in enumerate(ORDER):
        positive = label in data["answer"]
        goal = ("" if positive else "¬ ") + f"answer {world} {i}"
        name = option_name(stem, label)
        path_cert = cert(e, label, data)
        if positive:
            proof = f"(answerMatches (k:={i}) {h} (by decide)).mpr {path_cert}"
        else:
            proof = f"fun p => ({path_cert}) ((answerMatches (k:={i}) {h} (by decide)).mp p)"
        output.append(theorem(name, prefix + goal, intro + proof))
        goals.append("(" + goal + ")")
        arguments.append(name + (" w h" if arbitrary else ""))
    agg = f"{stem}_source" if arbitrary else f"{stem.removesuffix('_exact')}_gt"
    output.append(
        theorem(agg, prefix + " ∧ ".join(goals), intro + tuple_term(arguments))
    )
    scope = f"{stem}_geometry"
    output.append(
        theorem(
            scope,
            prefix + f"stableGeometry {world}",
            intro + f"checkedGeometry {h} (by decide)",
        )
    )
    return output


def emit_world(plan: Record, labels: dict[str, str], _obs: Record) -> list[str]:
    if plan != geometry():
        raise ValueError(
            "Source build does not match the staged exact grille geometry."
        )
    output = [
        "open Transom",
        "set_option maxHeartbeats 10000000",
        "#print axioms Transom.noReach",
        "#print axioms Transom.checkedGeometry",
        "#print axioms Transom.checkedPhase",
    ]
    for name, state in WORLDS.items():
        stem = f"{PREFIX}_{name}"
        w, e = f"{stem}_world", f"{stem}_exact_evidence"
        data = authored(state)
        t = chart(data)
        xs = tuple_term(list(map(str, data["dims"])))
        bands = endpoints([[x, x] for x in data["dims"]])
        output.extend(
            [
                f"def {w} : World := ⟨{t}, {xs}, 1, {str(data['slide']).lower()}⟩",
                f"def {e} : Evidence := ⟨{w}.chart, {bands}, {w}.slide⟩",
                theorem(
                    stem + "_exact_compatible",
                    f"Admits {e} {w}",
                    "⟨rfl,by decide,by decide,rfl⟩",
                ),
            ]
        )
        result = exact_trace(state)
        if name in labels and result["answer"] != labels[name]:
            raise ValueError("Exact answer mismatch.")
        output.extend(verdicts(stem + "_exact", w, result, False))
    return output


def emit_source(
    options: dict[str, str], _labels: dict[str, str], scope: Record
) -> list[str]:
    if options != OPTIONS:
        raise ValueError("The option map differs from the measured frame labels.")
    lines = []
    for name, row in scope["sources"].items():
        stem = f"{PREFIX}_{name}"
        e, w = f"{stem}_evidence", f"{stem}_world"
        t = chart(row["chart"])
        lines.append(
            f"def {e} : Evidence := ⟨{t}, {endpoints(row['dimension_bands'])}, {str(row['detent']['lower']).lower()}⟩"
        )
        lines.append(
            theorem(
                stem + "_compatible", f"Admits {e} {w}", "⟨rfl,by decide,by decide,rfl⟩"
            )
        )
        lines.append(
            theorem(
                stem + "_inhabited", f"∃ w, Admits {e} w", f"⟨{w},{stem}_compatible⟩"
            )
        )
        lines.extend(verdicts(stem, "w", row, True))
    return lines


RECIPE = Recipe(
    QUERY,
    PREFIX,
    source,
    emit_world,
    check_geometry,
    archive,
    option_proofs=emit_source,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
    multiple_select=True,
)

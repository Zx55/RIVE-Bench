"""Bind decoded physical calibration and native outline guards to Lean."""

from fractions import Fraction
from math import hypot, isclose, lcm
from pathlib import Path

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.dataset.packets.originals import image_path, original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import interval, theorem
from spatial_benchmark.verification.recipe import Recipe

from spatial_benchmark.dataset.cases.case_053_shrink_print.geometry import (
    OPTIONS,
    Record,
    plate_polygon,
    worlds,
)
from spatial_benchmark.dataset.cases.case_053_shrink_print.layout import (
    CORE,
    QUERY,
    TWIN,
    WORLD_NAMES,
    layout,
    role_state,
)
from .certificates import compare, exact_world, rounded_world, source_bands
from .rgb import read_packet

PREFIX = "shrink_print"
STATES = {"base": "base", "twin": TWIN}
STATES.update({world: world for world in WORLD_NAMES if world not in STATES.values()})
CONTRACT = [
    "Each physical 70 mm coupon stays wider than the opaque slot under all contractions. Material-axis identification marks appear on the rigid carrier and the ink ticks span the full film width.",
    "The unheated printed ink is a circular pigment field on actual film geometry. The center and signed color cross fix the direct material chart across the three separate film and receiver originals.",
    "The receivers are opaque plates in real inlay pockets. Their top faces, chart and registration plane agree to sheet/ink thickness.",
    "All camera records are genuinely axial. The extracted two-rule and signed-orthogonal-axis fits, not camera rotations supplied as an answer, establish each common film chart.",
    "Public uniform shrink is diagonal in the marked material axes. Each transformed disc fits precisely when all signed half-spaces contain its full directional support. A shifted center alone cannot decide a finite ellipse.",
]


def validate(authored: Record, render: Record) -> list[str]:
    if (
        authored != layout()
        or authored != render["authored_layout"]
        or render["stage"] != "dressed"
    ):
        raise ValueError("Expected the reviewed native shrink-print geometry.")
    for capture in render["captures"]:
        role, state = role_state(capture["variant"], capture["view"])
        got = capture["findings"]
        intended = authored["worlds"][state]
        if (
            (role, state) != (got["role"], got["world"])
            or got["device"] != "CPU"
            or got["engine"] != "CYCLES"
            or not got["orthographic"]
            or got["size_px"] != [1640, 1230]
        ):
            raise ValueError("Unexpected final camera or resolution.")
        if role in (1, 2):
            want = intended["factors"][role - 1] / 2
            rows = got["gauges"]
            measure = rows[1]["ends_xyz"][1][0] - rows[1]["ends_xyz"][0][0]
            if (
                not isclose(want, measure, abs_tol=1e-12)
                or min(got["coupon_widths_m"]) <= got["slit_width_m"] + 0.012
            ):
                raise ValueError(
                    "Gauge extent or physical transverse concealment disagrees."
                )
            if not got["ticks_span_coupon_width"] or not got["axis_mark_on_holder"]:
                raise ValueError("The coupon carries a visible transverse readout.")
        if role == 3:
            for name, dot in got["dots"].items():
                x, y, r = intended["dots"][name]
                if (
                    dot["center_xyz"][:2] != [x * 0.001, y * 0.001]
                    or dot["radius_m"] != r * 0.001
                ):
                    raise ValueError(
                        "Authored ink placement no longer matches the physical film."
                    )
        if role in (4, 5):
            for name, part in got["panels"].items():
                goal = intended["plates"][name]
                coords = [
                    [x * 0.001, y * 0.001, got["surface_plane_m"]]
                    for x, y in plate_polygon(goal)
                ]
                if (
                    part["corners_xyz"] != coords
                    or part["plane_m"] != got["surface_plane_m"]
                ):
                    raise ValueError(
                        "A panel's actual outline or common plane changed."
                    )
    return CONTRACT


def labels(_render: Record) -> dict[str, str]:
    info = worlds()
    return {name: info[STATES[name]]["answer"] for name in ("base", "twin")}


def source(root: Path, authored: Record, render: Record) -> Record:
    by_id = {(r["variant"], r["view"]): r for r in render["captures"]}
    images = {}
    for name, inputs in original_images(root).items():
        if [row["view"] for row in inputs] != list(CORE):
            raise ValueError(
                "The five required photographs changed order or membership."
            )
        images[name] = {}
        for row in inputs:
            native = by_id[name, row["view"]]
            if native["sha256"] != row["sha256"]:
                raise ValueError("A photo lost its bound CPU receipt.")
            images[name][row["view"]] = (
                image_path(root, row["path"]),
                native["findings"],
            )
    private = root / "private/control-originals"
    if private.is_dir():
        for native in render["captures"]:
            if native["view"] in CORE:
                continue
            find = native["findings"]
            name, role = find["world"], find["role"]
            path = private / name / f"{role:02d}.png"
            if sha(path.read_bytes()) != native["sha256"]:
                raise ValueError("A held-original alternative changed bytes.")
            images.setdefault(name, {})[role] = (path, find)
    truths = worlds()
    readings = {}
    for name, img in images.items():
        paths = {role: target for role, (target, _) in img.items()}
        found = {role: meta for role, (_, meta) in img.items()}
        readings[name] = {}
        for px in (2, 3):
            decoded = read_packet(paths, found, px)
            bands = source_bands(decoded, px)
            verified = compare(bands)
            if verified["answer"] != truths[STATES[name]]["answer"]:
                raise ValueError(
                    "The native measured options disagree with exact geometry."
                )
            readings[name][f"within_{px}px"] = {
                "decoded": decoded,
                "bands": bands,
                **verified,
            }
    return {"assumptions": CONTRACT, "readings": readings}


def common_den(obj: object) -> int:
    if isinstance(obj, Fraction):
        return obj.denominator
    if isinstance(obj, dict):
        return lcm(*(common_den(x) for x in obj.values()))
    if isinstance(obj, list):
        return lcm(*(common_den(x) for x in obj))
    return 1


def pair(nodes: list[str]) -> str:
    return "⟨" + ", ".join(nodes) + "⟩"


def vec4(nodes: list[str]) -> str:
    return "(fun i => #v[" + ", ".join(nodes) + "].get i)"


def vec2(nodes: list[int | Fraction | list[int]], denominator: int) -> str:
    return pair([entry(x, denominator) for x in nodes])


def entry(x: int | Fraction | list[int], denominator: int) -> str:
    if denominator:
        return str(x * denominator)
    return interval(x)


def band_term(data: Record, denominator: int = 0) -> str:
    objects = []
    for letter in OPTIONS:
        draw = data["spatial"][letter]
        sides = vec4(
            [
                pair([vec2(n, denominator), entry(h, denominator)])
                for n, h in draw["normals"]
            ]
        )
        objects.append(
            pair(
                [
                    vec2(draw["dot"], denominator),
                    entry(draw["radius"], denominator),
                    vec2(draw["panel"], denominator),
                    sides,
                ]
            )
        )
    stmt = pair([vec2(data["factors"], denominator), vec4(objects)])
    return pair([str(denominator), stmt]) if denominator else stmt


def pred(word: str, i: int, yes: bool) -> str:
    statement = f"Fits {word} {i}"
    return statement if yes else "¬ " + statement


def all_of(terms: list[str]) -> str:
    return " ∧ ".join(f"({word})" for word in terms)


def witness_offset(trial: Record, letter: str, j: int) -> list[int]:
    dot = trial["spatial"][letter]
    n = dot["normals"][j][0]
    x, y = (float(a * b) for a, b in zip(n, trial["factors"], strict=True))
    m = hypot(x, y)
    return [round(0.992 * dot["radius"] * value / m) for value in (x, y)]


def emit_world(authored: Record, archive: dict[str, str], _report: Record) -> list[str]:
    lines = [
        "open ShrinkPrint",
        "set_option maxRecDepth 8192",
        "set_option maxHeartbeats 2500000",
        "#print axioms ShrinkPrint.cauchyPair",
    ]
    truths = worlds()
    for name, state in STATES.items():
        data = exact_world(authored["worlds"][state])
        bands = rounded_world(data)
        cert = compare(bands)
        answer = cert["answer"]
        if answer != truths[state]["answer"] or (
            name in archive and answer != archive[name]
        ):
            raise ValueError(
                "An exact world has a different result from its authored archive."
            )
        denominator = common_den(data)
        stem = f"{PREFIX}_{name}"
        world = stem + "_world"
        lines.append(f"def {world} : World := {band_term(data, denominator)}")
        lines.append(theorem(stem + "_physical", f"Physical {world}"))
        statements = []
        for i, letter in enumerate(OPTIONS):
            fits = letter in answer
            claim = pred(world, i, fits)
            statements.append(claim)
            lines.append(theorem(stem + "_world_" + letter.lower(), claim))
            if not fits:
                j = next(
                    j
                    for j, row in enumerate(cert["verdicts"][letter]["sides"])
                    if row["out"]
                )
                a, b = witness_offset(data, letter, j)
                statement = f"OutsidePoint {world} {i} {j} ({a * denominator}) ({b * denominator}) 1"
                lines.append(theorem(stem + "_outside_" + letter.lower(), statement))
        lines.append(theorem(stem + "_gt", all_of(statements)))
    return lines


def emit_source(
    options: dict[str, str], _archive: dict[str, str], report: Record
) -> list[str]:
    if options != OPTIONS:
        raise ValueError("The public printed-spot claims have changed.")
    lines = []
    for name, read in report["readings"].items():
        for width, row in read.items():
            stem = f"{PREFIX}_{name}" + ("_px2" if width == "within_2px" else "")
            exact = f"{PREFIX}_{name}_world"
            evidence = stem + "_rgb"
            feasible = stem + "_admitted"
            lines.extend(
                [
                    f"def {evidence} : Evidence := {band_term(row['bands'])}",
                    theorem(feasible, f"Admits {evidence} {exact}"),
                    theorem(
                        stem + "_exists",
                        f"∃ w, Physical w ∧ Admits {evidence} w",
                        pair([exact, f"{PREFIX}_{name}_physical", feasible]),
                    ),
                ]
            )
            used = []
            goals = []
            prefix = f"∀ w, Admits {evidence} w → "
            for i, letter in enumerate(OPTIONS):
                fit = letter in row["answer"]
                check = stem + "_" + letter.lower() + "_sides"
                if fit:
                    lines.append(theorem(check, f"∀ j, guardedIn {evidence} {i} j"))
                    fn = "certifyIn"
                else:
                    j = next(
                        j
                        for j, side in enumerate(row["verdicts"][letter]["sides"])
                        if side["out"]
                    )
                    lines.append(theorem(check, f"guardedOut {evidence} {i} {j}"))
                    fn = "certifyOut"
                verdict = option_name(stem, letter)
                claim = pred("w", i, fit)
                lines.append(
                    theorem(verdict, prefix + claim, f"fun _ obs => {fn} obs {check}")
                )
                used.append(f"{verdict} w h")
                goals.append(claim)
            lines.append(
                theorem(
                    stem + "_source", prefix + all_of(goals), "fun w h => " + pair(used)
                )
            )

    if "base" in report["readings"]:
        for role in CORE:
            name = "twin" if role == 5 else f"omit_{role}"
            if name not in report["readings"]:
                continue
            for width in ("within_2px", "within_3px"):
                suffix = "_px2" if width == "within_2px" else ""
                base = f"{PREFIX}_base{suffix}"
                alt = f"{PREFIX}_{name}{suffix}"
                yes = report["readings"]["base"][width]["answer"]
                no = report["readings"][name][width]["answer"]
                i, letter = next(
                    (i, a) for i, a in enumerate(OPTIONS) if (a in yes) != (a in no)
                )
                holds = alt + "_held_roles"
                lines.append(theorem(holds, f"heldRoles {role} {base}_rgb {alt}_rgb"))
                proof = f"∃ w z, Admits {base}_rgb w ∧ Admits {alt}_rgb z ∧ heldRoles {role} {base}_rgb {alt}_rgb ∧ "
                proof += (
                    pred("w", i, letter in yes) + " ∧ " + pred("z", i, letter in no)
                )
                lines.append(
                    theorem(
                        alt + "_held_underdetermined",
                        proof,
                        pair(
                            [
                                f"{PREFIX}_base_world",
                                f"{PREFIX}_{name}_world",
                                base + "_admitted",
                                alt + "_admitted",
                                holds,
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
    validate,
    labels,
    option_proofs=emit_source,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
    multiple_select=True,
)

"""Bind measured guides and source-stable sweep decisions to Lean."""

from fractions import Fraction
from pathlib import Path

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.packets.originals import image_path, original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe

from spatial_benchmark.dataset.cases.case_051_mill_rail_turns.geometry import (
    DATA,
    audit,
    resolve,
)
from spatial_benchmark.dataset.cases.case_051_mill_rail_turns.layout import (
    ADDITIONAL_STATES,
    CORE,
    OPTIONS,
    QUERY,
    STATES,
    geometry,
    state_for,
)

from .rgb import read_packet
from .sweep import MM, bounds, cells, classify

PREFIX = "mill_rail"
WORLDS = STATES | {f"omit_{s}": s for s in ADDITIONAL_STATES}


def mm(value: int | float) -> int:
    n = Fraction(str(value)) * MM
    if n.denominator != 1:
        raise ValueError("The exact physical part is not a millimeter quantity.")
    return n.numerator


def exact(state: str) -> Record:
    rail, lanes = resolve(state)
    return {
        "length": mm(rail["right"]) - mm(rail["left"]),
        "radius": mm(rail["radius"]),
        "lanes": {
            key: [
                *map(mm, route["widths"]),
                mm(route["clip"]),
                mm(DATA["guide_length"]),
            ]
            for key, route in lanes.items()
        },
    }


def check_geometry(layout: Record, rendered: Record) -> list[str]:
    if (
        layout != geometry()
        or layout != rendered["authored_layout"]
        or rendered["stage"] != "dressed"
    ):
        raise ValueError("The recorded guide layout does not match.")
    seen = set()
    for row in rendered["captures"]:
        role, state = state_for(row["variant"], row["view"])
        seen.add((role, state))
        item = row["findings"]
        if (item["role"], item["state"], item["camera_type"], item["device"]) != (
            role,
            state,
            "ORTHO",
            "CPU",
        ):
            raise ValueError(
                "A recorded camera does not match the native nadir geometry."
            )
        rail, lanes = resolve(state)
        parts = item["parts"]
        if role < 3:
            mesh = parts["rail_bounds_m"]
            if (
                parts["rail"] != rail
                or max(
                    abs(x - y)
                    for x, y in zip(mesh[0], [rail["left"], rail["right"]], strict=True)
                )
                > 1e-6
            ):
                raise ValueError(
                    "The model does not contain the bench rail between the surveyed tips."
                )
            if max(abs(abs(v) - rail["radius"]) for v in mesh[1]) > 1e-7:
                raise ValueError(
                    "The rendered rod body does not use the stated cross-section."
                )
        else:
            key = "ABCD"[role - 3]
            a, b = lanes[key]["widths"]
            c = lanes[key]["clip"]
            M = DATA["guide_length"]
            expected_outer = [[a, -M], [a, b], [-M, b]]
            expected_inner = (
                [[-M, 0], [-c, 0], [0, -c], [0, -M]]
                if c
                else [[-M, 0], [0, 0], [0, -M]]
            )
            if (parts["edges_outer"], parts["edges_inner"], parts["letter"]) != (
                expected_outer,
                expected_inner,
                key,
            ):
                raise ValueError(
                    "The actual interior guiding contour differs from the staged world."
                )
            p, q = parts["scale_meter_points"]
            if p[1:] != q[1:] or abs(q[0] - p[0] - 2) > 1e-8:
                raise ValueError(
                    "The physical reference pin spacing differs from two meters."
                )
            if not 0.016 < parts["rail_plane_m"] < parts["guides_top_m"] - 0.016:
                raise ValueError(
                    "A horizontal rail could inadvertently pass above or under a wall."
                )
    required = {(role, state) for role in CORE for state in STATES.values()}
    extra = {(role, state) for role in CORE for state in ADDITIONAL_STATES}
    if not required <= seen or (seen - required) not in (set(), extra):
        raise ValueError(
            "Both primary worlds and all staged control views must be complete."
        )
    return [
        "The surveyed rail is a straight solid with two planar terminal caps and measured 28 mm cross section.",
        "True-nadir images see the jaw line of both straight arms and the whole actual diagonal clipping edge, with an independent two-metre scale.",
        "The safe square dilation and both finite-arm end cuts are checked. The normal-sense supporting chord and the opposite diagonal give signed angular certificates.",
    ]


def archived(world: Record) -> dict[str, str]:
    if world["authored_layout"] != geometry():
        raise ValueError("The geometry behind the archived answer differs.")
    return {k: audit(state)["answer"] for k, state in STATES.items()}


def checked_read(
    state: str, paths: dict[int, Path], captures: dict[int, Record]
) -> Record:
    measured = read_packet(paths)
    env = bounds(measured)
    model = exact(state)
    for key in ("length", "radius"):
        a, b = env[key]
        if not a <= model[key] <= b:
            raise ValueError(f"The source read misses the physical {key}.")
    for letter, coords in model["lanes"].items():
        if any(
            not a <= p <= b
            for (a, b), p in zip(env["lanes"][letter], coords, strict=True)
        ):
            raise ValueError(f"The source-coordinate bands miss actual turn {letter}.")
    for i, role in enumerate((1, 2)):
        row = measured["bench_views"][i]
        model_ticks = captures[role]["findings"]["marks"]
        if abs(row["cap_native_x"] - model_ticks["rail_tips"][i][0]) > 1.6:
            raise ValueError("A rail tip is not its measured physical cap.")
        if abs(row["ruler_zero_x"] - model_ticks["gold_zero"][0]) > 1.4:
            raise ValueError(
                "The measured tick does not register the physical shared zero."
            )
    result = classify(env)
    if result["answer"] != audit(state)["answer"]:
        raise ValueError(
            "Independent photographed evidence and exact construction disagree."
        )
    return measured | result


def source(root: Path, _layout: Record, rendered: Record) -> Record:
    originals = original_images(root)
    extra = root / "private/control-originals"
    readings = {}
    for identity, state in WORLDS.items():
        if identity not in originals and not extra.is_dir():
            continue
        cameras = {
            r["findings"]["role"]: r
            for r in rendered["captures"]
            if r["findings"]["state"] == state
        }
        if identity in originals:
            entries = originals[identity]
            if [r["view"] for r in entries] != list(CORE):
                raise ValueError(
                    "The six measured originals must appear in physical read order."
                )
            paths = {r["view"]: image_path(root, r["path"]) for r in entries}
        else:
            paths = {role: extra / state / f"{role:02}.png" for role in CORE}
        if any(
            sha(p.read_bytes()) != cameras[role]["sha256"] for role, p in paths.items()
        ):
            raise ValueError(
                "The photographed angle certificate is bound to different captures."
            )
        readings[identity] = checked_read(state, paths, cameras)
    return {
        "sources": readings,
        "scope": "Arbitrary surveyed rational dimensions, all continuous angles covered by discrete outward-enclosing reciprocal bands, finite arms and nonzero rod radius.",
    }


def pack(items: list[str]) -> str:
    return "⟨" + ", ".join(items) + "⟩"


def ints(values: list[int]) -> str:
    return pack(list(map(str, values)))


def slots(values: list[str]) -> str:
    return "(fun i => #v[" + ", ".join(values) + "].get i)"


def world_term(world: Record) -> str:
    return pack(
        [
            "1",
            str(world["length"]),
            str(world["radius"]),
            slots([ints(world["lanes"][k]) for k in OPTIONS]),
        ]
    )


def evidence_term(value: Record) -> str:
    lanes = slots([pack([ints(v) for v in value["lanes"][k]]) for k in OPTIONS])
    return pack([ints(value["length"]), ints(value["radius"]), lanes])


def compatible(stem: str, world: str, evidence: str) -> str:
    lines = [
        "by",
        "  refine ⟨by decide, by decide, by decide, ?_⟩",
        "  intro i",
        "  have alternatives : i.val = 0 ∨ i.val = 1 ∨ i.val = 2 ∨ i.val = 3 := by omega",
        "  rcases alternatives with h|h|h|h",
    ]
    for i in range(4):
        lines.extend(
            [f"  · have hi : i = {i} := Fin.ext h", "    subst i", "    decide"]
        )
    return theorem(f"{stem}_compatible", f"Admits {evidence} {world}", "\n".join(lines))


def emit_verdicts(stem: str, world: str, cert: Record, general: bool) -> list[str]:
    e = f"{stem}_evidence"
    h = "h" if general else f"{stem}_compatible"
    quantifier = f"∀ w, Admits {e} w → " if general else ""
    intro = "fun w h => " if general else ""
    out, goals, proofs = [], [], []
    for i, key in enumerate(OPTIONS):
        verdict = cert["options"][key]
        if verdict["passes"]:
            goal = f"ClockwiseSweep millCells {world} {i}"
            tactic = f"sourcePass {h} (by decide : Gate {e} {i}) (by decide : millCells.all (leaf {e} {i}) = true)"
        else:
            n, d = verdict["clockwise_half_angle"]
            goal = f"BothSensesBlocked {world} {i}"
            tactic = f"sourceBlock {h} (by decide : Block {e} {i} {n} {d})"
        name = option_name(stem, key)
        out.append(theorem(name, quantifier + goal, intro + tactic))
        goals.append(f"({goal})")
        proofs.append(f"{name} w h" if general else name)
    name = f"{stem}_source" if general else f"{stem.removesuffix('_exact')}_gt"
    out.append(theorem(name, quantifier + " ∧ ".join(goals), intro + pack(proofs)))
    return out


def proof_worlds(layout: Record, labels: dict[str, str], _source: Record) -> list[str]:
    if layout != geometry():
        raise ValueError("The exact authored worlds changed.")
    outputs = [
        "open MillRail",
        "set_option maxHeartbeats 15000000",
        "def millCells : List Coeff := [\n  "
        + ",\n  ".join([ints(row) for row in cells()])
        + "\n]",
        "#print axioms MillRail.lowerPose",
        "#print axioms MillRail.sourceBlock",
        "#print axioms MillRail.positiveDiagonalFactor",
    ]
    for identity, state in WORLDS.items():
        stem = f"{PREFIX}_{identity}"
        world = f"{stem}_world"
        values = exact(state)
        evidence = {
            "length": [values["length"]] * 2,
            "radius": [values["radius"]] * 2,
            "lanes": {k: [[n, n] for n in q] for k, q in values["lanes"].items()},
        }
        outputs.append(f"def {world} : World := {world_term(values)}")
        stem += "_exact"
        symbol = f"{stem}_evidence"
        outputs.append(f"def {symbol} : Evidence := {evidence_term(evidence)}")
        outputs.append(compatible(stem, world, symbol))
        result = classify(evidence)
        if identity in labels and labels[identity] != result["answer"]:
            raise ValueError("The exact kernel calculation and archived answer differ.")
        outputs.extend(emit_verdicts(stem, world, result, False))
    return outputs


def proof_sources(
    options: dict[str, str], _labels: dict[str, str], reading: Record
) -> list[str]:
    if options != OPTIONS:
        raise ValueError("The four published lane choices differ.")
    outputs = []
    for identity, row in reading["sources"].items():
        stem = f"{PREFIX}_{identity}"
        e, w = f"{stem}_evidence", f"{stem}_world"
        outputs.append(f"def {e} : Evidence := {evidence_term(row['bounds_mm'])}")
        outputs.append(compatible(stem, w, e))
        outputs.append(
            theorem(
                f"{stem}_inhabited",
                f"∃ w, Admits {e} w",
                pack([w, f"{stem}_compatible"]),
            )
        )
        outputs.extend(emit_verdicts(stem, "w", row, True))
        if identity == "base":
            outputs.append(
                theorem(
                    "mill_rail_base_b_diagonal_fit",
                    f"∀ w, Admits {e} w → SafeGate w 1 ∧ AtDiagonal w 1",
                    f"fun w h => ⟨gateSafe h (by decide : Gate {e} 1), diagonalAt h (by decide : DiagonalGuard {e} 1)⟩",
                )
            )
    return outputs


RECIPE = Recipe(
    QUERY,
    PREFIX,
    source,
    proof_worlds,
    check_geometry,
    archived,
    option_proofs=proof_sources,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
    multiple_select=True,
)

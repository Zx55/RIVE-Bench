"""Build exact-world and measured-source reaction certificates in Lean."""

from pathlib import Path

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.packets.originals import image_path, original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe

from spatial_benchmark.dataset.cases.case_055_pattern_stand_balance.geometry import (
    center,
    layout,
)
from spatial_benchmark.dataset.cases.case_055_pattern_stand_balance.layout import (
    ADDITIONAL_STATES,
    CORE,
    GROUPS,
    OPTIONS,
    QUERY,
    STATES,
    UNIT,
    geometry,
    state_for,
)

from .bounds import FIELDS, evaluate, exact, exact_intervals, measured
from .rgb import read_packet

PREFIX = "pattern_stand"
WORLDS = STATES | {f"omit_{s}": s for s in ADDITIONAL_STATES}


def check_geometry(layout_data: Record, rendered: Record) -> list[str]:
    if (
        layout_data != geometry()
        or rendered["authored_layout"] != layout_data
        or rendered["stage"] != "dressed"
    ):
        raise ValueError(
            "The checked source requires the exact dressed body and stands."
        )
    seen = set()
    for capture in rendered["captures"]:
        role, state = state_for(capture["variant"], capture["view"])
        p = capture["findings"]
        if (p["role"], p["state"], p["device"], p["camera_type"]) != (
            role,
            state,
            "CPU",
            "ORTHO",
        ):
            raise ValueError("The CPU camera chart differs.")
        parts = p["parts"]
        design = layout(state)
        seen.add((role, state))
        if role <= 3:
            _, vol = center(design)
            if (
                not parts["solid"]["closed"]
                or abs(parts["solid"]["volume_m3"] - float(vol.lo) * UNIT**3) > 2e-6
            ):
                raise ValueError(
                    "The independently evaluated watertight timber mesh has different mass geometry."
                )
            if parts["depths"] != [design["depth_jade"], design["depth_amber"]]:
                raise ValueError(
                    "The two covered depths differ from the modeled cavities."
                )
            if role > 1:
                g = parts["gauge"]
                name = "jade" if role == 2 else "amber"
                if (
                    g["part"] != name
                    or abs(g["rim"][2] - g["contact_foot"][2] - design[f"depth_{name}"])
                    > 1e-8
                ):
                    raise ValueError(
                        "An actual probe no longer contacts the matching blind floor."
                    )
        elif role == 6:
            u, v = parts["axis_taps"]
            a, b = parts["plumb_wire"]
            ratio = (v[2] - u[2]) / (v[0] - u[0])
            if abs(ratio - design["mount_plumb"]) > 1e-8 or a[:2] != b[:2]:
                raise ValueError(
                    "Mounted rack and freely hanging line differ from the declared pose."
                )
        else:
            if tuple(s["name"] for s in parts["stands"]) != GROUPS[role]:
                raise ValueError(
                    "The physical ball layout is registered to the wrong name."
                )
            for s in parts["stands"]:
                registered = [[x - s["chart_offset"], y] for x, y, z in s["contacts"]]
                for a, b in zip(registered, design["supports"][s["name"]], strict=True):
                    if max(abs(x - y) for x, y in zip(a, b, strict=True)) > 1e-7:
                        raise ValueError("A ball enters the wrong outline position.")
                if len({p[2] for p in s["contacts"]}) != 1:
                    raise ValueError("Each fixture needs three level point supports.")
    primary = {(r, s) for r in CORE for s in STATES.values()}
    extras = {(r, s) for r in CORE for s in ADDITIONAL_STATES}
    if not primary <= seen or (seen - primary) not in (set(), extras):
        raise ValueError("Main worlds and control pools are incomplete.")
    return [
        "Closed manifolds expose both disjoint blind cavities with flat floors. Closed lid surveys record the exact recess outlines with the hidden floor geometries screened.",
        "The rendered rulers reach their intended cavity floors. Unit surveys and independent image features check the rim index and both full body thicknesses.",
        "The striped keys and outlined rectangles fix one coplanar three-contact pose. The installed longitudinal mount axis and physically vertical hanging reference define the signed in-plane direction of gravity.",
    ]


def archive(_world: Record) -> dict[str, str]:
    return {
        identity: evaluate(exact_intervals(exact(state)))["answer"]
        for identity, state in STATES.items()
    }


def checked_read(
    state: str, paths: dict[int, Path], views: dict[int, Record]
) -> Record:
    observations = read_packet(paths, state)
    e = measured(observations, state)
    w = exact(state)
    for key in FIELDS:
        for band, x in zip(e[key], w[key], strict=True):
            if not band[0] <= x <= band[1]:
                raise ValueError(
                    f"The observed interval for {key} omits its actual plane: {band}/{x}."
                )
    if not e["plumb"][0] <= w["plumb"] <= e["plumb"][1]:
        raise ValueError(
            "The measured free plumb and rail do not enclose the physical tilt."
        )
    for key in OPTIONS:
        for limits, actual in zip(e["stands"][key], w["stands"][key], strict=True):
            if any(not a <= x <= b for (a, b), x in zip(limits, actual, strict=True)):
                raise ValueError(
                    f"The actual ball center misses its native source band for stand {key}."
                )
    for role, key in ((2, "jade"), (3, "amber")):
        p = views[role]["findings"]["pixels"]
        if abs(p["rim"][1] - observations["gauges"][key]["rim_pointer_px"]) > 2.4:
            raise ValueError(
                "The detected physical rim marker does not align with its modeled plane."
            )
    for role in (4, 5):
        actual = views[role]["findings"]["pixels"]
        for key in GROUPS[role]:
            for u, v in observations["stands"][key]["native_centers"]:
                if (
                    min(max(abs(u - x), abs(v - y)) for x, y in actual[key]["contacts"])
                    > 2.2
                ):
                    raise ValueError(
                        "A pixel ball pose does not align with its actual sphere."
                    )
    actual_taps = views[6]["findings"]["pixels"]["axis_taps"]
    for actual, observed in zip(
        actual_taps, observations["saddle"]["axis_taps"], strict=True
    ):
        if max(abs(a - b) for a, b in zip(actual, observed, strict=True)) > 1.8:
            raise ValueError("The observed tilt tap misses the actual bearing center.")
    audit = evaluate(e)
    if audit["answer"] != evaluate(exact_intervals(w))["answer"]:
        raise ValueError("Image-derived metrology and exact world geometry disagree.")
    return observations | audit


def source(root: Path, _geometry: Record, rendered: Record) -> Record:
    originals = original_images(root)
    other = root / "private/control-originals"
    calls = {}
    for name, state in WORLDS.items():
        if name not in originals and not other.exists():
            continue
        views = {
            row["findings"]["role"]: row
            for row in rendered["captures"]
            if row["findings"]["state"] == state
        }
        if name in originals:
            if [row["view"] for row in originals[name]] != list(CORE):
                raise ValueError(
                    "The six necessary crops must remain in the reviewed order."
                )
            paths = {
                row["view"]: image_path(root, row["path"]) for row in originals[name]
            }
        else:
            paths = {r: other / state / f"{r:02}.png" for r in CORE}
        if any(
            sha(path.read_bytes()) != views[r]["sha256"] for r, path in paths.items()
        ):
            raise ValueError("The archived geometry and original hashes disagree.")
        calls[name] = checked_read(state, paths, views)
    return {
        "sources": calls,
        "scope": "All admissible positive-scale measured worlds. Scalar volume moments and uncertain support edge endpoints are independently enclosed.",
    }


def pack(xs: list[str]) -> str:
    return "⟨" + ", ".join(xs) + "⟩"


def indexed(xs: list[str]) -> str:
    return "(fun i => #v[" + ", ".join(xs) + "].get i)"


def term(r: Record, exact_layout: bool) -> str:
    def value(x: int | list[int]) -> str:
        return str(x) if exact_layout else pack(list(map(str, x)))

    prisms = [pack([value(x) for x in r[k]]) for k in FIELDS]
    stands = [
        pack([pack([value(x) for x in pt]) for pt in r["stands"][k]]) for k in OPTIONS
    ]
    shape = pack([*prisms, indexed(stands), value(r["plumb"])])
    return pack(["1", shape]) if exact_layout else shape


def compatible(name: str, e: str, w: str) -> str:
    test = [
        "by",
        "  refine ⟨by decide, by decide, by decide, by decide, by decide, ?_, by decide⟩",
        "  intro i",
        "  have indices : i.val = 0 ∨ i.val = 1 ∨ i.val = 2 ∨ i.val = 3 := by omega",
        "  rcases indices with h|h|h|h",
    ]
    for i in range(4):
        test.extend(
            [f"  · have same : i = {i} := Fin.ext h", "    subst i", "    decide"]
        )
    return theorem(name, f"Admits {e} {w}", "\n".join(test))


def verdicts(stem: str, w: str, report: Record, general: bool) -> list[str]:
    e = f"{stem}_evidence"
    h = "h" if general else f"{stem}_compatible"
    quant = f"∀ w, Admits {e} w → " if general else ""
    intro = "fun w h => " if general else ""
    lines, props, names = [], [], []
    for i, key in enumerate(OPTIONS):
        ans = report["options"][key]["stable"]
        pred = ("" if ans else "¬ ") + f"stable {w} {i}"
        name = option_name(stem, key)
        meth, stat = (
            ("certifiedPass", "standPass") if ans else ("certifiedFail", "standFail")
        )
        lines.append(
            theorem(
                name, quant + pred, f"{intro}{meth} {h} (by decide : {stat} {e} {i})"
            )
        )
        props.append(f"({pred})")
        names.append(name + (" w h" if general else ""))
    result = f"{stem}_source" if general else f"{stem.removesuffix('_exact')}_gt"
    lines.append(theorem(result, quant + " ∧ ".join(props), intro + pack(names)))
    return lines


def emit_world(layout_data: Record, labels: dict[str, str], _obs: Record) -> list[str]:
    if layout_data != geometry():
        raise ValueError("Exact part plans differ.")
    lines = [
        "open PatternBalance",
        "set_option maxHeartbeats 14000000",
        "#print axioms PatternBalance.projectionFit",
        "#print axioms PatternBalance.measuredEdge",
        "#print axioms PatternBalance.edgeCorner",
    ]
    for identity, state in WORLDS.items():
        stem = f"{PREFIX}_{identity}"
        w = f"{stem}_world"
        e = f"{stem}_exact_evidence"
        exact_data = exact(state)
        envelope = exact_intervals(exact_data)
        result = evaluate(envelope)
        if identity in labels and labels[identity] != result["answer"]:
            raise ValueError("Exact proof label differs from the physical body.")
        lines.extend(
            [
                f"def {w} : World := {term(exact_data, True)}",
                f"def {e} : Layout Band := {term(envelope, False)}",
                compatible(f"{stem}_exact_compatible", e, w),
            ]
        )
        lines.extend(verdicts(stem + "_exact", w, result, False))
    return lines


def emit_source(
    options: dict[str, str], _labels: dict[str, str], traces: Record
) -> list[str]:
    if options != OPTIONS:
        raise ValueError("The physical stand labels changed.")
    lines = []
    for identity, trace in traces["sources"].items():
        stem = f"{PREFIX}_{identity}"
        e, w = f"{stem}_evidence", f"{stem}_world"
        lines.append(f"def {e} : Layout Band := {term(trace['bands'], False)}")
        lines.append(compatible(stem + "_compatible", e, w))
        lines.append(
            theorem(
                stem + "_inhabited",
                f"∃ w, Admits {e} w",
                pack([w, stem + "_compatible"]),
            )
        )
        lines.extend(verdicts(stem, "w", trace, True))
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

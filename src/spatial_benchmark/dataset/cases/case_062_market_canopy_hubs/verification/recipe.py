"""Checked canopy proof generation from physical scene receipts and RGB measurements."""

from itertools import pairwise
from math import acos, tau
from pathlib import Path

import numpy as np

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.packets.originals import image_path, original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe

from spatial_benchmark.dataset.cases.case_062_market_canopy_hubs.geometry import (
    DETENTS,
    KEYS,
    ORDER,
    REAR_ORDER,
    WORLDS,
)
from spatial_benchmark.dataset.cases.case_062_market_canopy_hubs.layout import (
    ADDITIONAL_STATES,
    CORE,
    OPTIONS,
    QUERY,
    STATES,
    geometry,
    which,
)
from .rgb import packet

PREFIX = "canopy_hub"
SCOPE = STATES | {f"omit_{state}": state for state in ADDITIONAL_STATES}


def authored(state: str) -> Record:
    w = WORLDS[state]
    return {
        "front": {k: list(p) for k, p in zip(ORDER, w.front, strict=True)},
        "rear": {k: list(p) for k, p in zip(KEYS, w.rear, strict=True)},
        "mate": dict(zip(ORDER, w.paired, strict=True)),
        "detents": DETENTS,
        "cutter": {"3": 3, "4": 4, "5": w.wide_pitch},
        "totals": w.totals(),
        "template": list(w.template),
        "seams": {key: list(w.seams(index)) for index, key in enumerate(ORDER)},
        "answer": w.answer(),
    }


def actual_face(part: Record, symbols: tuple[int, ...], wide: int) -> list[float]:
    hub = np.array(part["hub_m"])
    rays = np.array(part["ends_m"]) - hub
    distance = np.linalg.norm(rays, axis=1)
    if max(abs(distance - 0.322)) > 2e-6 or min(part["volumes_m3"]) < 1e-6:
        raise ValueError("Physical stock has a bad edge or triangulation.")
    unit = rays / distance[:, None]
    pitches = [acos(np.clip(a @ b, -1.0, 1.0)) * 32 / tau for a, b in pairwise(unit)]
    expected = [wide if s == 5 else s for s in symbols]
    if max(abs(a - b) for a, b in zip(pitches, expected, strict=True)) > 3e-5:
        raise ValueError("Rendered triangular faces disagree with the physical cutter.")
    areas = [
        float(np.linalg.det(np.array([a[:2], b[:2]]))) / 2 for a, b in pairwise(rays)
    ]
    if min(map(abs, areas)) < 0.018 or not (min(areas) > 0 or max(areas) < 0):
        raise ValueError("Adjacent actual sectors do not form an embedded radial fan.")
    return rays.tolist()


def check_geometry(plan: Record, native: Record) -> list[str]:
    if (
        native["authored_layout"] != plan
        or plan != geometry()
        or native["stage"] != "dressed"
    ):
        raise ValueError(
            "The released render pool differs from the exact authored plan."
        )
    captures = set()
    for row in native["captures"]:
        f = row["findings"]
        role, state = which(row["variant"], row["view"])
        if (role, state, "CPU", "ORTHO") != (
            f["role"],
            f["state"],
            f["device"],
            f["projection"],
        ):
            raise ValueError(
                "The reviewed physical scene requires locked CPU originals."
            )
        captures.add((role, state))
        world = WORLDS[state]
        bulk = f["parts"]
        if role in (1, 2):
            order = ORDER if role == 1 else REAR_ORDER
            for i, (k, part) in enumerate(zip(order, bulk["parts"], strict=True)):
                symbols = world.front[i] if role == 1 else world.rear[KEYS.index(k)]
                directed = np.array(actual_face(part, symbols, world.wide_pitch))
                if (
                    part["min_shield_pad_screen_px"] < 12.9
                    or part["depth_guard_screen_px"] < 7
                    or not part["invariant_outer_rays"]
                    or [p["inner"] for p in part["stamps"]]
                    != [False, True, True, False]
                    or [p["tool"] for p in part["stamps"]] != list(symbols)
                    or not np.allclose(
                        part["seam_joints_m"],
                        np.array(part["hub_m"])
                        + directed[[0, 2]] * np.array([[0.84], [0.48]]),
                        rtol=0,
                        atol=2e-6,
                    )
                ):
                    raise ValueError(
                        "The physical shield or independently pinned clips do not match their cues."
                    )
        elif role in (3, 4):
            start = 2 * (role - 3)
            for i, part in enumerate(bulk["parts"], start):
                a, b = part["front_world"], part["rear_world"]
                norm_a = actual_face(a, world.front[i], world.wide_pitch)
                norm_b = actual_face(
                    b, world.rear[KEYS.index(world.paired[i])], world.wide_pitch
                )
                if (
                    not part["same_hub_and_radial_sockets"]
                    or a["hub_m"] != b["hub_m"]
                    or not np.allclose(
                        np.array(norm_a)[[0, 4]],
                        np.array(norm_b)[[0, 4]],
                        atol=1e-7,
                        rtol=0,
                    )
                    or max(v[1] for v in norm_a[1:4]) >= 0
                    or min(v[1] for v in norm_b[1:4]) <= 0
                    or part["key"]["key"] != world.paired[i]
                ):
                    raise ValueError(
                        "The two physical halves fail the common bolt or opposed projected half-spans."
                    )
        else:
            for i, tool in enumerate(bulk["tools"], 3):
                if (
                    tool["family"] != i
                    or len(tool["hole_centers"]) != DETENTS
                    or tool["indexed_pins"] != [0, i if i < 5 else world.wide_pitch]
                    or tool["stock_volume_m3"] <= 0.001
                ):
                    raise ValueError(
                        "The physical template isn't seated in a genuine complete index plate."
                    )
            template = bulk["template"]
            if (
                len(template["hole_centers"]) != DETENTS
                or template["clockwise_pin_indices"] != [0, *world.template]
                or template["stock_volume_m3"] <= 0.001
            ):
                raise ValueError(
                    "The template rays lack a separate pinned angular reference."
                )
    minimum = {(i, s) for i in CORE for s in STATES.values()}
    full = {(i, s) for i in CORE for s in WORLDS}
    if captures not in (minimum, full):
        raise ValueError(
            "The world lacks a complete sufficiently photographed condition."
        )
    return [
        "The CPU stock faces are finite watertight triangles with common radial edges, positive area, and exact pinned stock-family angles in the physical model.",
        "Mounted halves share the same hub and two radial sockets with opposed interior half-spans. There are no intervening panels in the unfolded intrinsic disk.",
        "The transport shield covers the central folds. Colored stem feet are seated directly on the starting and middle radial joints.",
        "The cutters and the independent flat template use complete equal-pitch bores. The gold start and two colored template rays sit in their own bores.",
    ]


def read_bound(
    state: str,
    paths: dict[int, Path],
    cameras: dict[int, Record],
    width: int | None = None,
) -> Record:
    verdict = packet(
        paths, {i: a["findings"]["reader"] for i, a in cameras.items()}, width
    )
    targets = authored(state)
    for key, value in targets.items():
        if verdict[key] != value:
            raise ValueError(
                f"The RGB evidence and geometry disagree for {state} {key}: {verdict[key]} vs {value}"
            )
    return verdict


def source(root: Path, _layout: Record, native: Record) -> Record:
    public = original_images(root)
    controls = root / "private/control-originals"
    results = {}
    for name, state in SCOPE.items():
        if name not in public and not controls.exists():
            continue
        cameras = {
            r["findings"]["role"]: r
            for r in native["captures"]
            if r["findings"]["state"] == state
        }
        if name in public:
            if [r["view"] for r in public[name]] != list(CORE):
                raise ValueError(
                    "Every indexed cutter, slot and mating cue is necessary."
                )
            ps = {r["view"]: image_path(root, r["path"]) for r in public[name]}
        else:
            ps = {i: controls / state / f"{i:02}.png" for i in CORE}
        if any(sha(p.read_bytes()) != cameras[i]["sha256"] for i, p in ps.items()):
            raise ValueError("RGB SHA mismatch with the evaluated physical capture.")
        results[name] = read_bound(state, ps, cameras)
    return {
        "scope": "Every geometrically admissible flush radial fan and positive stock size consistent with the five empirically identified tool angles, ordered sectors, mating keys, and independently indexed template rays.",
        "data": results,
    }


def archive(_layout: Record) -> dict[str, str]:
    return {name: WORLDS[state].answer() for name, state in STATES.items()}


def tuple_term(seq: list[str]) -> str:
    return "⟨" + ", ".join(seq) + "⟩"


def vector(seq: list[str]) -> str:
    return "(fun i => (#v[" + ", ".join(seq) + "]).get i)"


def stock_list(p: list[int]) -> str:
    return "[" + ", ".join(str(x - 3) for x in p) + "]"


def image(data: Record) -> str:
    return tuple_term(
        [
            vector([stock_list(data["front"][k]) for k in ORDER]),
            vector([stock_list(data["rear"][k]) for k in KEYS]),
            vector([str(KEYS.index(data["mate"][k])) for k in ORDER]),
            str(data["detents"]),
            vector([str(data["cutter"][k]) for k in ("3", "4", "5")]),
            str(data["template"][0]),
            str(data["template"][1]),
        ]
    )


def option_goals(stem: str, arg: str, data: Record, arbitrary: bool) -> list[str]:
    e, w = f"{stem}_view", f"{stem}_world"
    h = "h" if arbitrary else f"{stem}_exact_compatible"
    pre = f"∀ w, Admits {e} w → " if arbitrary else ""
    setup = "fun w h => " if arbitrary else ""
    obj = "w" if arbitrary else w
    lines, result, names = [], [], []
    for i, k in enumerate(ORDER):
        statement = f"answer {obj} {i}"
        match = f"(scopedCover (i := {i}) {h})"
        if k in data["answer"]:
            deduction = f"{match}.mpr (by unfold registered; decide)"
        else:
            statement = "¬ " + statement
            eq_view = e if arbitrary else w + ".observed"
            counts = f"(pitches {eq_view} {i}).sum = {eq_view}.detents"
            deduction = (
                f"fun yes => (show ¬ ({counts} ∧ registered {eq_view} {i}) "
                f"by unfold registered; decide) ({match}.mp yes)"
            )
        name = option_name(arg, k)
        lines.append(theorem(name, pre + statement, setup + deduction))
        result.append(f"({statement})")
        names.append(name + (" w h" if arbitrary else ""))
    summary = f"{stem}_source" if arbitrary else f"{stem}_gt"
    lines.append(theorem(summary, pre + " ∧ ".join(result), setup + tuple_term(names)))
    lines.append(
        theorem(
            arg + "_positive_disk",
            pre + f"PositiveDisk {obj}",
            setup + f"radialRoom {h}",
        )
    )
    return lines


def emit_world(plan: Record, labels: dict[str, str], _obs: Record) -> list[str]:
    if plan != geometry():
        raise ValueError("Only the audited physical floor layout can be instantiated.")
    lines = [
        "open Canopy",
        "set_option maxHeartbeats 10000000",
        "#print axioms Canopy.fullDisk",
        "#print axioms Canopy.scopedCover",
        "#print axioms Canopy.radialRoom",
    ]
    for name, state in SCOPE.items():
        s = f"{PREFIX}_{name}"
        row = authored(state)
        if name in labels and labels[name] != row["answer"]:
            raise ValueError(
                "An exact answer changed after checking the archived geometry."
            )
        w = s + "_world"
        lines += [
            f"def {w} : World := ⟨{image(row)}, 322000⟩",
            theorem(
                s + "_exact_compatible",
                f"Admits {w}.observed {w}",
                "⟨rfl, by unfold Shape; exact ⟨by decide, by decide, by decide, by decide⟩⟩",
            ),
        ]
        lines += option_goals(s, s + "_exact", row, False)
        if name == "base":
            obs = f"{w}.observed"
            lines.append(
                theorem(
                    s + "_all_close_without_template",
                    f"∀ i : Hub, wraps {obs} i",
                    f"fun i => (fullDisk _ _ (by decide : 0 < {obs}.detents)).mpr (by revert i; decide)",
                )
            )
            lines.append(
                theorem(
                    s + "_one_ray_false_positives",
                    f"((pitches {obs} 0).take 2).sum = {obs}.blueIndex ∧ "
                    f"((pitches {obs} 3).take 6).sum = {obs}.pinkIndex",
                    "by decide",
                )
            )
    return lines


def emit_source(
    options: dict[str, str], _labels: dict[str, str], evidence: Record
) -> list[str]:
    if options != OPTIONS:
        raise ValueError("Public choices must match installed letter plates.")
    lines = []
    for name, row in evidence["data"].items():
        s = f"{PREFIX}_{name}"
        w, e = s + "_world", s + "_view"
        lines += [
            f"def {e} : ImageData := {image(row)}",
            theorem(
                s + "_compatible", f"Admits {e} {w}", f"⟨rfl, {s}_exact_compatible.2⟩"
            ),
            theorem(s + "_inhabited", f"∃ w, Admits {e} w", f"⟨{w}, {s}_compatible⟩"),
        ]
        lines += option_goals(s, s, row, True)
        if name != "base":
            role = 5 if name == "twin" else int(name.removeprefix("omit_"))
            obligations = [
                "fun _ => rfl",
                "fun _ => rfl",
                "fun _ => ⟨rfl, rfl⟩",
                "fun _ => ⟨rfl, rfl⟩",
                "fun _ => ⟨rfl, rfl, rfl, rfl⟩",
            ]
            obligations[role - 1] = "fun h => False.elim (h rfl)"
            lines.append(
                theorem(
                    s + "_holds_rest",
                    f"SameOtherViews {role - 1} {PREFIX}_base_view {e}",
                    tuple_term(obligations),
                )
            )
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

"""Bind measured dimensions, the physical taper, and finite-contact thresholds."""

from math import asin, atan2, degrees, floor, ceil, hypot, pi, sin, tau
from pathlib import Path

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.packets.originals import image_path, original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe

from spatial_benchmark.dataset.cases.case_068_terrace_taper_roller.geometry import (
    CORE,
    FLOOR_ERROR,
    OPTIONS,
    PATCH_ERROR,
    WORLDS,
    Patch,
    World,
    audit,
    classify,
    minimum_distance,
    ranges,
)
from spatial_benchmark.dataset.cases.case_068_terrace_taper_roller.layout import (
    ADDITIONAL_STATES,
    QUERY,
    STATES,
    geometry,
    which,
)
from .rgb import read

PREFIX = "terrace_roll"
SCOPE = STATES | {f"omit_{s}": s for s in ADDITIONAL_STATES}
MICRO = 1_000_000


def check_geometry(plan: Record, pool: Record) -> list[str]:
    if (
        plan != geometry()
        or pool["authored_layout"] != plan
        or pool["stage"] != "dressed"
    ):
        raise ValueError("The audited cone layout and native CPU world differ.")
    found = set()
    for row in pool["captures"]:
        role, state = which(row["variant"], row["view"])
        f = row["findings"]
        p = f["parts"]
        w = WORLDS[state]
        if (role, state, "CPU", "ORTHO") != (
            f["role"],
            f["state"],
            f["device"],
            f["camera_type"],
        ):
            raise ValueError(
                "A capture differs from its calibrated end-on or planar rig."
            )
        if role in (1, 2):
            desired = w.small if role == 1 else w.large
            if (
                abs(p["expected_radius_m"] - desired) > 1e-7
                or p["positive_mask_overlap_m"] < 0.004
            ):
                raise ValueError(
                    "The observed round face must be the actual corresponding roller end."
                )
        elif role == 3:
            if not p["span_measured_along_axis"] or abs(p["span_m"] - w.span) > 1e-7:
                raise ValueError("The installed key measures the true axle distance.")
        elif role == 4:
            _, _, slant = w.slip_free()
            if (
                p["physical_radii_m"] != [w.small, w.large]
                or p["axle_span_m"] != w.span
                or p["sense"] != w.sense
                or p["positive_volume_m3"] < 0.7
                or abs(p["actual_small_contact"][0]) + abs(p["actual_small_contact"][2])
                > 1e-6
                or abs(p["actual_large_contact"][0] - slant) > 2e-6
                or abs(p["actual_large_contact"][2]) > 1e-6
                or p["seam_optical_angular_guard_rad"] < 0.010
                or p["fixed_end_to_aperture_m"] < 0.59
                or not p["physically_removable"]
                or not p["generator_attached"]
            ):
                raise ValueError(
                    "The solid launch body must stand on its actual painted contour generator."
                )
        elif not p["same_flat_datum"] or any(
            any(
                abs(g - h) > 1e-7
                for g, h in zip(p["patches"][k]["center"][:2], [q.x, q.y], strict=True)
            )
            or abs(p["patches"][k]["radius_m"] - q.radius) > 1e-7
            for k, q in w.patches().items()
        ):
            raise ValueError(
                "The positive paint disks are displaced from the true terrace chart."
            )
        found.add((role, state))
    if found not in (
        {(i, s) for i in CORE for s in STATES.values()},
        {(i, s) for i in CORE for s in WORLDS},
    ):
        raise ValueError("Missing complete matched physical cameras.")
    return [
        "True concentric circular roller heads, matched mask apertures and distinct physical ruler scales preserve the independent rim measurements.",
        "The gauge points measure the interval between actual axial shoulders. Both must be registered to the same tapered article.",
        "The native body is a watertight, positive-volume solid, with the marked material strip at the ground generator itself.",
        "The glass inspection has one narrow visible slot, same physical toe and two distinct noncollinear insets. The opaque bed closes every other underside sight line.",
        "The true small-rim contact orbit has radius r / sin(beta), and the finite first-material-return angle is a full turn times sin(beta).",
    ]


def readable_roles(
    state: str,
    paths: dict[int, Path],
    views: dict[int, Record],
    width: int | None = None,
) -> Record:
    w = WORLDS[state]
    readout = {
        str(i): read(i, p, views[i]["findings"]["readout"], width)
        for i, p in paths.items()
    }
    small = readout["1"]["radius_m"]
    large = readout["2"]["radius_m"]
    length = readout["3"]["span_m"]
    start = readout["4"]
    ground = readout["5"]
    if (
        abs(small - w.small) > 0.010
        or abs(large - w.large) > 0.010
        or abs(length - w.span) > 0.012
        or start["physical_sense"] != w.sense
        or start["handedness_sine"] <= 0.55
        or ground["handedness_sine"] >= -0.55
    ):
        raise ValueError(
            f"RGB calibration or pose disagrees in {state}: {small}, {large}, {length}, {start}"
        )
    prior = World(small, large, length, start["physical_sense"])
    patches = {k: Patch(**v) for k, v in ground["patches"].items()}
    for k, q in w.patches().items():
        v = patches[k]
        if hypot(v.x - q.x, v.y - q.y) > 0.013 or abs(v.radius - q.radius) > 0.007:
            raise ValueError(f"Measured paint disk displaced in {state} {k}: {v}")
    # Treat the surface fit and side radius as independent calibrated bands.
    obs = make_evidence(prior, patches)
    if obs["answer"] != audit()[state]["answer"]:
        raise ValueError(f"Exact and measured roll results differ in {state}.")
    return obs | {"readout": readout}


def make_evidence(w: World, patches: dict[str, Patch]) -> Record:
    (lo, hi), _alpha = ranges(w)
    pieces = {}
    chosen = []
    for k, p in patches.items():
        audit_result = classify(w, p)
        guard = audit_result["guards"]
        if audit_result["part_of_roll"]:
            chosen.append(k)
        y = w.sense * p.y
        rlo = hypot(p.x + hi, y) - hi - FLOOR_ERROR
        rhi = hypot(p.x + lo, y) - lo + FLOOR_ERROR
        vertical = guard["opposite_half_reject_m"] + p.radius + PATCH_ERROR
        pieces[k] = {
            "radial": [floor(rlo * MICRO), ceil(rhi * MICRO)],
            "paint": [
                floor((p.radius - PATCH_ERROR) * MICRO),
                ceil((p.radius + PATCH_ERROR) * MICRO),
            ],
            "lower": [
                floor(v * MICRO)
                for v in (
                    guard["center_bearing_before_return_deg"],
                    guard["center_bearing_ahead_deg"],
                    guard["after_return_reject_deg"],
                    vertical,
                )
            ],
            "guards": guard,
        }
    return {
        "stock": [round(v * MICRO) for v in (w.small, w.large, w.span)],
        "direction": w.sense,
        "patches": {
            k: [round(v * MICRO) for v in (q.x, q.y, q.radius)]
            for k, q in patches.items()
        },
        "signs": pieces,
        "answer": "".join(chosen),
    }


def source(root: Path, _plan: Record, world: Record) -> Record:
    rows = original_images(root)
    controls = root / "private/control-originals"
    result = {}
    for name, state in SCOPE.items():
        if name not in rows and not controls.exists():
            continue
        photos = {
            r["findings"]["role"]: r
            for r in world["captures"]
            if r["findings"]["state"] == state
        }
        if name in rows:
            if [q["view"] for q in rows[name]] != list(CORE):
                raise ValueError(
                    "The required sightline and dimension photographs changed order."
                )
            ps = {q["view"]: image_path(root, q["path"]) for q in rows[name]}
        else:
            ps = {i: controls / state / f"{i:02}.png" for i in CORE}
        if any(sha(p.read_bytes()) != photos[i]["sha256"] for i, p in ps.items()):
            raise ValueError(
                "The measured readout does not refer to the frozen image record."
            )
        result[name] = readable_roles(state, ps, photos)
    return {
        "data": result,
        "scope": "Arbitrary physically credible finite conical rolls whose signed radial, angular and vertical bounds follow from the measured originals. The analytic Euclidean contact definition is isolated in ArcLaws.",
    }


def authored_values(w: World, p: Patch) -> tuple[list[int], int]:
    rho, alpha, _ = w.slip_free()
    x, y = p.x, w.sense * p.y
    d = hypot(x + rho, y)
    theta = atan2(y, x + rho) % tau
    pad = asin(min(1.0, p.radius / d))
    late = min(theta - pad - alpha, tau - theta - pad)
    lowest = rho * sin(alpha) if alpha > pi else 0
    values = [
        d - rho,
        p.radius,
        degrees(alpha - theta),
        degrees(theta),
        degrees(late),
        lowest - y,
    ]
    return [round(v * MICRO) for v in values], round(minimum_distance(w, p) * MICRO)


def archive(_world: Record) -> dict[str, str]:
    all_ = audit()
    return {k: all_[v]["answer"] for k, v in STATES.items()}


def num(x: int) -> str:
    return f"({x})" if x < 0 else str(x)


def vector(ls: list[str]) -> str:
    return "(fun k => (#v[" + ", ".join(ls) + "]).get k)"


def product(ls: list[str]) -> str:
    return "⟨" + ", ".join(ls) + "⟩"


def row(obs: Record) -> str:
    sources = product(
        [
            *(num(x) for x in obs["stock"]),
            "true" if obs["direction"] > 0 else "false",
            vector([product([num(v) for v in obs["patches"][k]]) for k in OPTIONS]),
        ]
    )
    sets = [
        vector([product([num(v) for v in obs["signs"][k][tag]]) for k in OPTIONS])
        for tag in ("radial", "paint", "lower")
    ]
    return product([sources, *sets])


def option_set(prefix: str, name: str, answer_set: str, arbitrary: bool) -> list[str]:
    w = prefix + "_world" if not arbitrary else "w"
    obs = prefix + ("_exact_evidence" if not arbitrary else "_evidence")
    st = prefix + ("_exact" if not arbitrary else "")
    setup = f"∀ w, Admits {obs} w → " if arbitrary else ""
    intro = "fun w h => " if arbitrary else ""
    h = "h" if arbitrary else f"{st}_compatible"
    lines = []
    all_goals = []
    all_terms = []
    for i, k in enumerate(OPTIONS):
        yes = k in answer_set
        name = option_name(st, k)
        goal = ("" if yes else "¬ ") + f"answer {w} {i}"
        lemma, condition = (
            ("positiveSource", "Positive") if yes else ("negativeSource", "Rejected")
        )
        lines.append(
            theorem(
                name,
                setup + goal,
                intro + f"{lemma} {i} {h} (by unfold {condition}; decide)",
            )
        )
        all_goals.append(f"({goal})")
        all_terms.append(name + (" w h" if arbitrary else ""))
    lines.append(
        theorem(
            prefix + ("_source" if arbitrary else "_gt"),
            setup + " ∧ ".join(all_goals),
            intro + product(all_terms),
        )
    )
    return lines


def emit_world(plan: Record, labels: dict[str, str], _scope: Record) -> list[str]:
    if plan != geometry():
        raise ValueError(
            "The absolute roll geometry no longer matches the certified layout."
        )
    output = [
        "open TerraceRoll",
        "set_option maxHeartbeats 10000000",
        "#print axioms TerraceRoll.positiveSource",
        "#print axioms TerraceRoll.negativeSource",
    ]
    all_ = audit()
    for name, state in SCOPE.items():
        p = f"{PREFIX}_{name}"
        w = WORLDS[state]
        b = w.patches()
        obs = make_evidence(w, b)
        values = [authored_values(w, patch) for patch in b.values()]
        physical = product(
            [
                "1",
                vector([product(list(map(num, r))) for r, _ in values]),
                vector([num(d) for _, d in values]),
            ]
        )
        physical_ref = p + "_world"
        exact = p + "_exact_evidence"
        answer_set = all_[state]["answer"]
        if name in labels and labels[name] != answer_set:
            raise ValueError("Archived labels moved away from exact motion.")
        output.extend(
            [
                f"def {physical_ref} : World := {physical}",
                f"def {exact} : Observation := {row(obs)}",
                theorem(
                    p + "_exact_compatible",
                    f"Admits {exact} {physical_ref}",
                    "by unfold Admits ArcLaws LocalAdmits Bound; decide",
                ),
            ]
        )
        output.extend(option_set(p, name, answer_set, False))
    return output


def emit_source(
    options: dict[str, str], _archive: dict[str, str], scope: Record
) -> list[str]:
    if options != OPTIONS:
        raise ValueError(
            "The source label alphabet is bound to the actual four paint disks."
        )
    output = []
    for name, data in scope["data"].items():
        p = f"{PREFIX}_{name}"
        r = p + "_evidence"
        w = p + "_world"
        output.extend(
            [
                f"def {r} : Observation := {row(data)}",
                theorem(
                    p + "_compatible",
                    f"Admits {r} {w}",
                    "by unfold Admits ArcLaws LocalAdmits Bound; decide",
                ),
                theorem(
                    p + "_inhabited",
                    f"∃ w, Admits {r} w",
                    product([w, p + "_compatible"]),
                ),
            ]
        )
        output.extend(option_set(p, name, data["answer"], True))
        if name != "base":
            role = int(SCOPE[name]) - 1
            asg = ["fun _ => rfl"] * 5
            asg[role] = "fun h => False.elim (h rfl)"
            output.append(
                theorem(
                    p + "_holds_rest",
                    f"SameRemaining {role} {PREFIX}_base_evidence {r}",
                    product(asg),
                )
            )
    return output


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

"""Compile source hulls, unique socket associations and finite-bore proofs."""

from fractions import Fraction
from json import dumps, loads
from math import ceil
from pathlib import Path

import numpy as np

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.packets.originals import (
    VARIANTS,
    image_path,
    original_images,
)
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.recipe import Recipe

from spatial_benchmark.dataset.cases.archives.archived_case_009_annex_chase_intersection.geometry import (
    evaluate,
    witness,
)
from spatial_benchmark.dataset.cases.archives.archived_case_009_annex_chase_intersection.layout import (
    CASE_ID,
    QUERY,
    geometry,
)
from .measure import observe

STATES = {"base": "base", "twin": "06"}
LETTERS = "ABCD"
SCALE = 91


def theorem(name: str, head: str, body: str) -> str:
    return f"theorem {name} {head} := by\n{body}\n#print axioms {name}\n"


def value(data: list | int | bool) -> str:
    if isinstance(data, bool):
        return str(data).lower()
    if isinstance(data, int):
        return f"({data})" if data < 0 else str(data)
    return "⟨" + ", ".join(value(x) for x in data) + "⟩"


def labels(arch: Record) -> dict[str, str]:
    return {
        v: evaluate(arch["authored_layout"]["worlds"][k])["answer"]
        for v, k in STATES.items()
    }


def check_geometry(config: Record, arch: Record) -> list[str]:
    if (
        config != geometry()
        or config != arch["authored_layout"]
        or arch["stage"] != "dressed"
    ):
        raise ValueError("Archived authoring geometry is mismatched.")
    rows = arch["captures"]
    if len(rows) != 42 or {(r["state"], r["role"]) for r in rows} != {
        (k, i) for k in config["worlds"] for i in range(1, 7)
    }:
        raise ValueError("The seven complete six-room capture sets are required.")
    if not all(r["cpu_cycles"] and r["size_px"] == [1560, 1235] for r in rows):
        raise ValueError("Unexpected native capture format.")
    for w in config["worlds"].values():
        if not (
            w["inspection_station"] == 2.8
            and w["inner_radius"] == 0.46
            and all(p[0] == 0 for p in w["west_sockets"])
            and all(abs(p[0] - 8) < 1.0e-9 for p in w["east_sockets"])
        ):
            raise ValueError("Nonmatching station geometry.")
        checks = evaluate(w)
        if not checks["answer"] or not all(
            r["guard_m"] > 0 for r in checks["option_results"].values()
        ):
            raise ValueError("Invalid exact completion.")
    return [
        "The active straight bore axis joins one of two surveyed sockets at X 0 to one of two surveyed sockets at X 8. The two end faces are perpendicular to the selected axis.",
        "The red gauge with its surrounding signed Y/Z frame is registered at the pictured X 2.8 plane. Its center samples seven twentieths of the axial interpolation.",
        "The two plotted endpoint marks for each letter define an uninstalled straight centerline in the common site grid. Each physical height staff and surveyed floor footprint is measured.",
        "The visible 0.92 m bore-diameter label applies to the inner lining, independently of the protected socket disks.",
    ]


def add(a: list[int], b: list[int]) -> list[int]:
    return [a[0] + b[0], a[1] + b[1]]


def sub(a: list[int], b: list[int]) -> list[int]:
    return [a[0] - b[1], a[1] - b[0]]


def mul(a: list[int], b: list[int]) -> list[int]:
    products = [x * y for x in a for y in b]
    return [min(products), max(products)]


def box_sub(a: list, b: list) -> list:
    return [sub(x, y) for x, y in zip(a, b, strict=True)]


def mix(n: int, i: int, a: list, b: list) -> list:
    return [
        add(mul([n - i, n - i], u), mul([i, i], v)) for u, v in zip(a, b, strict=True)
    ]


def dot(a: list, b: list) -> list[int]:
    products = [mul(x, y) for x, y in zip(a, b, strict=True)]
    return [sum(p[j] for p in products) for j in (0, 1)]


def surround(i: int) -> list[int]:
    return [i, i]


def point(v: list[int]) -> list:
    return [surround(i) for i in v]


def measured_bands(photos: Record) -> Record:
    left = photos["1"]["record"]
    right = photos["2"]["record"]
    axis = photos["6"]["record"]["gauge"]["calibrated"]
    return {
        "west": [[[0, 0], *left[f"socket{i}"]["calibrated"]] for i in range(2)],
        "east": [[[8000, 8000], *right[f"socket{i}"]["calibrated"]] for i in range(2)],
        "head": [[2800, 2800], *axis],
        "radius": [455, 465],
        "trials": {
            k: [photos[str(role)]["record"][k + str(j)]["calibrated"] for j in range(2)]
            for role, letters in ((3, "AB"), (4, "C"), (5, "D"))
            for k in letters
        },
    }


def residuals(b: Record) -> Record:
    result = {}
    for i, w in enumerate(b["west"]):
        for j, e in enumerate(b["east"]):
            diff = box_sub(mix(20, 7, w, e), mix(20, 0, b["head"], b["head"]))
            k = f"{i}{j}"
            result[k] = {
                "residual": diff,
                "reject_coordinate": next(
                    (
                        xyz
                        for xyz, d in zip("xyz", diff, strict=True)
                        if d[1] < 0 or d[0] > 0
                    ),
                    None,
                ),
            }
    if sum(v["reject_coordinate"] is None for v in result.values()) != 1:
        raise ValueError(
            f"Source bands do not identify one socket correspondence: {result}"
        )
    return result


def measured_decisions(b: Record, w: Record) -> Record:
    exact = evaluate(w)
    disp = residuals(b)
    active = next(k for k, v in disp.items() if v["reject_coordinate"] is None)
    choices = [int(x) for x in active]
    if choices != w["installed"]:
        raise ValueError("Visible pairing and frozen scene disagree.")
    u, v = b["west"][choices[0]], b["east"][choices[1]]
    axis = box_sub(v, u)
    out = {}
    for k, row in exact["option_results"].items():
        a, c = b["trials"][k]
        if row["enters"]:
            n = 1000
            i = round(n * row["closest_feasible_route_fraction"])
            j = round(n * row["same_axis_fraction"])
            aa = mix(n, i, a, c)
            aa_axis = mix(n, j, u, v)
            first = dot(box_sub(aa, mix(n, 0, u, u)), axis)
            last = dot(box_sub(aa, mix(n, 0, v, v)), axis)
            d2 = dot(box_sub(aa, aa_axis), box_sub(aa, aa_axis))
            scaled = mul([n, n], b["radius"])
            r2 = mul(scaled, scaled)
            gap = [first[0], -last[1], r2[0] - d2[1]]
            if min(gap) <= 0:
                raise ValueError(
                    f"Measured interior witness for {k} is unresolved, gaps {gap}"
                )
            out[k] = {
                "enters": True,
                "certificate": "hit",
                "witness": [n, i, j],
                "axial_mm2n": [first, last],
                "radial_mm2n2": [d2, r2],
                "gaps": gap,
            }
        elif row["guard_type"] == "axial_projection_above_zero":
            caps = [dot(box_sub(p, v), axis) for p in (a, c)]
            gap = min(p[0] for p in caps)
            if gap <= 0:
                raise ValueError(
                    f"The terminal cap sign of {k} is underdetermined: {caps}"
                )
            out[k] = {
                "enters": False,
                "certificate": "cap",
                "axial_mm2": caps,
                "gap": gap,
            }
        else:
            normal = [round(x * 10000) for x in row["separating_normal"]]
            bound = ceil(float(np.linalg.norm(normal)))
            ns = point(normal)
            m = min(dot(ns, p)[0] for p in (a, c))
            n = max(dot(ns, p)[1] for p in (u, v))
            gap = m - n - bound * b["radius"][1]
            if gap <= 0:
                raise ValueError(
                    f"Measured supporting-plane guard for {k} is unresolved: {gap / bound:.2f} mm"
                )
            out[k] = {
                "enters": False,
                "certificate": "separation",
                "normal": normal,
                "norm_ceiling": bound,
                "supporting_axis_gap_mm": gap / bound,
                "gap": gap,
            }
    return {"pair": active, "pairing_residuals": disp, "options": out}


def source(root: Path, _config: Record, arch: Record) -> Record:
    originals = original_images(root)
    links = loads((root / "private/native-to-neutral.json").read_text())
    project = loads(Path(__file__).with_name("crop-marks.json").read_text())
    rows = {(d["state"], d["role"]): d for d in arch["captures"]}
    readings = {}
    for variant in VARIANTS:
        state = STATES[variant]
        realized = arch["authored_layout"]["worlds"][state]
        result = {}
        for size, key in ((None, "native"), (768, "solver768")):
            obs = {}
            if [e["view"] for e in originals[variant]] != list(range(1, 7)):
                raise ValueError("The original camera sequence differs.")
            for e in originals[variant]:
                role = e["view"]
                raw = links[variant][f"{role:02}"]
                if (
                    raw["native_png_sha256"] != rows[state, role]["sha256"]
                    or raw["neutral_png_sha256"] != e["sha256"]
                ):
                    raise ValueError("Native evidence linking was lost.")
                photo = observe(
                    image_path(root, e["path"]), project[f"{state}:{role}"], role, size
                )
                if photo["png_sha256"] != e["sha256"] or (
                    size is None
                    and photo["read_rgb_sha256"] != raw["decoded_rgb_sha256"]
                ):
                    raise ValueError("The actual measured photo bytes are mismatched.")
                obs[str(role)] = photo
            bands = measured_bands(obs)
            result[key] = {
                "measurements": obs,
                "bands": bands,
                "judgment": measured_decisions(bands, realized),
            }
        readings[variant] = result
    return loads(
        dumps(
            {
                "readings": readings,
                "raw_to_neutral": links,
                "assumptions": [
                    "The two opposite socket plates and the near centered axis gauge have four independently photographed survey dots on their respective planes.",
                    "The physical X 0, 2.8 and 8 station values, labeled grid positions, 0.92 m liner diameter, and numbered vertical staff pin heights are taken from the pictures.",
                    "Visible opposite footprint pins recover the trial axis by their midpoint. Three calibrated front-facing staff pins on each pole support a cross-ratio projection for its head mark.",
                    "Renderer projections provide crop neighborhoods only. The fitter locates the actual color in those neighborhoods and bounds the full chart, marker center and perspective calibration at both resolutions.",
                    "The radius band permits a 5 mm half-diameter allowance. Axial and radial judgments require both strictly interior end planes, so an infinite-axis proximity does not automatically imply entry.",
                ],
            }
        )
    )


def exact_point(v: list | np.ndarray) -> list[int]:
    out = []
    for n in v:
        q = Fraction(float(n)).limit_denominator(182000) * 1000 * SCALE
        if q.denominator != 1:
            raise ValueError(f"Fit cannot reproduce this exact rational position: {n}")
        out.append(q.numerator)
    return out


def exact(w: Record) -> Record:
    return {
        "west": [exact_point(x) for x in w["west_sockets"]],
        "east": [exact_point(x) for x in w["east_sockets"]],
        "head": exact_point(witness(w)),
        "radius": 460 * SCALE,
        "active": w["installed"],
        "trials": {k: [exact_point(p) for p in w["trial_lines"][k]] for k in LETTERS},
    }


def encode(key: str, s: Record, is_site: bool) -> str:
    to = "Site" if is_site else "Source"
    scale = f"\n  scale := {SCALE}" if is_site else ""
    selection = (
        f"\n  chooseWest := {value(bool(s['active'][0]))}\n  chooseEast := {value(bool(s['active'][1]))}"
        if is_site
        else ""
    )
    trials = "\n".join(
        f"    | {i} => {value(s['trials'][k])}" for i, k in enumerate(LETTERS)
    )
    return f"""def {key} : {to} where{scale}
  west b := if b then {value(s["west"][1])} else {value(s["west"][0])}
  east b := if b then {value(s["east"][1])} else {value(s["east"][0])}
  head := {value(s["head"])}
  inner := {value(s["radius"])}{selection}
  trials i := match i with
{trials}
"""


def interpretation(target: str, i: int, yes: bool) -> str:
    p = f"Enters {target} {i}"
    return p if yes else f"¬ ({p})"


def selection_proof(name: str, chart: str, j: Record) -> str:
    i, q = [value(bool(int(v))) for v in j["pair"]]
    header = f"(w : Site) (f : w.fits {chart}) (g : Registered w) : w.chooseWest={i} ∧ w.chooseEast={q}"
    body = "  cases a : w.chooseWest <;> cases b : w.chooseEast\n"
    access = {"x": ".1", "y": ".2.1", "z": ".2.2"}
    for key, v in j["pairing_residuals"].items():
        axis = v["reject_coordinate"]
        if axis is None:
            body += "  · exact ⟨rfl,rfl⟩\n"
        else:
            loc = access[axis]
            body += f"  · exact False.elim (zeroExcluded f.1 (by decide) (circleResidual f g a b){loc})\n"
    return theorem(name, header, body.rstrip())


def certificate(row: Record, premises: str) -> str:
    kind = row["certificate"]
    if kind == "hit":
        n, i, j = row["witness"]
        return (
            f"checkedHit (n := {n}) (i := {i}) (j := {j}) {premises} "
            + "(by decide) " * 7
            + "(by decide)"
        )
    if kind == "cap":
        return f"checkedCap {premises} (by decide) (by decide)"
    return (
        f"checkedPlane (normal := {value(row['normal'])}) (k := {row['norm_ceiling']}) {premises} "
        "(by decide) (by decide) (by decide) (by decide)"
    )


def exact_certificate(w: Record, key: str, i: int, letter: str) -> str:
    geometry = evaluate(w)
    row = geometry["option_results"][letter]
    yes = row["enters"]
    header = f": {interpretation(key, i, yes)}"
    out = "  unfold Enters\n"
    pass_points = f"(pointContains ({key}.trials {i}).a) (pointContains ({key}.trials {i}).b) (pointContains {key}.from) (pointContains {key}.to)"
    radius = f"(R := ⟨{460 * SCALE},{460 * SCALE}⟩)"
    hr = "(by decide)"
    if yes:
        tt = round(row["closest_feasible_route_fraction"] * 1000)
        ss = round(row["same_axis_fraction"] * 1000)
        c = {"certificate": "hit", "witness": [1000, tt, ss]}
        body = certificate(c, f"{radius} (by decide) {pass_points} {hr}")
    elif row["guard_type"] == "axial_projection_above_zero":
        body = certificate({"certificate": "cap"}, f"(by decide) {pass_points}")
    else:
        normal = [round(x * 10000) for x in row["separating_normal"]]
        c = {
            "certificate": "separation",
            "normal": normal,
            "norm_ceiling": ceil(float(np.linalg.norm(normal))),
        }
        body = certificate(c, f"{radius} (by decide) {pass_points} {hr}")
    return theorem(f"{key}_{letter.lower()}_option", header, out + "  exact " + body)


def conditional_proof(
    chart: str, sel: str, i: int, k: str, o: Record, prefix: str
) -> str:
    expect = o["options"][k]
    i0, j0 = [value(bool(int(v))) for v in o["pair"]]
    q = f"(w : Site) (f : w.fits {chart}) (g : Registered w) : {interpretation('w', i, expect['enters'])}"
    body = f"""  have choice := {sel} w f g
  have fromOK : ({chart}.west {i0}).contains w.scale w.from := by
    unfold Site.from
    rw [choice.1]
    exact (f.2.2.2.1 {i0}).1
  have toOK : ({chart}.east {j0}).contains w.scale w.to := by
    unfold Site.to
    rw [choice.2]
    exact (f.2.2.2.1 {j0}).2
  unfold Enters
"""
    data = f"f.1 (f.2.2.2.2 {i}).1 (f.2.2.2.2 {i}).2 fromOK toOK"
    if expect["certificate"] != "cap":
        data += " f.2.1"
    body += f"  exact {certificate(expect, data)}"
    return theorem(option_name(prefix, k), q, body)


def proofs(conf: Record, answers: dict[str, str], source: Record) -> list[str]:
    cmd = ["open Annex"]
    for state, w in conf["worlds"].items():
        key = "nominal" if state == "base" else f"change{state}"
        cmd.append(encode(key, exact(w), True))
        cmd.append(theorem(f"{key}_registration", f": Registered {key}", "  decide"))
        if state != "base":
            cmd.append(
                theorem(
                    f"{key}_retains_other_roles",
                    f": Retains {int(state)} nominal {key}",
                    "  decide",
                )
            )
        cmd.extend(exact_certificate(w, key, i, k) for i, k in enumerate(LETTERS))
    for variant, state in STATES.items():
        key = "nominal" if state == "base" else f"change{state}"
        for resolution, info in source["readings"][variant].items():
            tag = variant if resolution == "native" else f"{variant}Small"
            prefix = f"{CASE_ID}_{tag}"
            chart = f"{tag}Bands"
            sel = f"{tag}_correct_pair"
            cmd.append(encode(chart, info["bands"], False))
            cmd.append(
                theorem(
                    f"{prefix}_nonvacuous",
                    f": {key}.fits {chart} ∧ Registered {key}",
                    "  decide",
                )
            )
            cmd.append(selection_proof(sel, chart, info["judgment"]))
            for i, k in enumerate(LETTERS):
                cmd.append(
                    conditional_proof(chart, sel, i, k, info["judgment"], prefix)
                )
            clauses = " ∧ ".join(
                interpretation("w", i, k in answers[variant])
                for i, k in enumerate(LETTERS)
            )
            cases = ", ".join(f"{option_name(prefix, k)} w f g" for k in LETTERS)
            cmd.append(
                theorem(
                    f"{prefix}_source",
                    f"(w : Site) (f : w.fits {chart}) (g : Registered w) : {clauses}",
                    f"  exact ⟨{cases}⟩",
                )
            )
        clauses = " ∧ ".join(
            interpretation(key, i, k in answers[variant]) for i, k in enumerate(LETTERS)
        )
        cases = ", ".join(f"{key}_{k.lower()}_option" for k in LETTERS)
        cmd.append(
            theorem(f"{CASE_ID}_{variant}_gt", f": {clauses}", f"  exact ⟨{cases}⟩")
        )
    return cmd


RECIPE = Recipe(
    query=QUERY,
    prefix=CASE_ID,
    source=source,
    proofs=proofs,
    check_geometry=check_geometry,
    labels=labels,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
    multiple_select=True,
)

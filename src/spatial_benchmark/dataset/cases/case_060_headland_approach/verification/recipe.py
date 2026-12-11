"""Generate the standard registered proof from the four original photographs."""

from fractions import Fraction
from itertools import product
from json import loads
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.packets.originals import VARIANTS, original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.recipe import Recipe

from spatial_benchmark.dataset.cases.case_060_headland_approach.geometry import evaluate
from spatial_benchmark.dataset.cases.case_060_headland_approach.layout import (
    CASE_ID,
    QUERY,
    geometry,
)
from .measure import KEYS, Nadir, observed

LETTERS = "ABCD"
STATES = {"base": "base", "twin": "05"}


def theorem(name: str, header: str, body: str) -> str:
    return f"theorem {name} {header} := by\n{body}\n#print axioms {name}\n"


def value(row: bool | int | list) -> str:
    if isinstance(row, bool):
        return str(row).lower()
    if isinstance(row, int):
        return f"({row})" if row < 0 else str(row)
    return "⟨" + ", ".join(value(r) for r in row) + "⟩"


def labels(world: Record) -> dict[str, str]:
    return {
        variant: "".join(evaluate(world["authored_layout"]["worlds"][state])["answer"])
        for variant, state in STATES.items()
    }


def geometry_check(config: Record, stage: Record) -> list[str]:
    if (
        config != geometry()
        or stage["authored_layout"] != config
        or stage["stage"] != "dressed"
    ):
        raise ValueError("The private build geometry is mismatched.")
    captures = stage["captures"]
    expected = {(variant, role) for variant in VARIANTS for role in range(1, 6)}
    expected.update(("base", 100 + 11 * role) for role in range(1, 6))
    if (
        len(captures) != len(expected)
        or {(row["variant"], row["view"]) for row in captures} != expected
    ):
        raise ValueError("The full native camera pool is missing.")
    if not all(r["cpu_cycles"] and r["size_px"] == [1560, 1235] for r in captures):
        raise ValueError("Unsupported native capture.")
    for w in config["worlds"].values():
        for k in (1, 2):
            eye, aim = (w["cameras"][k][s] for s in ("eye", "aim"))
            if eye[:2] != aim[:2] or eye[2] <= aim[2]:
                raise ValueError(
                    "A high camera is not directly above its field center."
                )
        p, q, r, t = w["station"]["post_x"]
        if not p < q < w["station"]["brace_x"] < r < t:
            raise ValueError("The middle mullion must separate the two banks.")
        evaluate(w)
    return [
        "The chartered forecourt contains two equal adjacent square bays. The floor fittings orient the common level chart.",
        "The two original route views are genuinely nadir. Each is a similarity on the level plane and preserves signed distance comparisons.",
        "The two red-side and two zinc-side supports lie on opposite sides of the same teal frame. Brass versus teal fixes the side and the narrow inspection view fixes the collar.",
        "All four two-leg walks remain continuous at their visibly mitered central joints. Arrows point along the ordered center marks.",
    ]


def source_bands(pictures: Record, position_field: str = "positions") -> Record:
    station = pictures["1"]
    positions = station[position_field]
    order = sorted(k for k in positions if k.startswith("post_"))
    per_side = (order[:2], order[2:])
    mounts = [[[], []], [[], []]]
    bands = {
        "mounts": mounts,
        "behind": pictures["4"]["behind"],
        "three_pins": pictures["5"]["pin_count"] == 3,
        "walks": {},
    }
    for side, names in enumerate(per_side):
        collars = [station["pin_counts"][k] for k in names]
        if sorted(collars) != [2, 3]:
            raise ValueError(
                "Each side must show exactly one two-pin and one three-pin mount."
            )
        if any(
            (positions[k]["millimeter_bounds"][0][1 - side] < 0) == bool(side)
            for k in names
        ):
            raise ValueError(
                "The shared forecourt frame does not separate the two banks."
            )
        for role, letters in (("2", "AB"), ("3", "CD")):
            image = pictures[role]
            keys = image["marked_rgb_pixel_centers"]
            similarity = Nadir([keys[k] for k in KEYS])
            for post, pin_count in zip(names, collars, strict=True):
                mounts[side][pin_count - 2].append(similarity.transfer(positions[post]))
            for letter in letters:
                bands["walks"][letter] = [
                    image[position_field][f"{letter}{j}"]["millimeter_bounds"]
                    for j in range(3)
                ]
    return bands


def subtract(a: list[int], b: list[int]) -> list[int]:
    return [a[0] - b[1], a[1] - b[0]]


def multiply(a: list[int], b: list[int]) -> list[int]:
    values = [x * y for x in a for y in b]
    return [min(values), max(values)]


def shared_finish_bounds(a: list[int], b: list[int], t: list[int]) -> list[int]:
    # For fixed start and target coordinates the expression is quadratic in
    # the shared finish. Four times its extrema are integers even at a midpoint.
    lo, hi = (2 * endpoint for endpoint in b)
    vals = [
        (u - 2 * p) * (u - 2 * q)
        for p, q in product(a, t)
        for u in (lo, hi, min(hi, max(lo, p + q)))
    ]
    return [min(vals) // 4, -(-max(vals) // 4)]


def signed_guards(bands: Record, *, shared_finish: bool = False) -> Record:
    targets = bands["mounts"][int(bands["behind"])][int(bands["three_pins"])]
    rows = {}
    for i, k in enumerate(LETTERS):
        walk = bands["walks"][k]
        t = targets[i // 2]
        vals = []
        for a, b in zip(walk, walk[1:]):
            dx, dy = [
                shared_finish_bounds(a[j], b[j], t[j])
                if shared_finish
                else multiply(subtract(b[j], a[j]), subtract(b[j], t[j]))
                for j in range(2)
            ]
            vals.append([dx[0] + dy[0], dx[1] + dy[1]])
        yes = all(v[1] < 0 for v in vals)
        if not yes and not any(v[0] > 0 for v in vals):
            raise ValueError(
                f"The source whole-box guard is unresolved for walk {k}: {vals}"
            )
        rows[k] = {"half_derivative_mm2": vals, "approaches": yes}
    return rows


def source(root: Path, _config: Record, stage: Record) -> Record:
    marks = loads(Path(__file__).with_name("crop-marks.json").read_text())
    raw = {(e["variant"], e["view"]): e for e in stage["captures"]}
    packets = {}
    for variant, images in original_images(root).items():
        if [e["view"] for e in images] != [1, 2, 3, 4, 5]:
            raise ValueError("The original photograph order changed.")
        packets[variant] = []
        for shot in images:
            row = raw[variant, shot["view"]]
            if shot["sha256"] != row["sha256"]:
                raise ValueError(
                    "A selected original lost its original Blender capture."
                )
            packets[variant].append((root / shot["path"], row))

    for role in range(1, 6):
        row = raw["base", 100 + 11 * role]
        name = row["state"]
        if name == STATES["twin"]:
            continue
        packets[name] = [*packets["base"]]
        packets[name][role - 1] = (root / row["path"], row)

    readings = {}
    cache = {}
    for variant, rows in packets.items():
        images = {}
        for role, (path, row) in enumerate(rows, 1):
            coordinates = marks.get(
                f"{row['state']}:{role}", marks.get(f"base:{role}", {})
            )
            if row["sha256"] not in cache:
                cache[row["sha256"]] = observed(
                    path, coordinates, role, row["renderer_locator_seeds_px"]
                )
            image = cache[row["sha256"]]
            if image["sha256"] != row["sha256"]:
                raise ValueError("The measured photograph changed.")
            images[str(role)] = image
        mapped = source_bands(images)
        guards = signed_guards(mapped)
        answer = "".join(k for k, v in guards.items() if v["approaches"])
        state = STATES.get(variant, variant)
        if answer != "".join(
            evaluate(stage["authored_layout"]["worlds"][state])["answer"]
        ):
            raise ValueError(
                f"Photographed decision disagrees with geometry in {variant}."
            )
        readings[variant] = {"observed": images, "bands": mapped, "guards": guards}
        if variant in VARIANTS:
            stress = signed_guards(
                source_bands(images, "positions_3px"), shared_finish=True
            )
            if any(guards[k]["approaches"] != stress[k]["approaches"] for k in LETTERS):
                raise ValueError("The expanded source intervals changed an option.")
            readings[variant]["stress_3px"] = stress
    return {
        "readings": readings,
        "assumptions": [
            "Visible corner fittings on the two square bays register one level frame across the overhead and post views.",
            "The axial view distinguishes the near and far sides through brass versus teal in the contested crop.",
            "The fitted collar pin count binds the holder to one of the two visible mounts on the selected side.",
            "All route coordinates are marked in the calibrated RGB. Camera metadata only nominates image neighborhoods for the physical collars.",
        ],
    }


def exact(w: Record) -> Record:
    def point(xy: list[float] | tuple[float, float]) -> list[int]:
        vv = [1000 * Fraction(str(v)) for v in xy]
        if any(v.denominator != 1 for v in vv):
            raise ValueError("A nominal point is outside the integer millimetre graph.")
        return [v.numerator for v in vv]

    s = w["station"]
    mounts = [[[], []], [[], []]]
    for i, (x, collar) in enumerate(zip(s["post_x"], s["collars"], strict=True)):
        p = point((x, s["post_y"]))
        mounts[i // 2][collar - 2] = [p, p]
    return {
        "mounts": mounts,
        "behind": s["bell_station"] >= 2,
        "three_pins": s["collars"][s["bell_station"]] == 3,
        "walks": {k: [point(p) for p in w["walks"][k]] for k in LETTERS},
    }


def records(name: str, rows: Record, source: bool) -> str:
    ty = "Source" if source else "Site"
    scale = "" if source else "\n  scale := 1"
    walks = "\n".join(
        f"    | {i} => {value(rows['walks'][k])}" for i, k in enumerate(LETTERS)
    )
    mounts = "\n".join(
        f"    | {value(bool(side))}, {value(bool(collar))} => "
        f"if i.val = 0 then {value(locations[0])} else {value(locations[1])}"
        for side, post in enumerate(rows["mounts"])
        for collar, locations in enumerate(post)
    )
    return f"""def {name} : {ty} where{scale}
  mount side collar i := match side, collar with
{mounts}
  bellBehind := {value(rows["behind"])}
  threePins := {value(rows["three_pins"])}
  walks i := match i with
{walks}
"""


def predicate(w: str, i: int, yes: bool) -> str:
    p = f"Approaches {w} {i}"
    return p if yes else f"¬ ({p})"


def exact_option(positive: bool, leg: int) -> str:
    if positive:
        return "  exact ⟨approachFromNegative (by decide), approachFromNegative (by decide)⟩"
    victim = ".1" if leg == 0 else ".2"
    return f"  intro h\n  exact rejectsFromPositive (by decide) h{victim}"


def source_option(i: int, positive: bool, leg: int) -> str:
    points = f"(seen.2.2.2.2 {i})"
    a = f"{points}.1"
    b = f"{points}.2.1"
    c = f"{points}.2.2"
    t = f"(targetFits seen (region {i}))"
    if positive:
        return (
            f"  exact ⟨measuredApproach seen.1 {a} {b} {t} (by decide),\n"
            f"    measuredApproach seen.1 {b} {c} {t} (by decide)⟩"
        )
    p, q = (a, b) if leg == 0 else (b, c)
    selection = ".1" if leg == 0 else ".2"
    return f"  intro h\n  exact measuredRejects seen.1 {p} {q} {t} (by decide) h{selection}"


def junction_check(i: int) -> str:
    vertices = f"(seen.2.2.2.2 {i})"
    target = f"(targetFits seen (region {i}))"
    return (
        f"  exact ⟨measuredCloser seen.1 {vertices}.2.1 {vertices}.1 {target} (by decide),\n"
        f"    measuredCloser seen.1 {vertices}.2.2 {vertices}.2.1 {target} (by decide)⟩"
    )


def proofs(config: Record, answers: dict[str, str], observations: Record) -> list[str]:
    commands = ["open Headland"]
    for state, w in config["worlds"].items():
        tag = "nominal" if state == "base" else f"change{state}"
        commands.append(records(tag, exact(w), False))
        if state != "base":
            commands.append(
                theorem(
                    f"{tag}_retains_other_roles",
                    f": Retains {int(state)} nominal {tag}",
                    "  decide",
                )
            )
        judgment = evaluate(w)
        for i, k in enumerate(LETTERS):
            row = judgment["walks"][k]
            yes = row["correct"]
            leg = next(
                (
                    j
                    for j, v in enumerate(row["legs"])
                    if v["d_dot_finish_minus_target_m2"] > 0
                ),
                0,
            )
            commands.append(
                theorem(
                    f"{tag}_{k.lower()}_option",
                    f": {predicate(tag, i, yes)}",
                    exact_option(yes, leg),
                )
            )
    commands += [
        theorem(
            "headland_ab_equal_vertices",
            ": vertexSquaredRadii nominal 0 = ⟨81000000, 36000000, 20250000⟩ ∧ "
            "vertexSquaredRadii nominal 0 = vertexSquaredRadii nominal 1",
            "  decide",
        ),
        theorem(
            "headland_b_terminal_reversal",
            ": 0 < comparison (nominal.walks 1).bend (nominal.walks 1).finish (nominal.target 0) 5 4 5",
            "  decide",
        ),
    ]
    for variant, state in STATES.items():
        tag = "nominal" if state == "base" else f"change{state}"
        read = observations["readings"][variant]
        commands.append(records(f"{variant}Bands", read["bands"], True))
        commands.append(
            theorem(
                f"{CASE_ID}_{variant}_nonvacuous",
                f": {tag}.fits {variant}Bands",
                "  decide",
            )
        )
        if variant == "base":
            for i, label in enumerate(LETTERS.lower()):
                commands.append(
                    theorem(
                        f"headland_{label}_rgb_junctions_approach",
                        f"(w : Site) (seen : w.fits baseBands) : JunctionsApproach w {i}",
                        junction_check(i),
                    )
                )
        combined = " ∧ ".join(
            predicate(tag, i, k in answers[variant]) for i, k in enumerate(LETTERS)
        )
        witnesses = ", ".join(f"{tag}_{k.lower()}_option" for k in LETTERS)
        commands.append(
            theorem(
                f"{CASE_ID}_{variant}_gt", f": {combined}", f"  exact ⟨{witnesses}⟩"
            )
        )
        for i, k in enumerate(LETTERS):
            row = read["guards"][k]
            yes = row["approaches"]
            leg = next(
                (j for j, v in enumerate(row["half_derivative_mm2"]) if v[0] > 0), 0
            )
            commands.append(
                theorem(
                    option_name(f"{CASE_ID}_{variant}", k),
                    f"(w : Site) (seen : w.fits {variant}Bands) : {predicate('w', i, yes)}",
                    source_option(i, yes, leg),
                )
            )
        combined = " ∧ ".join(
            predicate("w", i, k in answers[variant]) for i, k in enumerate(LETTERS)
        )
        witnesses = ", ".join(
            f"{option_name(f'{CASE_ID}_{variant}', k)} w seen" for k in LETTERS
        )
        commands.append(
            theorem(
                f"{CASE_ID}_{variant}_source",
                f"(w : Site) (seen : w.fits {variant}Bands) : {combined}",
                f"  exact ⟨{witnesses}⟩",
            )
        )
    commands.append(
        theorem(
            "headland_b_rgb_junction_shortcut_counterexample",
            "(w : Site) (seen : w.fits baseBands) : JunctionsApproach w 1 ∧ ¬ Approaches w 1",
            "  exact ⟨headland_b_rgb_junctions_approach w seen, headland_approach_base_option_b w seen⟩",
        )
    )
    return commands


RECIPE = Recipe(
    query=QUERY,
    prefix=CASE_ID,
    source=source,
    proofs=proofs,
    check_geometry=geometry_check,
    labels=labels,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
    multiple_select=True,
)

"""Bind the evaluated hide geometry, original measurements and Lean endpoint guards."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.archives.archived_case_022_wildlife_hide_sightlines.case import (
    CASE,
)
from spatial_benchmark.dataset.cases.archives.archived_case_022_wildlife_hide_sightlines.layout import (
    AXES,
    EXPECTED,
    FRAME_CENTERS,
    LEVEL_Z,
    WORLDS,
    World,
    capture_state,
    scene_layout,
)
from spatial_benchmark.dataset.cases.archives.archived_case_022_wildlife_hide_sightlines.verification.evidence import (
    source,
)
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe


def labels(_native: Record) -> dict[str, str]:
    return {"base": EXPECTED["base"], "twin": EXPECTED["without-1"]}


def check_geometry(layout: Record, native: Record) -> list[str]:
    if layout != scene_layout() or layout != native["layout"]:
        raise ValueError("Native capture and authored hide geometry differ.")
    seen = {(row["variant"], row["view"]): row for row in native["captures"]}
    if len(seen) != len(native["captures"]) or set(seen) != {
        (x.variant, x.view.id) for x in CASE.captures("dressed")
    }:
        raise ValueError("The matched native captures are incomplete or repeated.")
    if native["stage"] != "dressed" or set(native["routes"]) != set(EXPECTED):
        raise ValueError("The native query-state ray checks are missing.")
    for state, result in native["routes"].items():
        across = "".join(
            letter for letter in "ABCD" if result[letter] == "Orange survey bead"
        )
        if across != EXPECTED[state]:
            raise ValueError(
                "The exact opening verdict differs from the physical route check."
            )
    for (variant, view), row in seen.items():
        role, state = capture_state(variant, view)
        notes = row["findings"]
        before = seen["base", role]
        if (notes["role"], notes["world"]) != (role, state.name):
            raise ValueError("A capture assigned the wrong native scene.")
        prime = before["camera"]["matrix_world"]
        change = row["camera"]["matrix_world"]
        slide = state.chart_shift if role < 3 else 0
        if any(
            abs(change[i][j] - prime[i][j] - (slide if (i, j) == (0, 3) else 0)) > 2e-6
            for i in range(4)
            for j in range(4)
        ):
            raise ValueError(
                "A paired camera changed direction or moved inconsistently with its screen."
            )
        if notes["ortho_scale_m"] != before["findings"]["ortho_scale_m"]:
            raise ValueError("A paired parallel image changed chart scale.")
        marks = notes["marks"]
        if role in (1, 2) and marks["target"]["hit"] != "Orange survey bead":
            raise ValueError("A survey exposure lost the required bead return.")
        if role == 3 and not marks["target"]["hit"].startswith("Canopy seam "):
            raise ValueError("The overhead exposure leaks a direct target position.")
        if role == 4 and sum(key.startswith("face.") for key in marks) != 4:
            raise ValueError("One of the four finite baffle depths is missing.")
        if role in (6, 7) and len(marks) != 6:
            raise ValueError("A baffle portrait is missing its datum or one rim.")
    return [
        "The two optical survey cameras face their skew physical frame baselines. The orange bead is visible through both actual apertures and covered by the roof in the only overhead capture of its bay.",
        "A joint lateral move keeps both optical normals and relative window charts, while only the registered maintenance plan changes the measured chart position.",
        "Two registered faces of each tapered timber opening are carried by four solid planar mesh components. Positive straight rays are checked against the assembled query scene without temporary photograph backdrops.",
        "The base proof uses separate near and far face landmarks. The seven omission controls either independently recapture affected roles or leave the staged capture geometry unchanged.",
    ]


def mm(value: float) -> int:
    return round(value * 1000)


def constructors(items: list[float]) -> str:
    return "⟨" + ", ".join(str(mm(value)) for value in items) + "⟩"


def lookup(values: list[str]) -> str:
    result = values[-1]
    for index, term in reversed(list(enumerate(values[:-1]))):
        result = f"if i.val = {index} then {term} else {result}"
    return f"(fun i => {result})"


def mouths(world: World) -> str:
    return lookup(
        [
            constructors([yy, *opened])
            for front in (world.front, world.rear)
            for yy, opened in zip(front[:2], front[2:], strict=True)
        ]
    )


def projection(world: World) -> list[list[int]]:
    tx, ty, tz = world.target
    followed = []
    for role in (1, 2):
        a, b = AXES[role]
        fx, fy = FRAME_CENTERS[role]
        dx, dy = mm(tx - fx - world.chart_shift), mm(ty - fy)
        followed.append([round(a * 5) * dx + round(b * 5) * dy, mm(tz - LEVEL_Z)])
    return [
        *followed,
        [mm(p) for role in (1, 2) for slot in world.frame(role) for p in slot],
        [mm(c) for x, y, _ in world.stations for c in (x, y)],
        [mm(z) for _, _, z in world.stations],
        *[
            [mm(a), mm(b), *(mm(v) for v in lo), *(mm(v) for v in hi)]
            for a, b, lo, hi in (world.front, world.rear)
        ],
    ]


def conjoin(items: list[str]) -> str:
    return " ∧ ".join(f"({x})" for x in items)


def verdict(value: str, positive: bool) -> str:
    return f"Clears {value}" if positive else f"¬ Clears {value}"


def audit(name: str) -> str:
    return f"#print axioms {name}"


def option_certificates(
    prefix: str, state: World, key: str, evidence: Record
) -> list[str]:
    target = f"{prefix}_target"
    faces = f"{prefix}_mouths"
    choices = EXPECTED[key]
    items = [
        f"def {target} : WildlifeHide.Point := {constructors(list(state.target))}",
        f"def {faces} : Fin 4 → Face := {mouths(state)}",
    ]
    exact_props = []
    compatibility = []
    source_hypotheses = []
    source_signs = []
    decisions = []
    readout = evidence["readouts"][key]["primary"]
    for letter, station in zip("ABCD", state.stations, strict=True):
        name = f"{prefix}_{letter.lower()}"
        p, g, obs = f"{name}_post", f"{name}_exact_values", f"{name}_seen_values"
        d = f"(depth {p} {target})"
        is_clear = letter in choices
        items += [
            f"def {p} : WildlifeHide.Point := {constructors(list(station))}",
            f"def {g} : Fin 16 → Int := margins {p} {target} {faces}",
        ]
        exact = verdict(g, is_clear)
        items.append(theorem(f"{name}_option_exact", exact))
        exact_props.append(exact)
        extracted = readout["options"][letter]["outward_margin_mm"]
        bounds = lookup([f"⟨{lo}, {hi}⟩" for lo, hi in extracted])
        items.append(f"def {obs} : Fin 16 → Bound := {bounds}")
        compatibility.append(f"0 < {d} ∧ Bounded {obs} {g} {d}")
        clause = verdict("v", is_clear)
        if is_clear:
            proof = f"certified_pass {obs} v denom positive valid (by decide)"
        else:
            witness = min(range(16), key=lambda i: extracted[i][1])
            proof = f"certified_block {obs} v denom positive valid ({witness} : Fin 16) (by decide)"
        name_src = option_name(prefix, letter)
        items += [
            f"theorem {name_src} (v : Fin 16 → Int) (denom : Int) (positive : 0 < denom) (valid : Bounded {obs} v denom) : {clause} :=\n  {proof}",
            audit(name_src),
        ]
        lower = letter.lower()
        decisions.append(f"{name_src} v{lower} d{lower} h{lower} b{lower}")
        source_signs.append(verdict(f"v{lower}", is_clear))
        source_hypotheses.append(
            f"    (v{lower} : Fin 16 → Int) (d{lower} : Int) (h{lower} : 0 < d{lower}) (b{lower} : Bounded {obs} v{lower} d{lower})"
        )
    items.append(theorem(f"{prefix}_gt", conjoin(exact_props)))
    items.append(theorem(f"{prefix}_source_has_world", conjoin(compatibility)))
    items += [
        f"theorem {prefix}_source\n"
        + "\n".join(source_hypotheses)
        + f" : {conjoin(source_signs)} :=\n  ⟨{', '.join(decisions)}⟩",
        audit(f"{prefix}_source"),
    ]
    return items


def proofs(_layout: Record, archived: dict[str, str], evidence: Record) -> list[str]:
    if archived != labels({}):
        raise ValueError("The expected paired answer labels changed.")
    script = [
        "open WildlifeHide",
        "#print axioms WildlifeHide.affine_clear",
        "set_option maxHeartbeats 20000000",
    ]
    base = f"({projection(WORLDS[0])} : List (List Int))"
    script.append(f"def hide_base_roles := {base}")
    for world in WORLDS:
        key = world.name
        index = 0 if key == "base" else int(key[-1])
        suffix = "base" if index == 0 else "twin" if index == 1 else f"omit{index}"
        prefix = "hide_" + suffix
        script += option_certificates(prefix, world, key, evidence)
        if index:
            script.append(
                f"def {prefix}_roles := ({projection(world)} : List (List Int))"
            )
            retained = [
                f"{prefix}_roles[{i}]! = hide_base_roles[{i}]!"
                for i in range(7)
                if i + 1 != index
            ]
            script.append(theorem(f"{prefix}_same_retained_roles", conjoin(retained)))
    return script


RECIPE = Recipe(
    CASE.query,
    "hide",
    source,
    proofs,
    check_geometry,
    labels,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
    multiple_select=True,
)

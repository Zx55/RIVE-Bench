"""Bind geometry, matched views, and source-conditioned reach to the Lean proof."""

from math import dist
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_023_gallery_gantry.case import CASE
from spatial_benchmark.dataset.cases.case_023_gallery_gantry.layout import (
    ARM_Y,
    CAPTURES,
    FRAME,
    LANDMARKS,
    LETTERS,
    SOCKETS,
    WIDTH,
    feasible,
    geometry,
    head,
    result,
)
from spatial_benchmark.dataset.cases.case_023_gallery_gantry.verification.evidence import (
    source,
)
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe


def check_geometry(layout: Record, world: Record) -> list[str]:
    if layout != geometry() or layout != world["authored_layout"]:
        raise ValueError("The evaluated gantry differs from the typed geometry.")
    states = layout["states"]
    if world["answers"] != {
        variant: {key: result(value) for key, value in rows.items()}
        for variant, rows in states.items()
    }:
        raise ValueError(
            "The exact reach geometry disagrees with the archived answers."
        )
    rows = {(row["variant"], row["view"]): row for row in world["captures_inspected"]}
    expected = {(c.variant, c.view.id) for c in CASE.captures(world["stage"])}
    if set(rows) != expected or len(rows) != len(world["captures_inspected"]):
        raise ValueError(
            "The calibrated source and control camera receipts are incomplete."
        )
    for (variant, view), row in rows.items():
        key, role = CAPTURES[view]
        state = states[variant][key]
        found = row["data"]
        _, _, scale, height = FRAME[role]
        if (
            not feasible(state)
            or found["key"] != key
            or found["role"] != role
            or found["head_x_mm"] != head(state, min(role - 1, 2))
            or found["arm_depth_channels_mm"] != list(ARM_Y)
        ):
            raise ValueError(
                "A rigid enclosed head route or carriage stop differs from its recorded pose."
            )
        if (
            found["native_size"] != [WIDTH, height]
            or found["projection"] != "ORTHO"
            or abs(found["scale_m"] - scale) > 1e-5
            or dist(found["axis"], (0, 0, -1) if role == 4 else (0, 1, 0)) > 1e-5
            or row["camera"]["matrix_world"]
            != rows["base", role]["camera"]["matrix_world"]
        ):
            raise ValueError("The calibrated orthographic camera frame changed.")
        hits = found["hits"]
        if role in (1, 2) and (
            not hits.get("head", "").startswith("Blue head connector center")
            or any(
                not hits.get(stamp, "").startswith(f"{stamp} face stamp")
                for stamp in ("diamond", "round")
            )
        ):
            raise ValueError(
                "The head or either moving carriage is not physically visible."
            )
        if role == 3 and (
            not found["head_crop_excluded"] or found["head_y_bounds_px"][0] <= height
        ):
            raise ValueError("The final head must lie below the entire high crop.")
        if role == 4 and (
            not found["roof_hits"]
            or any(
                "hood" not in hit.lower() and "rim" not in hit.lower()
                for hit in found["roof_hits"]
            )
            or not hits.get("rim", "").startswith("Orange rim")
            or any(
                not hits.get(letter, "").startswith(f"Socket {letter} center")
                for letter in LETTERS
            )
        ):
            raise ValueError(
                "The physical rim, hood, or socket center evidence is incomplete."
            )
        if role in (3, 4) and found["connector_runs"] != dict.fromkeys(
            LETTERS, "clear"
        ):
            raise ValueError("The scene obstructs a same-height connector run.")
        if found["arm_occlusion_samples"] < 24 or found["arm_clearance_mm"] <= 0:
            raise ValueError("The capture does not constrain the enclosed mechanism.")
    return [
        "Each rendered position and answer matches its rigid owner, signed offset, rail stops, and test lead.",
        "Evaluated camera rays reach the head and carriage datums in both motion images. The high frame excludes the full terminal head and the hood blocks its projection in the overhead frame.",
        "Each hidden arm has a checked depth channel, and evaluated samples preserve direct occlusion through the same fixed case geometry and camera pose across the omission worlds.",
        "The axis-aligned calibrated frames preserve the one-stud and three-stud axis. The final overhead chart exposes both lead pegs, the shared rim line, and all four socket centers.",
    ]


def branch(function: str, bands: dict[str, list[int]]) -> str:
    return f"def {function} : Choice → Band\n" + "\n".join(
        f"  | .{letter.lower()} => ⟨{a}, {b}⟩" for letter, (a, b) in bands.items()
    )


def world_term(state: Record) -> str:
    origin = LANDMARKS[0]
    poses = ", ".join(f"⟨{a - origin}, {b - origin}⟩" for a, b in state["stops"])
    owner = ".diamond" if state["owner"] == 0 else ".round"
    return f"⟨{poses}, {owner}, {state['offset']}, {state['lead']}⟩"


def option(
    world: str, letter: str, answer: str, fixture: str = "gantry_fixtures"
) -> str:
    claim = f"option {fixture} {world} .{letter.lower()}"
    return claim if letter in answer else f"¬ ({claim})"


def exact(layout: Record, answers: dict[str, str], _data: Record) -> list[str]:
    out = [
        "open GalleryRail",
        "def gantry_fixtures : Choice → Int × Int\n"
        + "\n".join(
            f"  | .{letter.lower()} => ({x - LANDMARKS[0]}, {depth})"
            for letter, (x, depth) in SOCKETS.items()
        ),
    ]
    for variant, cases in layout["states"].items():
        for key, state in cases.items():
            prefix = f"gantry_{variant}" if key == "base" else f"gantry_{variant}_{key}"
            answer = result(state)
            if key == "base" and answer != answers[variant]:
                raise ValueError(
                    "The authored reach options disagree with the stored label."
                )
            world_name = f"{prefix}_world"
            out.append(f"def {world_name} : World := {world_term(state)}")
            claims = [option(world_name, letter, answer) for letter in LETTERS]
            names = [f"{prefix}_world_option_{letter.lower()}" for letter in LETTERS]
            out.extend(
                theorem(name, claim) for name, claim in zip(names, claims, strict=True)
            )
            out.append(
                theorem(
                    f"{prefix}_{'gt' if key == 'base' else 'control'}",
                    " ∧ ".join(claims),
                    "⟨" + ", ".join(names) + "⟩",
                )
            )
    views = (
        "({w}.first, head {w} {w}.first)",
        "({w}.second, head {w} {w}.second)",
        "{w}.third",
        "{w}.lead",
    )
    for index in range(1, 5):
        name = f"gantry_base_omit_{index}"
        comparisons = [
            f"({term.format(w=f'{name}_world')} = {term.format(w='gantry_base_world')})"
            for role, term in enumerate(views, 1)
            if index != role
        ]
        out.append(theorem(f"{name}_retained", " ∧ ".join(comparisons)))
    return out


def seen(prefix: str, data: Record) -> list[str]:
    sockets = data["socket_bands"]
    bands = [
        *data["offset_bands"]["diamond"],
        *data["offset_bands"]["round"],
        *data["final_carriage_bands"].values(),
        data["lead_band"],
    ]
    values = ", ".join(f"⟨{a}, {b}⟩" for a, b in bands)
    return [
        branch(f"{prefix}_x", {p: row["x"] for p, row in sockets.items()}),
        branch(f"{prefix}_depth", {p: row["depth"] for p, row in sockets.items()}),
        f"def {prefix}_seen : Evidence := ⟨{values}, {prefix}_x, {prefix}_depth⟩",
    ]


def cases_on_source(prefix: str, data: Record) -> str:
    lo, hi = data["final_head_band"]
    return f"""
theorem {prefix}_pose (fixtures : Choice → Int × Int) (w : World)
    (h : Compatible {prefix}_seen fixtures w) :
    w.owner = .diamond ∧ ({lo} ≤ head w w.third ∧ head w w.third ≤ {hi}) := by
  have first := h.first
  have second := h.second
  have third := h.diamond
  cases owner : w.owner
  · simp [owner, {prefix}_seen, Band.Has] at first second third
    simp [owner, head, datum]
    omega
  · simp [owner, {prefix}_seen, Band.Has] at first second
    omega
#print axioms {prefix}_pose"""


def check_option(prefix: str, label: str, data: Record) -> str:
    p = f".{label.lower()}"
    name = option_name(prefix, label)
    statement = option("w", label, data["answer"], "fixtures")
    used = data["socket_bands"][label]
    lo, hi = data["final_head_band"]
    x0, x1 = used["x"]
    y0, y1 = used["depth"]
    l0, l1 = data["lead_band"]
    common = f"""theorem {name} (fixtures : Choice → Int × Int) (w : World)
    (h : Compatible {prefix}_seen fixtures w) : {statement} := by
  have pose := ({prefix}_pose fixtures w h).2
  have px := h.socketX {p}
  have dp := h.socketDepth {p}
  have lead := h.cable
  simp [{prefix}_seen, {prefix}_x, {prefix}_depth, Band.Has] at px dp lead
  unfold option
"""
    if label in data["answer"]:
        dx = max(abs(lo - x1), abs(hi - x0))
        tactics = f"""  exact acceptRange (maxX := {dx}) (maxY := {y1}) (minL := {l0})
    (by omega) (by omega) (by omega) (by omega) (by decide) (by omega) (by decide)"""
    else:
        dx = max(lo - x1, x0 - hi, 0)
        if lo - x1 > 0:
            bound = (
                f"Int.mul_self_le_mul_self (by decide : (0 : Int) ≤ {dx}) (by omega)"
            )
        elif x0 - hi > 0:
            bound = (
                f"by have low : {dx} ≤ - (head w w.third - (fixtures {p}).1) := by omega\n"
                f"       simpa only [sqNeg] using (show sq {dx} ≤ sq (- (head w w.third - (fixtures {p}).1)) "
                f"from Int.mul_self_le_mul_self (by decide : (0 : Int) ≤ {dx}) low)"
            )
        else:
            bound = f"sqNonneg (head w w.third - (fixtures {p}).1)"
        tactics = f"""  exact rejectRange (minX := {dx}) (minY := {y0}) (maxL := {l1})
    ({bound}) (by decide) (by omega) (by omega) (by omega) (by decide)"""
    return common + tactics + f"\n#print axioms {name}"


def source_options(
    options: dict[str, str], answers: dict[str, str], source: Record
) -> list[str]:
    if options != CASE.options:
        raise ValueError(
            "The source scene options differ from the four visible sockets."
        )
    proofs = []
    for variant, answer in answers.items():
        prefix = f"gantry_{variant}"
        bands = source["bands"][variant]
        if bands["answer"] != answer:
            raise ValueError("The source intervals and exact cable geometry disagree.")
        proofs.extend(seen(prefix, bands))
        proof_fields = ", ".join(["by decide"] * 5)
        proofs.extend(
            (
                theorem(
                    f"{prefix}_world_conforms",
                    f"Compatible {prefix}_seen gantry_fixtures {prefix}_world",
                    f"by\n  refine ⟨{proof_fields}, ?_, ?_⟩\n  · intro p\n    cases p <;> decide\n  · intro p\n    cases p <;> decide",
                ),
                theorem(
                    f"{prefix}_source_has_witness",
                    f"∃ fixtures w, Compatible {prefix}_seen fixtures w",
                    f"⟨gantry_fixtures, {prefix}_world, {prefix}_world_conforms⟩",
                ),
                cases_on_source(prefix, bands),
            )
        )
        proofs.extend(check_option(prefix, label, bands) for label in LETTERS)
        args = f"(fixtures : Choice → Int × Int) (w : World) (h : Compatible {prefix}_seen fixtures w)"
        claims = " ∧ ".join(option("w", label, answer, "fixtures") for label in LETTERS)
        evidence = ", ".join(
            f"{option_name(prefix, label)} fixtures w h" for label in LETTERS
        )
        proofs.append(
            f"theorem {prefix}_source {args} : {claims} :=\n  ⟨{evidence}⟩\n#print axioms {prefix}_source"
        )
    return proofs


def labels(world: Record) -> dict[str, str]:
    return {variant: row["base"] for variant, row in world["answers"].items()}


RECIPE = Recipe(
    CASE.query,
    "gantry",
    source,
    exact,
    check_geometry,
    labels,
    option_proofs=source_options,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
    multiple_select=True,
)

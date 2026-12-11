"""Verify geometric world truth and projected source sufficiency for the trellis."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import interval, theorem
from spatial_benchmark.verification.recipe import Recipe

from ..layout import CONTROLS, OPTIONS, QUERY, STATES, geometry, state_for
from .rgb import source

PREFIX = "ginkgo"
MARKS = "ABCD"
BEDS = ("west", "east")


def labels(world: Record) -> dict[str, str]:
    return {name: world["authored_layout"]["states"][name]["answer"] for name in STATES}


def check_geometry(layout: Record, world: Record) -> list[str]:
    if (
        layout != geometry()
        or layout != world["authored_layout"]
        or world["stage"] != "dressed"
    ):
        raise ValueError("The evaluated dressed court disagrees with the typed layout.")
    found = {(row["variant"], row["view"]): row for row in world["captures"]}
    required = {(state, view) for state in STATES for view in (1, 2, 3, 4)} | {
        ("base", view) for view in CONTROLS
    }
    if set(found) != required or len(found) != len(world["captures"]):
        raise ValueError(
            "The evaluated core, supplementary, or control views are missing."
        )
    for (variant, view_id), row in found.items():
        role, state = state_for(variant, view_id)
        target = row["active_trellis"] + 1
        if (row["role"], row["state"], row["device"]) != (role, state, "CPU"):
            raise ValueError(
                "A native capture is bound to the wrong world, role, or device."
            )
        if role in (1, 4):
            expected_visibility = [role == 1, role == 4]
            if (
                row["bow"]["object"] != f"Red bow {target}"
                or [p["in_frame"] for p in row["target_pots"]] != expected_visibility
            ):
                raise ValueError(
                    "A tight source cannot support its own bow and single pot."
                )
        if role in (2, 3) and row["bow"]["object"] == f"Red bow {target}":
            raise ValueError("An overview or rear view reveals the bow directly.")
    return [
        "Camera rays hit the red bow in the two narrow originals. Each narrow original excludes the opposite pot center.",
        "The opaque roof and the rear angle prevent the other eligible originals from revealing the bow. The same-world rear photograph exposes a separately attached maintenance tag.",
        "The route starts at each bench's front-edge center and ends at the opening center in one ground plane. Side clutter is clear of the approach segments.",
    ]


def tuple_term(args: list[str]) -> str:
    return "⟨" + ", ".join(args) + "⟩"


def mark(index: int) -> str:
    return "." + MARKS[index].lower()


def choice_function(name: str, val_type: str, values: list[str]) -> str:
    return f"def {name} : Mark → {val_type}\n" + "\n".join(
        f"  | {mark(i)} => {value}" for i, value in enumerate(values)
    )


def point(coords: list[int]) -> str:
    return tuple_term([str(c) for c in coords])


def result(pred: str, yes: bool) -> str:
    return f"({pred})" if yes else f"(¬ ({pred}))"


def world_proofs(layout: Record, answers: dict[str, str], _source: Record) -> list[str]:
    lines = [
        "open GinkgoTrellis",
        choice_function(
            "benchStart", "GinkgoTrellis.Point", list(map(point, layout["benches_mm"]))
        ),
        choice_function(
            "opening",
            "GinkgoTrellis.Point",
            [point(row["center_mm"]) for row in layout["trellises"]],
        ),
    ]
    for state, data in (layout["states"] | layout["controls"]).items():
        stem = f"{PREFIX}_{state.replace('-', '_')}"
        world = stem + "_world"
        beds = "[" + ", ".join(point(bed) for bed in data["bed_mm"]) + "]"
        lines.append(
            f"def {world} : World := ⟨benchStart, opening, {mark(data['marked_arch'])}, {beds}⟩"
        )
        verdicts, names = [], []
        for i, label in enumerate(MARKS):
            statement = result(f"option {world} {mark(i)}", label in data["answer"])
            name = f"{stem}_world_option_{label.lower()}"
            lines.append(theorem(name, statement))
            verdicts.append(statement)
            names.append(name)
        if state in answers and answers[state] != data["answer"]:
            raise ValueError(
                "The recorded world answer disagrees with the layout verdict."
            )
        lines.append(theorem(f"{stem}_gt", " ∧ ".join(verdicts), tuple_term(names)))

    return lines


def truth(value: bool) -> str:
    return "true" if value else "false"


def finding(row: Record) -> str:
    route_x, bed_x = interval(row["route"]), interval(row["bed_x"])
    kind = row["kind"]
    if kind == "hit":
        return f".hit {row['row']} {route_x} {bed_x}"
    return f".{kind} {route_x} {bed_x} {interval(row['bed_y'])}"


def mid(band: list[int]) -> int:
    return sum(band) // 2


def center(bands: list[list[int]]) -> list[int]:
    return list(map(mid, bands))


def world_witness(
    stem: str,
    row: Record,
    annotations: Record,
) -> list[str]:
    codes = stem + "_codes"
    finds = stem + "_findings"
    evidence = stem + "_sources"
    photo_world = stem + "_photo_world"
    centers = [center(bands) for bands in annotations["bench_centers"]]
    ends = [center(bands) for bands in annotations["arch_centers"]]
    x2, y2 = ends[row["target"]]
    scene = [
        f"def {photo_world} : PhotoWorld :=\n"
        f"  ⟨{codes}, {mark(row['target'])},\n"
        "    (fun arch bench x y => PhotographedLine (rgbStarting bench) (rgbOpening arch) x y),\n"
        "    rgbBed⟩",
    ]
    proof = [
        "by",
        "  refine ⟨rfl, rfl, rfl, ?_⟩",
        "  intro seat which",
        "  cases seat <;> cases which",
    ]
    simplify = (
        f"simp [{evidence}, {finds}, {photo_world}, Finding.fits, PhotographedLine, "
        + ("rgbStarting, rgbOpening, rgbBed, Interval.Contains]")
    )
    for i, findings in enumerate(row["findings"]):
        x1, y1 = centers[i]
        for f in findings:
            proof.append("  · constructor")
            if f["kind"] == "hit":
                y = f["row"]
                x = (x1 * (y - y2) + x2 * (y1 - y)) // (y1 - y2)
                proof.append(f"    · refine ⟨{x}, ?_, ?_⟩")
                proof.append(f"      · {simplify}")
                proof.append(f"      · {simplify}")
                proof.append("    · intro x hx")
                proof.append(f"      {simplify} at hx ⊢")
            else:
                proof.append("    · intro x y hroute hrow")
                proof.append(f"      {simplify} at hroute hrow ⊢")
                proof.append("      omega")
                proof.append("    · intro x y hbed")
                proof.append(f"      {simplify} at hbed ⊢")
            proof.append("      omega")
    scene.append(
        theorem(
            f"{stem}_compatible", f"Admits {evidence} {photo_world}", "\n".join(proof)
        )
    )
    scene.append(
        theorem(
            f"{stem}_inhabited",
            f"∃ w, Admits {evidence} w",
            f"⟨{photo_world}, {stem}_compatible⟩",
        )
    )
    return scene


def source_proofs(
    options: dict[str, str], answers: dict[str, str], report: Record
) -> list[str]:
    if options != OPTIONS:
        raise ValueError("The four listed bench options changed.")
    annotations = report["annotations"]
    lines = [
        choice_function(
            "rgbStarting",
            "GinkgoTrellis.Point",
            [point(center(row)) for row in annotations["bench_centers"]],
        ),
        choice_function(
            "rgbOpening",
            "GinkgoTrellis.Point",
            [point(center(row)) for row in annotations["arch_centers"]],
        ),
        "def PhotographedLine (s f : GinkgoTrellis.Point) (x y : Int) : Prop :=\n"
        "  f.y ≤ y ∧ y ≤ s.y ∧ (s.x * (y - f.y) + f.x * (s.y - y)) / (s.y - f.y) = x",
        "def rgbBed : BedId → Int → Int → Prop\n"
        + "\n".join(
            f"  | .{bed['name']}, x, y => {bed['inner_x'][0]} ≤ x ∧ x ≤ {bed['inner_x'][1]} ∧ y = {bed['witness_y']}"
            for bed in annotations["beds"]
        ),
    ]
    for variant, row in report["variants"].items():
        if row["answer"] != answers[variant]:
            raise ValueError("The original-only measurements and the world disagree.")
        stem = f"{PREFIX}_{variant}"
        codes = stem + "_codes"
        finds = stem + "_findings"
        evidence = stem + "_sources"
        lines.append(
            choice_function(
                codes,
                "Bool × Bool",
                ["(" + ", ".join(map(truth, pair)) + ")" for pair in row["codes"]],
            )
        )
        lines.append(
            f"def {finds} : Mark → BedId → Finding\n"
            + "\n".join(
                f"  | {mark(i)}, .{bed} => {finding(item)}"
                for i, items in enumerate(row["findings"])
                for bed, item in zip(BEDS, items, strict=True)
            )
        )
        lines.append(
            f"def {evidence} : Evidence := "
            + tuple_term(
                [
                    codes,
                    truth(row["left"]),
                    truth(row["right"]),
                    mark(row["target"]),
                    finds,
                ]
            )
        )
        lines.append(
            theorem(
                f"{stem}_unique",
                f"∀ arch, pairMatches {evidence} arch → arch = {evidence}.measuredArch",
                f"by intro arch; cases arch <;> simp [pairMatches, {evidence}, {codes}]",
            )
        )
        lines.extend(world_witness(stem, row, annotations))
        claims, use = [], []
        for i, letter in enumerate(MARKS):
            selected = letter in answers[variant]
            claim = result(f"photoOption w {mark(i)}", selected)
            name = option_name(stem, letter)
            from_photos = f"fromPhotos {evidence} w {mark(i)} h {stem}_unique (by decide) (by decide)"
            proof = (
                f"fun w h => ({from_photos}).mpr (by decide)"
                if selected
                else f"fun w h p => (show ¬ supported {evidence} {mark(i)} from by decide) (({from_photos}).mp p)"
            )
            lines.append(theorem(name, f"∀ w, Admits {evidence} w → {claim}", proof))
            claims.append(claim)
            use.append(f"{name} w h")
        lines.append(
            theorem(
                f"{stem}_source",
                f"∀ w, Admits {evidence} w → " + " ∧ ".join(claims),
                "fun w h => " + tuple_term(use),
            )
        )
    return lines


RECIPE = Recipe(
    QUERY,
    PREFIX,
    source,
    world_proofs,
    check_geometry,
    labels,
    option_proofs=source_proofs,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
    multiple_select=True,
)

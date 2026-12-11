"""Bind physical mirror-order receipts and fork the proof into four options."""

from json import dumps, loads
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_003_two_mirror_inspection.case import CASE
from spatial_benchmark.dataset.cases.case_003_two_mirror_inspection.layout import (
    CHARTS,
    COVER_BLUE,
    OPTICAL_SIZE,
    ORIGINALS,
    STATIONS,
    TWIN,
    WORLDS,
    World,
    answer,
    check_optics,
    decode,
)
from spatial_benchmark.dataset.cases.case_003_two_mirror_inspection.verification.evidence import (
    MARKS,
    TWIN_SOUTH_LIPS,
    source,
)
from spatial_benchmark.dataset.packets.originals import VARIANTS
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import interval, theorem
from spatial_benchmark.verification.recipe import Recipe

PREFIX = "two_mirror"
PAIR = {"base": "base", "twin": TWIN}
BRASS = "Brass reflecting face"
BLUE = "Blue reflecting face"
DISK = "Suspended red disk"


def verify_frame(row: Record, base: Record) -> None:
    role, name, cover = decode(row["view"], row["variant"])
    model = WORLDS[name]
    findings = row["findings"]
    size = OPTICAL_SIZE if role == 1 else CHARTS[role].size
    if (
        row["camera"]["matrix_world"] != base["camera"]["matrix_world"]
        or row["camera"]["lens_mm"] != base["camera"]["lens_mm"]
        or findings["role"] != role
        or findings["state"] != name
        or findings["cover"] != cover
        or findings["size_px"] != list(size)
        or findings["mesh_answers"]
        != {letter: letter in answer(model) for letter in STATIONS}
    ):
        raise ValueError(
            f"Evidence changed its declared pose or geometry for {row['path']}."
        )
    visible = findings["visible"]
    if role == 1:
        path = [BRASS, BLUE, DISK]
        if cover == "Brass":
            path = ["Brass opaque cover"]
        if cover == "Blue":
            path = [BRASS, "Blue opaque cover"]
        if (
            findings["optic"] != "PERSP"
            or visible["path"] != path
            or visible["supporting_disk_rays"] != 9
            or visible["path_check"] != check_optics(model)
        ):
            raise ValueError(
                f"Incorrect ordered first-surface return in {row['path']}."
            )
        return

    if findings["optic"] != "ORTHO" or visible["concealed_disk_samples"] != 6:
        raise ValueError(f"An unreflected alternative enters {row['path']}.")
    if row["view"] in ORIGINALS:
        marks = dict(MARKS[role])
        if row["variant"] == "twin" and role == 5:
            marks.update(TWIN_SOUTH_LIPS)
        for key, center in marks.items():
            rendered = visible["proposed_marks_px"][key]
            if any(
                abs(x - (v - 0.5)) > 2
                for x, v in zip(center, rendered[:2], strict=True)
            ):
                raise ValueError(
                    f"The registered mark {key} left its admitted reading in {row['path']}."
                )


def check_geometry(geometry: Record, world: Record) -> list[str]:
    if geometry != loads(dumps(CASE.layout())) or world["authored_layout"] != geometry:
        raise ValueError("The proof and renderer must share one frozen scene.")
    if world["stage"] != "dressed" or not world["extra_clutter"]:
        raise ValueError("Use dressed originals and both intervention families.")
    expected = {(variant, view) for variant in VARIANTS for view in ORIGINALS} | {
        ("base", view) for view in range(7, COVER_BLUE + 1)
    }
    index = {(row["variant"], row["view"]): row for row in world["captures"]}
    if index.keys() != expected or len(index) != len(world["captures"]):
        raise ValueError(
            "A rendered matched-world or independent cover capture is missing."
        )
    for (variant, view), row in index.items():
        role, _, _ = decode(view, variant)
        verify_frame(row, index["base", role])
    return [
        "same scene JSON, fixed camera receipts per view role, and four physical sight tests for every capture",
        "finite Brass and Blue apertures, independently cover-tested in image order with nine red-region mesh rays",
        "direct, Blue-first, single Brass, and third-return paths excluded by hood field, front order, finite faces and short-return blade",
        "survey cameras exclude six body samples or find their suspended disk blocked by the support",
        "selected survey marks fall within their admitted photograph-derived reading intervals",
    ]


def labels(world: Record) -> dict[str, str]:
    return {variant: world["outcomes"][name] for variant, name in PAIR.items()}


def list_of(items: list[str]) -> str:
    return "[" + ", ".join(items) + "]"


def exact_world(name: str, model: World) -> str:
    value = model.slope * 1000
    if value.denominator != 1:
        raise ValueError("The world direction must be exact in per-thousand units.")
    gates = (
        list_of([interval(gap) for gap in gaps])
        for gaps in (model.south_gaps, model.north_gaps)
    )
    south, north = gates
    return (
        f"def {name} : World := ⟨{model.first_x}, {model.second_x}, {model.rail_x}, "
        f"{value.numerator}, {south}, {north}⟩"
    )


def chart(name: str, result: Record) -> str:
    gap_one, gap_two = (
        f"⟨{interval(left)}, {interval(right)}⟩" for left, right in result["gaps_mm"]
    )
    return f"def {name} : ChartReading := ⟨{interval(result['crossing_mm'])}, {gap_one}, {gap_two}⟩"


def rounded_target_theorems(prefix: str, reading: Record, world: str) -> list[str]:
    cx = reading["camera_x_mm"]
    cy = reading["camera_y_mm"]
    brass = reading["brass_plane_x_mm"]
    blue = reading["blue_plane_x_mm"]
    tx = reading["track_x_mm"]
    ty = reading["target_y_mm"]
    slope = reading["slope_per_10000"]
    run = reading["unfolded_run_mm"]
    statement = (
        "∀ (cx brass blue rail : Int), "
        f"{cx[0]} ≤ cx → cx ≤ {cx[1]} → {brass[0]} ≤ brass → brass ≤ {brass[1]} → "
        f"{blue[0]} ≤ blue → blue ≤ {blue[1]} → {tx[0]} ≤ rail → rail ≤ {tx[1]} → "
        f"{run[0]} ≤ thirdRun cx brass blue rail ∧ thirdRun cx brass blue rail ≤ {run[1]}"
    )
    return [
        theorem(
            f"{prefix}_unfolded",
            statement,
            "by intro cx brass blue rail hcl hch hbl hbh hul huh htl hth; rw [unfolded]; omega",
        ),
        theorem(
            f"{prefix}_target_row",
            f"∀ (cy theta d : Int), {cy[0]} ≤ cy → cy ≤ {cy[1]} → "
            f"{slope[0]} ≤ theta → theta ≤ {slope[1]} → {run[0]} ≤ d → d ≤ {run[1]} → "
            f"{10000 * ty[0]} ≤ 10000 * cy + theta * d ∧ 10000 * cy + theta * d ≤ {10000 * ty[1]}",
            "by\n  intro cy theta d hc₁ hc₂ hs₁ hs₂ hd₁ hd₂\n"
            f"  have bounds := positiveProducts theta d {interval(slope)} {interval(run)} "
            "⟨hs₁, hs₂⟩ ⟨hd₁, hd₂⟩ (by decide) (by decide)\n"
            f"  change {slope[0] * run[0]} ≤ theta * d ∧ "
            f"theta * d ≤ {slope[1] * run[1]} at bounds\n  omega",
        ),
        theorem(
            f"{prefix}_target_world_compatible",
            f"{tx[0]} ≤ {world}.rail ∧ {world}.rail ≤ {tx[1]} ∧ "
            f"{1000 * ty[0]} ≤ targetRowMilli {world} ∧ targetRowMilli {world} ≤ {1000 * ty[1]}",
        ),
    ]


def proofs(
    geometry: Record, archived: dict[str, str], source_receipt: Record
) -> list[str]:
    result = [
        "open DoubleInspection",
        "#print axioms DoubleInspection.unfolded",
        "#print axioms DoubleInspection.directionAfterTwo",
        "#print axioms DoubleInspection.fitsFirst",
        "#print axioms DoubleInspection.fitsSecond",
        "#print axioms DoubleInspection.missesBoth",
    ]
    for stem, key in {**{key: key for key in WORLDS}, "twin": TWIN}.items():
        model = WORLDS[key]
        prefix = f"{PREFIX}_{stem.replace('-', '_')}"
        world = f"{prefix}_world"
        select = answer(model)
        result += [
            exact_world(world, model),
            theorem(
                f"{prefix}_{'gt' if stem in VARIANTS else 'counterexample'}",
                f"answers {world} = {list_of(['.' + letter.lower() for letter in select])}",
            ),
            theorem(f"{prefix}_first_surface_order", f"FiniteOrder {world}"),
            theorem(f"{prefix}_short_path_blockers", f"RejectsShortPaths {world}"),
        ]
        if stem not in VARIANTS:
            continue
        read = source_receipt["readings"][stem]
        if read["answer"] != archived[stem] or select != archived[stem]:
            raise ValueError(
                "The four original-image decisions disagree with the exact world."
            )
        result += rounded_target_theorems(prefix, read, world)
        for letter in STATIONS:
            result.append(
                theorem(
                    f"{prefix}_world_option_{letter.lower()}",
                    f"openRoute {world} .{letter.lower()} = {'true' if letter in select else 'false'}",
                )
            )
    return result


def option_proofs(
    options: dict[str, str], archived: dict[str, str], source_receipt: Record
) -> list[str]:
    if set(options) != set(STATIONS):
        raise ValueError("The four low mounts require four independent choices.")
    result = []
    for variant in VARIANTS:
        prefix = f"{PREFIX}_{variant}"
        names, goals, obligations = [], [], []
        for letter, verdict in source_receipt["readings"][variant]["verdicts"].items():
            label = letter.lower()
            measurement = f"{prefix}_reading_{label}"
            result.append(chart(measurement, verdict))
            name = option_name(prefix, letter)
            claim = f"{'¬ ' if letter not in archived[variant] else ''}{label}.clears"
            goal = f"Registered {measurement} {label}"
            gap = verdict["admitting_gap"]
            if gap is None:
                tactic = "missesBoth seen (by decide) (by decide)"
            else:
                tactic = f"{('fitsFirst', 'fitsSecond')[gap]} seen (by decide)"
            result.append(
                theorem(
                    name,
                    f"∀ {label} : SightSection, {goal} → {claim}",
                    f"by intro {label} seen; exact {tactic}",
                )
            )
            goals.append(f"({claim})")
            names.append(f"{name} {label} h{label}")
            obligations.append(goal)
        result.append(
            theorem(
                f"{prefix}_source",
                "∀ a b c d : SightSection, "
                + " → ".join(obligations + [" ∧ ".join(goals)]),
                f"by intro a b c d ha hb hc hd; exact ⟨{', '.join(names)}⟩",
            )
        )
    return result


RECIPE = Recipe(
    CASE.query,
    PREFIX,
    source,
    proofs,
    check_geometry,
    labels,
    option_proofs=option_proofs,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
    multiple_select=True,
)

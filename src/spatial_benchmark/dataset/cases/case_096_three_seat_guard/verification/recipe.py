"""Recover screw travel, seat plane, and crate-sweep margins from the five RGB views."""

from itertools import product
from pathlib import Path

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_chart import (
    Point,
    displacement_bands,
    find_centers,
)
from spatial_benchmark.dataset.packets.originals import original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe

from spatial_benchmark.dataset.cases.case_096_three_seat_guard.layout import (
    CONTROL_ROLES,
    FRONT_Y,
    GRID_MM,
    GUIDE_BREAKS,
    QUERY,
    RUN_X,
    SOURCE,
    geometry,
)

PREFIX = "three_seat"
LETTERS = "ABCD"
Band = list[int]


def relative(frame: dict[str, Point], end: str, start: str, error: float) -> list[Band]:
    x, y = frame[end]
    ox, oy = frame[start]
    extra = 2 * (error - 1.25)
    lower = displacement_bands((x - ox - extra, oy - y - extra), frame, 2 * GRID_MM)
    upper = displacement_bands((x - ox + extra, oy - y + extra), frame, 2 * GRID_MM)
    return [[lo[0], hi[1]] for lo, hi in zip(lower, upper, strict=True)]


def score(
    left: int,
    right: int,
    rear: int,
    x_run: int,
    y_run: int,
    rear_y: int,
    x: int,
    y: int,
    top: int,
) -> int:
    return (
        (left - top) * x_run * y_run
        + (right - left) * y * x_run
        + (rear - left) * x * y_run
        - (right - left) * rear_y * x
    )


def values(state: Record) -> list:
    angles = [
        pitch * turn
        for pitch, turn in zip(state["threads"], state["rotations"], strict=True)
    ]
    rise = dict(state["guide_profiles"])[state["guide_seat"]]
    lanes = [
        [x, y, top, GUIDE_BREAKS[1] if label == "D" else x, rise if label == "D" else 0]
        for label, (x, y), top in zip(
            LETTERS, state["lanes"], state["heights"], strict=True
        )
    ]
    return [
        *state["initial"],
        *angles,
        state["rear"],
        FRONT_Y,
        RUN_X,
        FRONT_Y // 2,
        *lanes,
    ]


def signs(state: Record) -> list[int]:
    left, right, move_left, move_right, rear, y_run, x_run, rear_y, *lanes = values(
        state
    )
    prefix = left + move_left, right + move_right, rear, x_run, y_run, rear_y
    return [
        min(score(*prefix, x, y, top), score(*prefix, peak, y, top + rise))
        for x, y, top, peak, rise in lanes
    ]


def answer_for(state: Record) -> str:
    return "".join(
        letter for letter, gap in zip(LETTERS, signs(state), strict=True) if gap > 0
    )


def labels(world: Record) -> dict[str, str]:
    return {n: answer_for(world[n]) for n in ("base", "twin")}


def check_geometry(layout: Record, rendered: Record) -> list[str]:
    if layout != geometry() or layout != rendered["authored_layout"]:
        raise ValueError(
            "Support, mounted screw, and tray geometries must come from the same scene."
        )
    for variant, state in layout["states"].items():
        a, b, da, db, rear, y_span, _, rear_y, *_ = values(state)
        z0, z1 = a + da, b + db
        if not (z1 > z0 and (rear - z0) * y_span > (z1 - z0) * rear_y):
            raise ValueError(
                f"Expected increasing guard clearance in both directions for {variant}."
            )
    return [
        "Three noncollinear seating points fix one rigid plane.",
        "The installed guide pitch uniquely matches one photographed machined grade, and its peak is between crate D's entry and stop.",
        "Positive floor derivatives give the lower leading corner at each carrier position. On each straight guide segment minimum clearance is at an endpoint.",
    ]


def guide_observation(
    floor: dict[str, Point], guide: dict[str, Point], error: float
) -> tuple[Band, Band, Record]:
    fitted = relative(floor, "fitted_right", "fitted_left", error)[0]
    _, offset = relative(floor, "fitted_left", "D", error)
    if not 8 < offset[0] <= offset[1] < 65:
        raise ValueError("The fitted profile key is not bound to crate D's guide.")
    matches = {}
    for name in ("guide0", "guide1"):
        pitch = relative(guide, name + "_right", name + "_left", error)[0]
        if max(fitted[0], pitch[0]) <= min(fitted[1], pitch[1]):
            matches[name] = pitch
    if len(matches) != 1:
        raise ValueError("The fitted pin pitch must bind to one visible profile.")
    name, pitch = next(iter(matches.items()))
    a, peak, b = (
        relative(guide, f"{name}_{key}", name + "_datum", error)
        for key in ("rise", "peak", "flat")
    )
    if not a[0][1] < peak[0][0] <= peak[0][1] < b[0][0]:
        raise ValueError("The three traced grade stations must be ordered.")
    if any(not lo <= 0 <= hi for _, (lo, hi) in (a, b)) or peak[1][0] <= 0:
        raise ValueError("Both traced ends must be level around a positive crest.")
    return (
        peak[0],
        peak[1],
        {
            "matched_pitch_mm": pitch,
            "fitted_pitch_mm": fitted,
            "grade_start": a,
            "grade_peak": peak,
            "grade_end": b,
        },
    )


def observed_clearance(marks: list[dict[str, Point]], error: float) -> Record:
    threads, fitted, initial, floor, crates, guide = marks
    risers = []
    for key in ("S", "T"):
        amount = relative(threads, key + "turned", key + "idle", error)[1]
        turn = relative(fitted, "arrow_" + key, "turn_" + key, error)[0]
        if turn[0] <= 0 <= turn[1]:
            raise ValueError("Adjustment arrow is ambiguous.")
        if turn[1] < 0:
            amount = [-amount[1], -amount[0]]
        idle = relative(initial, key, "base", error)[1]
        risers.append([a + b for a, b in zip(amount, idle, strict=True)])
    rear = relative(initial, "rear", "base", error)[1]
    run, y_offset = relative(floor, "rear", "s0", error)
    span = relative(floor, "s1", "s0", error)[1]
    left, right = risers
    slope_z = [end - start for start, end in product(left, right)]
    slope_x = [
        (rear_z - left_z) * width - (right_z - left_z) * y_rear
        for rear_z, left_z, right_z, width, y_rear in product(
            rear, left, right, span, y_offset
        )
    ]
    if min(slope_z) <= 0 or min(slope_x) <= 0:
        raise ValueError("At least one admissible plane fails the slope test.")
    peak_x, lift, trace = guide_observation(floor, guide, error)
    denominator = [run[0] * span[0], run[1] * span[1]]
    out = []
    witness = {}
    for letter in LETTERS:
        x, y = relative(floor, letter, "s0", error)
        top = relative(crates, letter, "base", error)[1]

        def bound(x_band: Band, height: Band) -> Band:
            corners = [
                score(*v)
                for v in product(
                    left, right, rear, run, span, y_offset, x_band, y, height
                )
            ]
            return [min(corners), max(corners)]

        stop = bound(x, top)
        possible = [stop]
        witness[letter] = {"stop": stop}
        if letter == "D":
            # The unraised breaks are farther towards the high end than the stop.
            first = trace["grade_start"][0]
            last = trace["grade_end"][0]
            if not x[1] < first[0] < last[1] < run[0]:
                raise ValueError("The grade must be traversed between entry and stop.")
            peak = bound(peak_x, [sum(pair) for pair in zip(top, lift, strict=True)])
            possible.append(peak)
            witness[letter]["grade_peak"] = peak
        decision = [min(b[0] for b in possible), min(b[1] for b in possible)]
        out.append(decision)
        witness[letter]["whole_path"] = decision
    return {
        "scores": out,
        "risers_mm": risers,
        "slope_x_scaled": min(slope_x),
        "slope_y": min(slope_z),
        "positive_denominator": denominator,
        "registered_guide": trace,
        "clearance_witness": witness,
    }


def source(root: Path, layout: Record, rendered: Record) -> Record:
    rows = {(r["variant"], r["view"]): r for r in rendered["captures"]}
    paths = {}
    for name, images in original_images(root).items():
        if [image["view"] for image in images] != list(SOURCE):
            raise ValueError(
                "The six stages of guard clearance evidence must stay ordered."
            )
        paths[name] = [
            (root / shot["path"], rows[name, shot["view"]]) for shot in images
        ]
    for number, (role, name) in CONTROL_ROLES.items():
        row = rows["base", number]
        alternate = (root / row["path"], row)
        if sha(alternate[0].read_bytes()) == sha(
            paths["base"][role - 1][0].read_bytes()
        ):
            raise ValueError(f"The {name} intervention is visually indistinguishable.")
        if name != "twin":
            paths[name] = [*paths["base"]]
            paths[name][role - 1] = alternate

    variants = {}
    cache = {}
    for name, shots in paths.items():
        marks = []
        for path, row in shots:
            digest = row["sha256"]
            if sha(path.read_bytes()) != digest or row["projection"] != "ORTHO":
                raise ValueError(
                    "Measure these geometry bands from the archived RGB sources."
                )
            if digest not in cache:
                cache[digest] = find_centers(path, row["marks"], 17)
            marks.append(cache[digest])
        results = observed_clearance(marks, 1.25)
        expected = signs(layout["states"][name])
        checks = {"native": results}
        if name in ("base", "twin"):
            checks["stress_3px"] = observed_clearance(marks, 3.0)
        for read in checks.values():
            if any(
                not lo <= exact <= hi or lo <= 0 <= hi
                for exact, (lo, hi) in zip(expected, read["scores"], strict=True)
            ):
                raise ValueError(f"The image intervals do not certify {name}: {read}")
        variants[name] = results | {k: v for k, v in checks.items() if k != "native"}
    return {
        "variants": variants,
        "premises": "The signed movement registers to installed seats. The calibrated dowel separation binds the fitted grade to the side profile. The flat lowest stop and interior crest suffice because slopes are positive and the clearance is affine between grade breaks.",
    }


def pack(value: list | int) -> str:
    if isinstance(value, int):
        return str(value)
    return "⟨" + ", ".join(pack(v) for v in value) + "⟩"


def verdict(world: str, letter: str, answer: str) -> str:
    prop = f"outcome {world} .{letter.lower()}"
    return f"({prop})" if letter in answer else f"(¬ {prop})"


def proofs(layout: Record, _labels: dict[str, str], obs: Record) -> list[str]:
    lines = ["open ThreeSeat"]
    for name, state in layout["states"].items():
        prefix = f"{PREFIX}_{name}"
        world = f"{prefix}_world"
        answer = answer_for(state)
        lines.append(f"def {world} : World := {pack(values(state))}")
        lines.append(
            theorem(
                prefix + "_gt",
                " ∧ ".join(verdict(world, letter, answer) for letter in LETTERS),
            )
        )
        if name not in obs["variants"]:
            continue
        evidence = f"{prefix}_evidence"
        lines.append(
            f"def {evidence} : Evidence := {pack(obs['variants'][name]['scores'])}"
        )
        lines.append(theorem(prefix + "_compatible", f"Admits {evidence} {world}"))
        lines.append(
            theorem(
                prefix + "_inhabited",
                f"∃ w, Admits {evidence} w",
                f"⟨{world}, {prefix}_compatible⟩",
            )
        )
        options = []
        for letter in LETTERS:
            op = option_name(prefix, letter)
            steps = f"by\n  intro w h\n  simp [outcome]\n  simp [Admits, ThreeSeat.Contains, {evidence}] at h\n  omega"
            lines.append(
                theorem(
                    op,
                    f"∀ w, Admits {evidence} w → {verdict('w', letter, answer)}",
                    steps,
                )
            )
            options.append(f"{op} w h")
        joined = " ∧ ".join(verdict("w", letter, answer) for letter in LETTERS)
        lines.append(
            theorem(
                prefix + "_source",
                f"∀ w, Admits {evidence} w → {joined}",
                "fun w h => ⟨" + ", ".join(options) + "⟩",
            )
        )
    return lines


RECIPE = Recipe(
    query=QUERY,
    prefix=PREFIX,
    source=source,
    proofs=proofs,
    check_geometry=check_geometry,
    labels=labels,
    lean_sources=Path(__file__).parents[1] / "lean",
    multiple_select=True,
)

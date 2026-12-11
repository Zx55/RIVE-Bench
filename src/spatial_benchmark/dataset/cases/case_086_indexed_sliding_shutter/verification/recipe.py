"""Certify a shared displacement from two genuine repeat strips."""

from itertools import pairwise
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.verification.evidence.optical.certificates import (
    check_layout,
    labels,
    theorem,
)
from spatial_benchmark.verification.evidence.optical.pixels import (
    axis_at,
    center,
    hue,
    rgb,
)
from spatial_benchmark.dataset.packets.originals import original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.recipe import Recipe
from spatial_benchmark.dataset.cases.case_086_indexed_sliding_shutter.layout import (
    QUERY,
)

PREFIX = "indexed_shutter"


def integer_index(value: float, lo: float, hi: float) -> int:
    index = round(value)
    # The fixture is locked to equal-spaced discrete slots. Adjacent decisions
    # are separated by an entire step, much more than the pixel-read interval.
    if not (index - 0.30 < lo <= hi < index + 0.30):
        raise ValueError(f"Readout does not resolve one indexed slot: {(lo, hi)}.")
    return index


def source(root: Path, layout: Record, world: Record) -> Record:
    captures = {(p["variant"], p["view"]): p for p in world["captures"]}
    result = {}
    for variant, images in original_images(root).items():
        if [p["view"] for p in images] != layout["core"]:
            raise ValueError(
                "Both physical repeat strips and three registration views are required."
            )
        readings = {}
        for photo in images:
            role = photo["view"]
            capture = captures[variant, role]
            if photo["sha256"] != capture["sha256"]:
                raise ValueError("A measured shutter chart has changed bytes.")
            mat = rgb(root / photo["path"])
            marks = capture["findings"]["marks_px"]
            a = center(mat, marks["a"], (15, 14), hue("blue"))[0]
            b = center(mat, marks["b"], (15, 14), hue("amber"))[0]
            colors = (
                {
                    k: "rust" if role == 1 else "teal"
                    for k in marks
                    if k.startswith("repeat")
                }
                if role in (1, 2)
                else {"start": "teal", "end": "rust"}
                if role == 3
                else {k: "teal" for k in marks if k.startswith("cut")}
                if role == 4
                else dict(zip("ABCD", ("teal", "rust", "purple", "amber"), strict=True))
            )
            bounds = (-9, 9) if role in (1, 2) else (-14, 20) if role == 4 else (0, 20)
            values = {}
            for key, c in colors.items():
                x = center(mat, marks[key], (16, 16), hue(c))[0]
                v = axis_at(x, a, b, *bounds, 2)
                values[key] = integer_index(float((v.lo + v.hi) / 2), *v.values())
            readings[role] = values

        periods, phases = [], []
        for role in (1, 2):
            outputs = sorted(readings[role].values())
            pitches = {right - left for left, right in pairwise(outputs)}
            if len(outputs) < 3 or len(pitches) != 1:
                raise ValueError("The observed repeats do not support one period.")
            period = pitches.pop()
            periods.append(period)
            phases.append(outputs[0] % period)
        limits = readings[3]["start"], readings[3]["end"]
        eligible = [
            i
            for i in range(limits[0], limits[1] + 1)
            if all(i % p == r for p, r in zip(periods, phases, strict=True))
        ]
        if len(eligible) != 1:
            raise ValueError("The two measured phases and stops leave an alias.")
        cuts = sorted(readings[4].values())
        holes = [readings[5][k] for k in "ABCD"]
        result[variant] = {
            "periods": periods,
            "phases": phases,
            "limits": list(limits),
            "shift": eligible[0],
            "cutouts": cuts,
            "guides": holes,
            "pixel_allowance": 2,
            "readings": {str(k): v for k, v in readings.items()},
        }
    return result


def lean_list(values: list[int]) -> str:
    return "[" + ", ".join(str(v) for v in values) + "]"


def room_term(
    limits: list[int],
    periods: list[int],
    phase: list[int],
    cuts: list[int],
    guides: list[int],
) -> str:
    return (
        f"⟨{limits[0]}, {limits[1]}, {periods[0]}, {periods[1]}, "
        f"{phase[0]}, {phase[1]}, {lean_list(cuts)}, {lean_list(guides)}⟩"
    )


def proofs(layout: Record, answers: dict[str, str], evidence: Record) -> list[str]:
    result = ["open IndexedShutter"]
    for name, w in layout["worlds"].items():
        index = w["shift"]
        words = room_term(
            w["rail"], [4, 5], [index % 4, index % 5], w["cutouts"], w["guides"]
        )
        result.append(f"def {PREFIX}_{name}_fixture : Fixture := {words}")
        if name != "base":
            result.append(
                theorem(
                    f"{PREFIX}_{name}_flips",
                    f"signature {PREFIX}_base_fixture 7 ≠ signature {PREFIX}_{name}_fixture {index}",
                )
            )
    for variant, answer in answers.items():
        w = layout["worlds"][variant]
        observed = evidence[variant]
        typed = f"{PREFIX}_{variant}"
        f = f"{typed}_fixture"
        index = w["shift"]
        fixture = f"{typed}_observation"
        obs = room_term(
            observed["limits"],
            observed["periods"],
            observed["phases"],
            observed["cutouts"],
            observed["guides"],
        )
        result.append(f"def {fixture} : Fixture := {obs}")
        result.append(theorem(f"{typed}_matches_render", f"sameFixture {fixture} {f}"))
        gt = " ∧ ".join(
            f"passes {f} {index} {i} = {'true' if k in answer else 'false'}"
            for i, k in enumerate("ABCD")
        )
        result.append(theorem(f"{typed}_gt", gt))
        result.append(
            theorem(f"{typed}_source_nonempty", f"AtPosition {fixture} {index}")
        )
        result.append(
            theorem(
                f"{typed}_unique",
                f"∀ n : Int, AtPosition {fixture} n → n = {index}",
                f"by intro n h; change ({observed['limits'][0]} : Int) ≤ n ∧ n ≤ {observed['limits'][1]} ∧ n % {observed['periods'][0]} = {observed['phases'][0]} ∧ n % {observed['periods'][1]} = {observed['phases'][1]} at h; omega",
            )
        )
        query = " ∧ ".join(
            f"passes {fixture} n {i} = {'true' if k in answer else 'false'}"
            for i, k in enumerate("ABCD")
        )
        body = f"by intro n h; rw [{typed}_unique n h]; decide"
        result.append(
            theorem(
                f"{typed}_source", f"∀ n : Int, AtPosition {fixture} n → {query}", body
            )
        )
        for i, key in enumerate("ABCD"):
            result.append(
                theorem(
                    option_name(typed, key),
                    f"∀ n : Int, AtPosition {fixture} n → passes {fixture} n {i} = {'true' if key in answer else 'false'}",
                    body,
                )
            )
    return result


RECIPE = Recipe(
    QUERY,
    PREFIX,
    source,
    proofs,
    check_layout,
    labels,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
    multiple_select=True,
)

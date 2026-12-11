"""The RGB slope and onset intervals bound the whole swept stop test."""

from fractions import Fraction
from math import ceil, floor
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

from spatial_benchmark.dataset.cases.case_093_compound_wedge_lift.layout import (
    GRID_MM,
    QUERY,
    SOURCE,
    geometry,
    top_twice,
)

PREFIX = "compound_lift"
LETTERS = "ABCD"


def check_geometry(layout: Record, rendered: Record) -> list[str]:
    if layout != geometry() or rendered["authored_layout"] != layout:
        raise ValueError(
            "The checked wedge, guide and keeper bodies must have the same layout."
        )
    for state in layout["states"].values():
        if (
            min(state["slopes"]) < 0
            or max(top_twice(stop[1], state) for stop in state["stops"]) >= 1400
        ):
            raise ValueError(
                "The monotone finger could leave the top of the installed keepers."
            )
    return [
        "Both individual wedge slopes are nonnegative in the direction of travel.",
        "The finite guide stroke and shoulder faces bound the full longitudinal overlap.",
        "The keeper supports continue above the greatest finger height anywhere under a stop.",
    ]


def relative(frame: dict[str, Point], key: str, datum: str) -> list[list[int]]:
    x, y = frame[key]
    ox, oy = frame[datum]
    return displacement_bands((x - ox, oy - y), frame, 2 * GRID_MM)


def slope(frame: dict[str, Point]) -> list[Fraction]:
    ax, ay = frame["start"]
    bx, by = frame["end"]
    span = bx - ax
    rise = ay - by
    if span < 200:
        raise ValueError("Use the long exposed ramp section.")
    signs = [
        Fraction(str(2 * (rise + dy))) / Fraction(str(span + dx))
        for dy in (-2.5, 2.5)
        for dx in (-2.5, 2.5)
    ]
    return [max(Fraction(0), min(signs)), max(signs)]


def source(root: Path, layout: Record, rendered: Record) -> Record:
    indexed = {(r["variant"], r["view"]): r for r in rendered["captures"]}
    variants = {}
    for variant, images in original_images(root).items():
        if [image["view"] for image in images] != list(SOURCE):
            raise ValueError("All four wedge and stop gauges are required.")
        raw = []
        for image in images:
            row = indexed[variant, image["view"]]
            path = root / image["path"]
            if sha(path.read_bytes()) != row["sha256"] or row["projection"] != "ORTHO":
                raise ValueError("Read the frozen orthographic gauge original.")
            raw.append(find_centers(path, row["marks"], 17))
        m = [slope(raw[0]), slope(raw[1])]
        placed, panel = raw[2:]
        origins = [relative(placed, f"onset{i}", "origin_hook")[0] for i in range(2)]
        initial = relative(placed, "top", "origin_hook")[1]
        stroke = relative(placed, "travel_stop", "origin_hook")[0]
        guard = relative(panel, "top_guard", "origin_hook")[1]
        bound = []
        for letter, stop in zip(
            LETTERS, layout["states"][variant]["stops"], strict=True
        ):
            x_start, z_start = relative(panel, letter + "_lo", "origin_hook")
            x_end, z_end = relative(panel, letter + "_hi", "origin_hook")
            z = [max(z_start[0], z_end[0]), min(z_start[1], z_end[1])]
            end = [min(a, b) for a, b in zip(stroke, x_end, strict=True)]
            lift_lo = 2 * initial[0] + sum(
                lo * max(0, end[0] - onset[1])
                for (lo, _), onset in zip(m, origins, strict=True)
            )
            lift_hi = 2 * initial[1] + sum(
                hi * max(0, end[1] - onset[0])
                for (_, hi), onset in zip(m, origins, strict=True)
            )
            if lift_hi >= 2 * guard[0]:
                raise ValueError(
                    "The measured upper shoulder edge could fail to cover the full finger height."
                )
            condition = [
                [end[0] - x_start[1], end[1] - x_start[0]],
                [floor(lift_lo - 2 * z[1]), ceil(lift_hi - 2 * z[0])],
            ]
            exact_end = min(stop[1], layout["states"][variant]["stroke"])
            direct = [
                exact_end - stop[0],
                top_twice(exact_end, layout["states"][variant]) - 2 * stop[2],
            ]
            if any(
                not lo <= v <= hi for v, (lo, hi) in zip(direct, condition, strict=True)
            ):
                raise ValueError(
                    "The captured wedge bounds exclude the checked stop geometry."
                )
            bound.append(condition)
        variants[variant] = {
            "guards": bound,
            "measured_slopes": [[str(v / 2) for v in pair] for pair in m],
            "onsets_mm": origins,
            "initial_top_mm": initial,
            "shot_marks": [{k: list(v) for k, v in frame.items()} for frame in raw],
        }
    return {
        "variants": variants,
        "premises": "Two wide square-on wedge profiles supply independent signed slope bounds. The installed follower marks fix onset and the finger's initial top. The probe faces and guide share the marked plane. A one-way monotone piecewise affine upper finger trace touches a keeper precisely if the height at the end of its overlap reaches the bottom and remains below the support rail.",
    }


def pack(value: list | int) -> str:
    if isinstance(value, int):
        return str(value)
    return "⟨" + ", ".join(pack(part) for part in value) + "⟩"


def verdict(world: str, letter: str, answer: str) -> str:
    prop = f"outcome {world} .{letter.lower()}"
    return f"({prop})" if letter in answer else f"(¬ {prop})"


def proofs(layout: Record, _labels: dict[str, str], obs: Record) -> list[str]:
    lines = ["open CompoundLift"]
    for name, state in layout["states"].items():
        prefix = PREFIX + "_" + name
        world = prefix + "_world"
        values = [
            *state["slopes"],
            *state["onsets"],
            state["initial"],
            state["stroke"],
            *state["stops"],
        ]
        lines.append(f"def {world} : World := {pack(values)}")
        answer = state["answer"]
        lines.append(
            theorem(
                prefix + "_gt",
                " ∧ ".join(verdict(world, letter, answer) for letter in LETTERS),
            )
        )
        for letter in LETTERS:
            k = "." + letter.lower()
            lines.append(
                theorem(
                    prefix + "_trajectory_" + letter.lower(),
                    f"outcome {world} {k} ↔ ∃ t : Int, (shoulder {world} {k}).beginX ≤ t ∧ t ≤ last {world} (shoulder {world} {k}) ∧ 2*(shoulder {world} {k}).underside ≤ twiceRise {world} t",
                    f"completeStroke {world} {k} (by decide) (by decide)",
                )
            )
        if name not in obs["variants"]:
            continue
        evidence = prefix + "_evidence"
        lines.append(
            f"def {evidence} : Evidence := {pack(obs['variants'][name]['guards'])}"
        )
        lines.append(theorem(prefix + "_compatible", f"Admits {evidence} {world}"))
        lines.append(
            theorem(
                prefix + "_inhabited",
                f"∃ w, Admits {evidence} w",
                f"⟨{world}, {prefix}_compatible⟩",
            )
        )
        methods = []
        for letter in LETTERS:
            method = option_name(prefix, letter)
            body = f"by\n  intro w h\n  simp [outcome, shoulder]\n  simp [Admits, AtStop, Reads, {evidence}] at h\n  omega"
            lines.append(
                theorem(
                    method,
                    f"∀ w, Admits {evidence} w → {verdict('w', letter, answer)}",
                    body,
                )
            )
            methods.append(f"{method} w h")
        lines.append(
            theorem(
                prefix + "_source",
                f"∀ w, Admits {evidence} w → "
                + " ∧ ".join(verdict("w", v, answer) for v in LETTERS),
                "fun w h => ⟨" + ", ".join(methods) + "⟩",
            )
        )
    return lines


RECIPE = Recipe(
    query=QUERY,
    prefix=PREFIX,
    source=source,
    proofs=proofs,
    check_geometry=check_geometry,
    lean_sources=Path(__file__).parents[1] / "lean",
    multiple_select=True,
)

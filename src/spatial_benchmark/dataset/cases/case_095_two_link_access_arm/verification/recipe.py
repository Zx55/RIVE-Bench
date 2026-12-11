"""Read all retained arm dimensions from native source and prove four verdicts."""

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

from spatial_benchmark.dataset.cases.case_095_two_link_access_arm.layout import (
    ARM_HALF,
    HUB_RADIUS,
    GRID_MM,
    QUERY,
    SOURCE,
    geometry,
)
from .certificate import Bounds, Range, exact, margins

PREFIX = "access_arm"
LETTERS = "ABCD"


def check_geometry(layout: Record, rendered: Record) -> list[str]:
    if layout != geometry() or layout != rendered["authored_layout"]:
        raise ValueError("Arm links and shelf must share one layout.")
    return [
        "Both rigid links have the same bearing-to-bearing length.",
        "The fixed axle and each socket define a unique pair of circle intersections unless they are out of reach.",
        "The elbow-side lip excludes the unstriped branch and the solid shelf intersects complete shaft segments, with a fixed corner extension for clearance, also enclosing the wider bearing hubs.",
    ]


def relative(frame: dict[str, Point], a: str, b: str) -> list[Range]:
    x, y = frame[a]
    ox, oy = frame[b]
    return [
        Range.from_numbers(*d)
        for d in displacement_bands((x - ox, oy - y), frame, 2 * GRID_MM)
    ]


def expanded(lo: list[Range], hi: list[Range]) -> Bounds:
    radius = exact(ARM_HALF)
    return lo[0] - radius, hi[0] + radius, lo[1] - radius, hi[1] + radius


def normalized(row: tuple[Range, Range, Range]) -> list[list[int]]:
    return [[floor(v.lo * 16), ceil(v.hi * 16)] for v in row]


def truth_scores(state: Record) -> list[list[int]]:
    x0, x1, y0, y1 = state["shelf"]
    bounds = expanded([exact(x0), exact(y0)], [exact(x1), exact(y1)])
    scores = []
    for tx, ty in state["sockets"]:
        limits = normalized(
            margins(
                exact(state["length"]),
                exact(state["minimum_y"]),
                (exact(tx), exact(ty)),
                bounds,
                HUB_RADIUS - ARM_HALF,
            )
        )
        if any(lo <= 0 <= hi for lo, hi in limits):
            raise ValueError(
                "The exact arm configurations need a strict separation from decision boundaries."
            )
        scores.append([(lo + hi) // 2 for lo, hi in limits])
    return scores


def source(root: Path, layout: Record, rendered: Record) -> Record:
    indexed = {(row["variant"], row["view"]): row for row in rendered["captures"]}
    variants = {}
    for name, images in original_images(root).items():
        if [image["view"] for image in images] != list(SOURCE):
            raise ValueError(
                "The arm evidence needs its four ordered physical surveys."
            )
        raw = []
        for image in images:
            row = indexed[name, image["view"]]
            path = root / image["path"]
            if sha(path.read_bytes()) != row["sha256"] or row["projection"] != "ORTHO":
                raise ValueError(
                    "Arm geometry must be measured on the frozen originals."
                )
            raw.append(find_centers(path, row["marks"], 17))
        bars, lip, sockets, shelf = raw
        lengths = [relative(bars, f"bar{i}1", f"bar{i}0")[0] for i in range(2)]
        length = Range(
            max(band.lo for band in lengths), min(band.hi for band in lengths)
        )
        side = relative(lip, "lip", "axle")[1]
        box = expanded(
            relative(shelf, "shelf_min", "axle"), relative(shelf, "shelf_max", "axle")
        )
        bounds = []
        for option in LETTERS:
            sx, sy = relative(sockets, option, "axle")
            bounds.append(
                normalized(margins(length, side, (sx, sy), box, HUB_RADIUS - ARM_HALF))
            )
        for scores, bands in zip(
            truth_scores(layout["states"][name]), bounds, strict=True
        ):
            if any(
                not lo <= score <= hi
                for score, (lo, hi) in zip(scores, bands, strict=True)
            ):
                raise ValueError(
                    "The exact elbow configuration lies outside its image-driven certificate."
                )
        variants[name] = {
            "bounds": bounds,
            "marks": [{k: list(v) for k, v in image.items()} for image in raw],
        }
    return {
        "variants": variants,
        "premises": "Circle intersections use outward rational square-root bounds to determine both possible elbows. A separating-axis test along both shelf axes and the normal to each straight shaft verifies full link clearance. The observations come from native marked RGB centers and conservatively enclose independent 1.25 px observations.",
    }


def pack(value: list | int) -> str:
    if isinstance(value, int):
        return str(value)
    return "⟨" + ", ".join(pack(v) for v in value) + "⟩"


def verdict(world: str, letter: str, answer: str) -> str:
    prop = f"outcome {world} .{letter.lower()}"
    return f"({prop})" if letter in answer else f"(¬ {prop})"


def answer_for(state: Record) -> str:
    return "".join(
        letter
        for letter, (reach, lo, hi) in zip(LETTERS, truth_scores(state), strict=True)
        if reach >= 0 and max(lo, hi) > 0
    )


def labels(world: Record) -> dict[str, str]:
    return {variant: answer_for(world[variant]) for variant in ("base", "twin")}


def proofs(layout: Record, _labels: dict[str, str], obs: Record) -> list[str]:
    lines = ["open AccessArm"]
    for name, state in layout["states"].items():
        prefix = f"{PREFIX}_{name}"
        world = f"{prefix}_world"
        model = truth_scores(state)
        answer = answer_for(state)
        lines.append(f"def {world} : World := {pack(model)}")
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
            f"def {evidence} : Evidence := {pack(obs['variants'][name]['bounds'])}"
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
            steps = f"by\n  intro w h\n  simp [outcome, AccessArm.Fits, option]\n  simp [Admits, Observe, AccessArm.Contains, {evidence}] at h\n  omega"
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
    lean_sources=Path(__file__).parents[1] / "lean",
    multiple_select=True,
    labels=labels,
)

"""Read the registered grip envelope and each transverse knot position."""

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

from spatial_benchmark.dataset.cases.archives.archived_case_045_offset_guide_tray.layout import (
    GRID_MM,
    QUERY,
    SOURCE,
    geometry,
)

PREFIX = "guide_tray"
LETTERS = "ABCD"


def check_geometry(layout: Record, rendered: Record) -> list[str]:
    if layout != geometry() or layout != rendered["authored_layout"]:
        raise ValueError("The keyed tray or marked knot positions changed.")
    return [
        "The registered solid grip translates with no turn.",
        "The four query positions are knot centers, so cord paths do not enter the test.",
        "The matching brass notch transfers the transverse grip offset.",
    ]


def difference(data: dict[str, Point], end: str, start: str) -> list[list[int]]:
    x, y = data[end]
    ox, oy = data[start]
    return displacement_bands((x - ox, oy - y), data, 2 * GRID_MM)


def add(a: list[int], b: list[int]) -> list[int]:
    return [a[0] + b[0], a[1] + b[1]]


def world_rects(world: Record) -> list[list[int]]:
    lo, hi, base, top = world["rect"]
    return [
        [lo + 100, hi + 100, base, top],
        *([x + 100, x + 100, z, z] for x, z in world["knots"]),
    ]


def source(root: Path, layout: Record, rendered: Record) -> Record:
    indexed = {(r["variant"], r["view"]): r for r in rendered["captures"]}
    variants = {}
    for name, images in original_images(root).items():
        if [image["view"] for image in images] != list(SOURCE):
            raise ValueError("The three source views must have their registered order.")
        raw = []
        for image in images:
            record = indexed[name, image["view"]]
            path = root / image["path"]
            if (
                sha(path.read_bytes()) != record["sha256"]
                or record["projection"] != "ORTHO"
            ):
                raise ValueError("A measurement lost the original view receipt.")
            raw.append(find_centers(path, record["marks"], 17))
        underside, profile, partition = raw
        shift = difference(underside, "datum", "key")[0]
        span = [
            add(shift, difference(profile, label, "datum")[0])
            for label in ("grip_lo", "grip_hi")
        ]
        span.extend(
            difference(profile, label, "base")[1] for label in ("grip_lo", "grip_hi")
        )
        bounds = [span]
        for letter in LETTERS:
            x, z = difference(partition, letter, "key")
            bounds.append([x, x, z, z])
        if any(
            not lo <= v <= hi
            for rect, limits in zip(
                world_rects(layout["states"][name]), bounds, strict=True
            )
            for v, (lo, hi) in zip(rect, limits, strict=True)
        ):
            raise ValueError(
                "The measured grip and marker envelopes exclude the authored world."
            )
        variants[name] = {
            "bounds": bounds,
            "rgb_marks": [
                {key: list(value) for key, value in view.items()} for view in raw
            ],
        }
    return {
        "variants": variants,
        "premises": "A level cross-section exposes the grip's real lower and upper corners and the same red registration mark. The brass mounting pair fixes the transverse origin. Scoped RGB centroids and two visible equal-length scale arms give whole swept-envelope bounds at 1.25 px per mark.",
    }


def pack(value: list | int) -> str:
    if isinstance(value, int):
        return str(value)
    return "⟨" + ", ".join(pack(part) for part in value) + "⟩"


def voted(word: str, letter: str, answer: str) -> str:
    prop = f"outcome {word} .{letter.lower()}"
    return f"({prop})" if letter in answer else f"(¬ {prop})"


def proofs(layout: Record, _labels: dict[str, str], observation: Record) -> list[str]:
    result = ["open GuideTray"]
    for mode, truth in layout["states"].items():
        prefix = PREFIX + "_" + mode
        world = prefix + "_world"
        definition = f"def {world} : World := {pack(world_rects(truth))}"
        result.append(definition)
        answer = truth["answer"]
        result.append(
            theorem(
                prefix + "_gt",
                " ∧ ".join(voted(world, letter, answer) for letter in LETTERS),
            )
        )
        if mode not in observation["variants"]:
            continue
        evidence = prefix + "_evidence"
        result.append(
            f"def {evidence} : Evidence := {pack(observation['variants'][mode]['bounds'])}"
        )
        result.append(theorem(prefix + "_compatible", f"Admits {evidence} {world}"))
        result.append(
            theorem(
                prefix + "_inhabited",
                f"∃ w, Admits {evidence} w",
                f"⟨{world}, {prefix}_compatible⟩",
            )
        )
        options = []
        for letter in LETTERS:
            name = option_name(prefix, letter)
            result.append(
                theorem(
                    name,
                    f"∀ w, Admits {evidence} w → {voted('w', letter, answer)}",
                    f"by\n  intro w h\n  simp [outcome, patch, KnotCovered]\n  simp [Admits, Observe, GuideTray.Contains, {evidence}] at h\n  omega",
                )
            )
            options.append(f"{name} w h")
        result.append(
            theorem(
                prefix + "_source",
                f"∀ w, Admits {evidence} w → "
                + " ∧ ".join(voted("w", v, answer) for v in LETTERS),
                "fun w h => ⟨" + ", ".join(options) + "⟩",
            )
        )
    return result


RECIPE = Recipe(
    query=QUERY,
    prefix=PREFIX,
    source=source,
    proofs=proofs,
    check_geometry=check_geometry,
    lean_sources=Path(__file__).parents[1] / "lean",
    multiple_select=True,
)

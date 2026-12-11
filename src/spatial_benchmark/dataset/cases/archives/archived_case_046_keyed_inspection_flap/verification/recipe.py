"""Read the keyed flap frame and check full patch containment."""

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

from spatial_benchmark.dataset.cases.archives.archived_case_046_keyed_inspection_flap.layout import (
    GRID_MM,
    PINS,
    QUERY,
    SOURCE,
    geometry,
)

PREFIX = "keyed_flap"
LETTERS = "ABCD"


def check_geometry(layout: Record, rendered: Record) -> list[str]:
    if layout != geometry() or layout != rendered["authored_layout"]:
        raise ValueError("The two keyed mounts or the full patch footprints changed.")
    return [
        "The face remains up and the two unlike key shapes leave a unique signed rigid registration.",
        "The four solid edges enclose one open rectangular window and the patch boundaries are fully exposed.",
    ]


def signed_direction(data: dict[str, Point]) -> int:
    square, round_key = (data[key] for key in ("square", "round"))
    direction = round_key[0] - square[0]
    if abs(direction) < 400 or abs(round_key[1] - square[1]) > 2.5:
        raise ValueError("The paired hinge keys are misregistered.")
    return 1 if direction > 0 else -1


def coordinates(data: dict[str, Point], key: str) -> list[list[int]]:
    square, round_key = (data[label] for label in ("square", "round"))
    ox, oy = ((a + b) / 2 for a, b in zip(square, round_key, strict=True))
    near, far = (data[key + suffix] for suffix in ("lo", "hi"))
    lower = displacement_bands((near[0] - ox, oy - near[1]), data, 2 * GRID_MM)
    upper = displacement_bands((far[0] - ox, oy - far[1]), data, 2 * GRID_MM)
    return [lower[0], upper[0], lower[1], upper[1]]


def mounted(window: list[list[int]], turned: bool) -> list[list[int]]:
    if not turned:
        return window
    return [[-hi, -lo] for lo, hi in (window[1], window[0], window[3], window[2])]


def world_rects(world: Record) -> list[list[int]]:
    sign = -1 if world["turn"] else 1
    x, y = (sum(pair) // 2 for pair in zip(*PINS, strict=True))
    base = (sign * x, sign * x, sign * y, sign * y)
    rects = [world["frame_window"], *world["patches"]]
    return [
        [value - offset for value, offset in zip(rect, base, strict=True)]
        for rect in rects
    ]


def source(root: Path, layout: Record, rendered: Record) -> Record:
    indexed = {(r["variant"], r["view"]): r for r in rendered["captures"]}
    variants = {}
    for variant, images in original_images(root).items():
        if [image["view"] for image in images] != list(SOURCE):
            raise ValueError("Use the loose flap and installed frame in order.")
        raw = []
        for image in images:
            r = indexed[variant, image["view"]]
            path = root / image["path"]
            if sha(path.read_bytes()) != r["sha256"] or r["projection"] != "ORTHO":
                raise ValueError("A marked original differs from its capture.")
            raw.append(find_centers(path, r["marks"], 17))
        flap, workbench = raw
        turn = signed_direction(flap) != signed_direction(workbench)
        bounds = [
            mounted(coordinates(flap, "window"), turn),
            *(coordinates(workbench, letter) for letter in LETTERS),
        ]
        actual = layout["states"][variant]
        if turn != actual["turn"] or any(
            not lo <= v <= hi
            for values, rows in zip(world_rects(actual), bounds, strict=True)
            for v, (lo, hi) in zip(values, rows, strict=True)
        ):
            raise ValueError(
                "The source bands do not contain the mounted window and patch geometry."
            )
        variants[variant] = {
            "bounds": bounds,
            "turn": turn,
            "rgb_marks": [
                {key: list(value) for key, value in row.items()} for row in raw
            ],
        }

    return {
        "variants": variants,
        "premises": "The round and square hinge ends are distinct. The marked face stays upward, so the reversed axis entails a 180-degree plan rotation. Corner indices on the window and patches follow whole rectangular footprints. RGB marks carry a 1.25 px independent error and metric bounds rest on the two visible equal-length datum arms.",
    }


def pack(value: list | int) -> str:
    if isinstance(value, int):
        return str(value)
    return "⟨" + ", ".join(pack(part) for part in value) + "⟩"


def voted(word: str, letter: str, answer: str) -> str:
    prop = f"outcome {word} .{letter.lower()}"
    return f"({prop})" if letter in answer else f"(¬ {prop})"


def proofs(layout: Record, _labels: dict[str, str], observation: Record) -> list[str]:
    result = ["open InspectionFlap"]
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
                    f"by\n  intro w h\n  simp [outcome, patch, WholeUnder]\n  simp [Admits, Observe, InspectionFlap.Contains, {evidence}] at h\n  omega",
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
)

"""Read independent plan and elevation witnesses before checking the swept shoe."""

from math import atan2, hypot, pi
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

from spatial_benchmark.dataset.cases.case_091_crescent_wand.layout import (
    GRID_MM,
    QUERY,
    SOURCE,
    SUM_RADII_MM,
    geometry,
)

PREFIX = "crescent_wand"
LETTERS = "ABCD"


def check_geometry(layout: Record, rendered: Record) -> list[str]:
    if layout != geometry() or layout != rendered["authored_layout"]:
        raise ValueError("The Blender wand differs from the checked world.")
    for name, world in layout["states"].items():
        radius, short = world["radius"], world["short"]
        for letter, (x, y, height) in zip(LETTERS, world["posts"], strict=True):
            angle = atan2(y, x)
            limit = pi / (4 if short else 2)
            if 0 <= angle <= limit:
                distance = abs(hypot(x, y) - radius)
            else:
                hit_angle = min(max(angle, 0), limit)
                from math import cos, sin

                distance = hypot(
                    x - radius * cos(hit_angle), y - radius * sin(hit_angle)
                )
            actual = distance <= SUM_RADII_MM and height >= world["shoe_bottom"]
            if actual != (letter in world["answer"]):
                raise ValueError(
                    f"The continuous endpoint/arc check disagrees on {name} {letter}."
                )
    return [
        "An included direction realizes the radial separation, with broad angular clearance from both ends.",
        "Outside the shorter private guide arc, the nearest permissible endpoint rejects B.",
        "All heads are placed below the shoe upper face. A reachable cap top intersects the bottom face.",
    ]


def delta(raw: dict[str, Point], end: str, start: str) -> list[list[int]]:
    x, y = raw[end]
    ox, oy = raw[start]
    return displacement_bands((x - ox, oy - y), raw, 2 * GRID_MM)


def source(root: Path, layout: Record, rendered: Record) -> Record:
    indexed = {(r["variant"], r["view"]): r for r in rendered["captures"]}
    reads = {}
    for variant, images in original_images(root).items():
        if [row["view"] for row in images] != list(SOURCE):
            raise ValueError("The four registered source roles must remain in order.")
        raw = []
        for item in images:
            row = indexed[variant, item["view"]]
            path = root / item["path"]
            if sha(path.read_bytes()) != row["sha256"] or row["projection"] != "ORTHO":
                raise ValueError(
                    "A source view differs from its Blender camera receipt."
                )
            raw.append(find_centers(path, row["marks"], 17))

        underside, arc, side, plan = raw
        radius, offset = delta(underside, "shoe", "bearing")
        start, stop = delta(arc, "start", "pivot"), delta(arc, "stop", "pivot")
        if (
            radius[0] < 200
            or max(abs(v) for v in offset) > 8
            or start[0][0] < 100
            or max(abs(v) for v in start[1]) > 8
            or stop[1][0] < 100
            or max(abs(v) for v in stop[0]) > 8
        ):
            raise ValueError(
                "The keyed underside and confined quarter turn do not agree."
            )
        shape = []
        world = layout["states"][variant]
        for i, letter in enumerate(LETTERS):
            x, y = delta(plan, letter, "pivot")
            if min(x[0], y[0]) <= SUM_RADII_MM:
                raise ValueError(
                    "A post center approaches the end-stop uncertainty guard."
                )
            distance = [x[0] ** 2 + y[0] ** 2, x[1] ** 2 + y[1] ** 2]
            head_type = "low" if letter == "C" else "high"
            height = delta(side, head_type, "shoe_low")[1]
            shape.append([x, y, distance, height])
            px, py, z = world["posts"][i]
            if not (
                x[0] <= px <= x[1]
                and y[0] <= py <= y[1]
                and height[0] <= z - world["shoe_bottom"] <= height[1]
            ):
                raise ValueError(
                    f"Plan or profile observation for {letter} excludes the authored post."
                )

        if not radius[0] <= world["radius"] <= radius[1] or world["short"]:
            raise ValueError(
                "The photographed reach or stop range excludes its checked world."
            )
        lower = [(v - SUM_RADII_MM) ** 2 for v in radius]
        upper = [(v + SUM_RADII_MM) ** 2 for v in radius]
        reads[variant] = {
            "bands": [lower, upper, *shape],
            "centers": [
                {key: list(value) for key, value in row.items()} for row in raw
            ],
        }
    return {
        "variants": reads,
        "premises": "RGB centroids on the exposed metal collar, physical start and stop, side gauge marks and the four post heads are measured using two equal-scale arms. The radial disk sum is 34 mm. The signed elevation comparison binds cap colors to observed head families; registered centers of eligible contacts are well inside both angular stops.",
    }


def packed(value: list | bool | int) -> str:
    if isinstance(value, bool):
        return str(value).lower()
    if isinstance(value, int):
        return str(value)
    return "⟨" + ", ".join(packed(v) for v in value) + "⟩"


def verdict(world: str, letter: str, answer: str) -> str:
    prop = f"outcome {world} .{letter.lower()}"
    return f"({prop})" if letter in answer else f"(¬ {prop})"


def proofs(layout: Record, _answers: dict[str, str], evidence: Record) -> list[str]:
    lines = ["open CrescentWand"]
    for variant, world in layout["states"].items():
        stem = PREFIX + "_" + variant
        name = stem + "_world"
        answer = world["answer"]
        value = [world["radius"], world["shoe_bottom"], world["short"], *world["posts"]]
        lines.append(f"def {name} : World := {packed(value)}")
        lines.append(
            theorem(
                stem + "_gt",
                " ∧ ".join(verdict(name, letter, answer) for letter in LETTERS),
            )
        )
        if variant not in evidence["variants"]:
            continue
        seen = stem + "_evidence"
        lines.append(
            f"def {seen} : Evidence := {packed(evidence['variants'][variant]['bands'])}"
        )
        lines.append(theorem(stem + "_compatible", f"Admits {seen} {name}"))
        lines.append(
            theorem(
                stem + "_inhabited",
                f"∃ w, Admits {seen} w",
                f"⟨{name}, {stem}_compatible⟩",
            )
        )
        results = []
        for letter in LETTERS:
            tag = option_name(stem, letter)
            steps = (
                "by\n  intro w h\n"
                "  have q := quarterGuide h\n"
                "  simp [outcome, post, guardedSector, q]\n"
                f"  simp [Admits, AtMeasured, InBand, {seen}] at h\n"
                "  omega"
            )
            lines.append(
                theorem(
                    tag, f"∀ w, Admits {seen} w → {verdict('w', letter, answer)}", steps
                )
            )
            results.append(f"{tag} w h")
        lines.append(
            theorem(
                stem + "_source",
                f"∀ w, Admits {seen} w → "
                + " ∧ ".join(verdict("w", letter, answer) for letter in LETTERS),
                "fun w h => ⟨" + ", ".join(results) + "⟩",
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

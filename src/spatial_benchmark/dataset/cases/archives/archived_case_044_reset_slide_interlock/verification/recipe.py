"""Recover the cam alignment, installed topology, and full claw clearances."""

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

from spatial_benchmark.dataset.cases.archives.archived_case_044_reset_slide_interlock.layout import (
    GRID_MM,
    QUERY,
    SOURCE,
    geometry,
)
from ..render import RUST, TEAL

PREFIX = "reset_slide"
LETTERS = "ABCD"


def check_geometry(layout: Record, rendered: Record) -> list[str]:
    if layout != geometry() or rendered["authored_layout"] != layout:
        raise ValueError("The claw and selector geometries disagree.")
    return [
        "The reset cam engages exactly one follower at full stroke.",
        "The installed selector drives one rail and keeps the other stationary.",
        "Both solid claw pads must miss their tab for unobstructed straight extraction.",
    ]


def difference(frame: dict[str, Point], end: str, origin: str) -> list[list[int]]:
    x, y = frame[end]
    ox, oy = frame[origin]
    return displacement_bands((x - ox, oy - y), frame, 2 * GRID_MM)


def source(root: Path, layout: Record, rendered: Record) -> Record:
    indexed = {
        (record["variant"], record["view"]): record for record in rendered["captures"]
    }
    results = {}
    for name, images in original_images(root).items():
        if [image["view"] for image in images] != list(SOURCE):
            raise ValueError(
                "The installed cam, rocker, travel and flange views must retain their order."
            )
        raw = []
        marks = []
        for image in images:
            row = indexed[name, image["view"]]
            path = root / image["path"]
            if sha(path.read_bytes()) != row["sha256"] or row["projection"] != "ORTHO":
                raise ValueError("Reset geometry must reference the frozen RGB views.")
            raw.append(find_centers(path, row["marks"], 17))
            marks.append(row["marks"])
        cam, rocker, stop, seats = raw
        candidates = [
            row
            for row in ("upper", "lower")
            if (band := difference(cam, "cam", row)[1])[0] <= 0 <= band[1]
        ]
        polarity = difference(rocker, "tip", "pivot")[0]
        if len(candidates) != 1 or polarity[0] <= 0 <= polarity[1]:
            raise ValueError(
                "The driven follower and rocker installation must be unique."
            )
        high = candidates[0] == "upper"
        reversed_link = polarity[1] < 0
        selected_upper = high != reversed_link
        travel = {
            row: difference(stop, row + "_stop", row + "_start")[0]
            for row in ("upper", "lower")
        }
        state = layout["states"][name]
        if high != state["high"] or reversed_link != state["reversed"]:
            raise ValueError(
                "The measured selector disagrees with the exact installation."
            )
        bands = []
        for letter, exact in zip(LETTERS, state["covers"], strict=True):
            tabs = []
            for j, (expected_upper, value) in enumerate(exact):
                claw, tab = f"claw{letter}{j}", f"tab{letter}{j}"
                color = tuple(marks[3][claw]["rgb"])
                if (
                    color not in (TEAL, RUST)
                    or (upper := color == TEAL) != expected_upper
                ):
                    raise ValueError(
                        "The real claw paint must identify its attached rail."
                    )
                placed = difference(seats, claw, tab)[0]
                moved = (
                    travel["upper" if upper else "lower"]
                    if selected_upper == upper
                    else [0, 0]
                )
                band = [a + b for a, b in zip(placed, moved, strict=True)]
                exact_offset = value + (
                    state["upper_throw" if upper else "lower_throw"]
                    if selected_upper == upper
                    else 0
                )
                if not band[0] <= exact_offset <= band[1]:
                    raise ValueError(
                        "Claw observation does not admit the exact candidate."
                    )
                tabs.append(band)
            bands.append(tabs)
        results[name] = {
            "claw_bands": bands,
            "selected_upper": selected_upper,
            "travel_mm": travel,
            "marks": [{k: list(v) for k, v in frame.items()} for frame in raw],
        }
    return {
        "variants": results,
        "premises": "The visible keyed guide connectivity gives the installed selector polarity. Follower, stop, flange and claw centers are measured from frozen RGB with independent 1.25 px errors. The matching colors identify which two rigidly guided bars move each claw. Contact is inclusive at combined half-span 31 mm.",
    }


def pack(value: bool | int | list) -> str:
    if isinstance(value, bool):
        return str(value).lower()
    if isinstance(value, int):
        return str(value)
    return "⟨" + ", ".join(pack(part) for part in value) + "⟩"


def verdict(world: str, letter: str, answer: str) -> str:
    prop = f"outcome {world} .{letter.lower()}"
    return f"({prop})" if letter in answer else f"(¬ {prop})"


def proofs(layout: Record, _labels: dict[str, str], obs: Record) -> list[str]:
    lines = ["open ResetSlide"]
    for name, state in layout["states"].items():
        prefix = f"{PREFIX}_{name}"
        world = f"{prefix}_world"
        values = [
            state["high"],
            state["reversed"],
            state["upper_throw"],
            state["lower_throw"],
            *state["covers"],
        ]
        lines.append(f"def {world} : World := {pack(values)}")
        answer = state["answer"]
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
            f"def {evidence} : Evidence := {pack(obs['variants'][name]['claw_bands'])}"
        )
        lines.append(theorem(prefix + "_compatible", f"Admits {evidence} {world}"))
        lines.append(
            theorem(
                prefix + "_inhabited",
                f"∃ w, Admits {evidence} w",
                f"⟨{world}, {prefix}_compatible⟩",
            )
        )
        proofs_for_options = []
        for letter in LETTERS:
            option = option_name(prefix, letter)
            steps = f"by\n  intro w h\n  simp [outcome, Clear]\n  simp [Admits, Observe, ResetSlide.Contains, {evidence}] at h\n  omega"
            lines.append(
                theorem(
                    option,
                    f"∀ w, Admits {evidence} w → {verdict('w', letter, answer)}",
                    steps,
                )
            )
            proofs_for_options.append(f"{option} w h")
        joined = " ∧ ".join(verdict("w", letter, answer) for letter in LETTERS)
        lines.append(
            theorem(
                prefix + "_source",
                f"∀ w, Admits {evidence} w → {joined}",
                "fun w h => ⟨" + ", ".join(proofs_for_options) + "⟩",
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

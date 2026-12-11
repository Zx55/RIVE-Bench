"""Bind photographed index frames and prove each filled-slot projection."""

from math import ceil, floor
from pathlib import Path

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_chart import find_centers, metric_points
from spatial_benchmark.dataset.packets.originals import original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe

from spatial_benchmark.dataset.cases.case_090_indexing_shuttle.layout import (
    GRID_MM,
    QUERY,
    SOURCE,
    arrive,
    geometry,
)

PREFIX = "indexed_shuttle"
LETTERS = "ABCD"


def check_geometry(layout: Record, rendered: Record) -> list[str]:
    if layout != geometry() or layout != rendered["authored_layout"]:
        raise ValueError("The evaluated fixture uses a different component layout.")
    indexed = {(row["variant"], row["view"]): row for row in rendered["captures"]}
    for variant in ("base", "twin"):
        for role in SOURCE:
            if indexed[variant, role]["projection"] != "ORTHO":
                raise ValueError(
                    "A signed quarter turn needs an orthographic station view."
                )
    return [
        "Both station tables are shown in a common signed orthographic plan frame.",
        "The bridge pins have radius 9 mm and each square machined through-hole has half-width 44 mm.",
        "The intersecting orientation-preserving guides connect two distinct pivot tables.",
    ]


def sign(points: dict[str, tuple[float, float]]) -> bool:
    px, py = points["pivot"]
    sx, sy = points["start"]
    tx, ty = points["stop"]
    first, last = (sx - px, py - sy), (tx - px, py - ty)

    def east(p: tuple[float, float]) -> bool:
        return p[0] > 32 and abs(p[1]) < 3

    def north(p: tuple[float, float]) -> bool:
        return p[1] > 32 and abs(p[0]) < 3

    def south(p: tuple[float, float]) -> bool:
        return p[1] < -32 and abs(p[0]) < 3

    if east(first) and north(last):
        return True
    if east(first) and south(last) or north(first) and east(last):
        return False
    raise ValueError("The captured start and stop are not registered quarter turns.")


def metric_displacement(
    pixels: tuple[float, float], anchors: dict[str, tuple[float, float]], terms: int
) -> list[list[int]]:
    origin, east, north = (anchors[name] for name in ("origin", "east", "north"))
    span = (east[0] - origin[0] + origin[1] - north[1]) / 2
    mark_error = 1.25
    result = []
    for coordinate in pixels:
        options = [
            2
            * GRID_MM
            * (coordinate + sign * terms * mark_error)
            / (span + stretch * 2 * mark_error)
            for sign in (-1, 1)
            for stretch in (-1, 1)
        ]
        result.append([floor(min(options)), ceil(max(options))])
    return result


def interstage(
    transfer: dict, bridge: dict
) -> tuple[list[list[int]], list[list[list[int]]]]:
    sx, sy = transfer["slide_start"]
    tx, ty = transfer["slide_end"]
    px, py = transfer["pivot"]
    if any(
        max(abs(a - b) for a, b in zip(transfer[key], bridge[key], strict=True)) > 2.5
        for key in ("origin", "east", "north")
    ):
        raise ValueError("The bridge is outside the indexed test table frame.")

    # The output turn is clockwise in the signed plan. The shared origin
    # cancels before the pixel-to-metric conversion.
    dock = metric_displacement((px - ty + py - sx, -py + px - tx + sy), transfer, 4)
    tips = [
        metric_displacement(
            (bridge[letter][0] - sx, sy - bridge[letter][1]), transfer, 4
        )
        for letter in LETTERS
    ]
    return dock, tips


def source(root: Path, layout: Record, rendered: Record) -> Record:
    indexed = {(r["variant"], r["view"]): r for r in rendered["captures"]}
    frames = {}
    for variant, inputs in original_images(root).items():
        if [row["view"] for row in inputs] != list(SOURCE):
            raise ValueError(
                "The geometric proof needs its four original views in order."
            )
        observations = []
        raw = []
        for row in inputs:
            path = root / row["path"]
            receipt = indexed[variant, row["view"]]
            if sha(path.read_bytes()) != receipt["sha256"]:
                raise ValueError("The marked RGB is not the captured source.")
            centers = find_centers(
                path, receipt["marks"], 52 if row["view"] == 1 else 18
            )
            observations.append(metric_points(centers, 2))
            raw.append(centers)

        if sign(raw[2]):
            raise ValueError("The second table is not at its clockwise guide.")
        dock, tips = interstage(raw[2], raw[3])
        lx, ly = raw[0]["load_key"]
        holes = [
            metric_displacement((x - lx, ly - y), raw[0], 2)
            for x, y in (raw[0][f"hole{i}"] for i in range(4))
        ]
        bounds = holes + [dock, sign(raw[1]), False] + tips
        world = layout["states"][variant]
        declared = values(world)
        zero_moved = arrive(
            (0, 0), tuple(world["slide"]), tuple(world["pivot"]), world["loading_ccw"]
        )
        declared[4:6] = [[v * GRID_MM for v in zero_moved]]
        for exact, interval in zip(declared, bounds, strict=True):
            if isinstance(exact, bool):
                agrees = exact == interval
            else:
                agrees = all(
                    a <= value <= b
                    for value, (a, b) in zip(exact, interval, strict=True)
                )
            if not agrees:
                raise ValueError(
                    f"Observed interval {interval} misses geometry {exact}."
                )

        frames[variant] = {"bounds_mm": bounds, "per_view": observations}

    return {
        "variants": frames,
        "premises": "The two tagged stops delimit one quarter turn on each table. Three fixed studs register each capture, and the same fixed three studs register transfer and tester bridge. The camera direction preserves chirality. The chart grants 1.25 pixels to every observed centroid and rounds metric endpoints outward.",
    }


def values(state: Record) -> list:
    raw = (
        state["holes"]
        + [state["slide"], state["pivot"], state["loading_ccw"], state["output_ccw"]]
        + state["tips"]
    )
    return [
        value if isinstance(value, bool) else [val * GRID_MM for val in value]
        for value in raw
    ]


def lean(value: list | int | bool) -> str:
    if isinstance(value, bool):
        return str(value).lower()
    if isinstance(value, int):
        return str(value)
    return "⟨" + ", ".join(lean(part) for part in value) + "⟩"


def verdict(world: str, letter: str, answer: str) -> str:
    proposition = f"outcome {world} .{letter.lower()}"
    return f"({proposition})" if letter in answer else f"(¬ {proposition})"


def proofs(layout: Record, _answers: dict[str, str], read: Record) -> list[str]:
    lines = ["open IndexedShuttle"]
    for variant, state in layout["states"].items():
        prefix = f"{PREFIX}_{variant}"
        world = prefix + "_world"
        answer = state["answer"]
        lines.append(f"def {world} : World := {lean(values(state))}")
        lines.append(
            theorem(
                prefix + "_gt",
                " ∧ ".join(verdict(world, letter, answer) for letter in LETTERS),
            )
        )
        if variant not in read["variants"]:
            continue

        evidence = prefix + "_evidence"
        lines.append(
            f"def {evidence} : Evidence := {lean(read['variants'][variant]['bounds_mm'])}"
        )
        lines.append(theorem(prefix + "_compatible", f"Admits {evidence} {world}"))
        lines.append(
            theorem(
                prefix + "_inhabited",
                f"∃ w, Admits {evidence} w",
                f"⟨{world}, {prefix}_compatible⟩",
            )
        )
        checked = []
        for letter in LETTERS:
            name = option_name(prefix, letter)
            body = (
                f"by\n  intro w seen\n"
                f"  have l := (startingSide seen).symm\n"
                f"  have r := (destinationSide seen).symm\n"
                f"  simp only [{evidence}] at l r\n"
                f"  simp [outcome, arrival, Enters, tip, add, diff, rot, l, r]\n"
                f"  simp [Admits, Observe, Inside, {evidence}] at seen\n"
                f"  omega"
            )
            lines.append(
                theorem(
                    name,
                    f"∀ w, Admits {evidence} w → {verdict('w', letter, answer)}",
                    body,
                )
            )
            checked.append(f"{name} w h")
        combined = " ∧ ".join(verdict("w", letter, answer) for letter in LETTERS)
        lines.append(
            theorem(
                prefix + "_source",
                f"∀ w, Admits {evidence} w → {combined}",
                "fun w h => ⟨" + ", ".join(checked) + "⟩",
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

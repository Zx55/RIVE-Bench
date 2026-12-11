"""Independently measure the home spot, signed detents and both guard spans."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.verification.evidence.optical.bounds import (
    Band,
    greatest,
    least,
)
from spatial_benchmark.verification.evidence.optical.certificates import (
    check_layout,
    finite_verdict_lines,
    labels,
    theorem,
    with_bounds,
)
from spatial_benchmark.verification.evidence.optical.pixels import (
    axis_at,
    center,
    hue,
    rgb,
)
from spatial_benchmark.verification.recipe import Recipe
from spatial_benchmark.dataset.cases.case_084_rotary_mirror_guards.layout import QUERY

PREFIX = "rotary_guard"
PAD = 2
UNITS = 1000


def clearance(slope: Band, station: int, guard: list[Band]) -> Band:
    # Include both faces of the 0.14 m thick guard, round outward in grid units.
    fore = Band.around(station * UNITS - 135) / Band.around(UNITS) * slope
    aft = Band.around(station * UNITS + 135) / Band.around(UNITS) * slope
    return greatest(
        *[
            least(fore - lo, hi - fore, aft - lo, hi - aft)
            for lo, hi in zip(guard[::2], guard[1::2], strict=True)
        ]
    )


def source(root: Path, layout: Record, world: Record) -> Record:
    matches = {cap["sha256"]: cap["findings"] for cap in world["captures"]}

    def read(
        path: Path, photos: list[Record], scene: Record
    ) -> tuple[Record, dict[str, Band]]:
        positions = {}
        for item in photos:
            role = item["view"]
            found = matches[item["sha256"]]
            mat = rgb(path / item["path"])
            hints = found["marks_px"]
            names = {"lo": "blue", "hi": "amber"}
            if role == 1:
                names |= {"pivot": "amber", "spot": "rust"}
            elif role == 2:
                names |= {
                    "pivot": "amber",
                    "A": "rust",
                    "B": "teal",
                    "C": "purple",
                    "D": "blue",
                }
            else:
                names |= {
                    str(index): "teal" if role == 3 else "rust" for index in range(4)
                }
            positions[role] = {
                key: center(mat, hints[key], (22, 22), hue(color))
                for key, color in names.items()
            }

        def value(role: int, key: str, axis: int, low: int, high: int) -> Band:
            estimates = positions[role]
            return axis_at(
                estimates[key][axis],
                estimates["lo"][axis],
                estimates["hi"][axis],
                low,
                high,
                PAD,
            )

        def vector(role: int, key: str) -> Band:
            p = positions[role]
            # Pixel displacement in these square-on plan photographs shares
            # one scale. The overhead y-axis is inverted in the PNG.
            numerator = Band.around(p["pivot"][1] - p[key][1], 2 * PAD)
            denominator = Band.around(p[key][0] - p["pivot"][0], 2 * PAD)
            return numerator / denominator

        baseline = vector(1, "spot")
        turns = {key: vector(2, key) for key in "ABCD"}
        guards = [[value(role, str(n), 0, -6, 6) for n in range(4)] for role in (3, 4)]
        results = {}
        for key, delta in turns.items():
            doubled = Band.around(2) * delta / (Band.around(1) - delta.square())
            slope = (baseline + doubled) / (Band.around(1) - baseline * doubled)
            results[key] = least(
                clearance(slope, 4, guards[0]), clearance(slope, 8, guards[1])
            )
        return {
            "pixel_allowance": PAD,
            "home_slope": baseline.values(),
            "index_slopes": {k: t.values() for k, t in turns.items()},
            "guard_opening_edges": [[b.values() for b in group] for group in guards],
            "points_px": {
                str(role): {k: [float(x), float(y)] for k, (x, y) in p.items()}
                for role, p in positions.items()
            },
        }, results

    return with_bounds(root, layout, world, read, UNITS)


def world_term(world: Record) -> str:
    stops = ", ".join(str(round(n * UNITS)) for n in world["stops"])
    ports = [
        "["
        + ", ".join(f"({round(a * UNITS)}, {round(b * UNITS)})" for a, b in face)
        + "]"
        for face in world["guards"]
    ]
    return f"⟨{round(world['baseline'] * UNITS)}, [{stops}], {ports[0]}, {ports[1]}⟩"


def proofs(layout: Record, answers: dict[str, str], evidence: Record) -> list[str]:
    terms = ["open RotaryGuards"]
    for variant, world in layout["worlds"].items():
        terms.append(f"def {PREFIX}_{variant}_world : TestBench := {world_term(world)}")
        if variant != "base":
            terms.append(
                theorem(
                    f"{PREFIX}_control_{variant}",
                    f"decisionSet {PREFIX}_base_world ≠ decisionSet {PREFIX}_{variant}_world",
                )
            )
    return terms + finite_verdict_lines(PREFIX, "margin", answers, evidence)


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

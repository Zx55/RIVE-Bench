"""Compare angular separations from a registered depth and endpoint survey."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.verification.evidence.optical.bounds import (
    Band,
    absolute,
    ranks,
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
from spatial_benchmark.dataset.cases.case_087_anamorphic_facade.layout import QUERY

PREFIX = "facade_seam"
UNIT = 1000


def source(root: Path, layout: Record, world: Record) -> Record:
    matches = {c["sha256"]: c["findings"]["marks_px"] for c in world["captures"]}

    def read(
        path: Path, photos: list[Record], scene: Record
    ) -> tuple[Record, dict[str, Band]]:
        points = {}
        for item in photos:
            role = item["view"]
            rgb_data = rgb(path / item["path"])
            marks = matches[item["sha256"]]
            names = {"a": "blue", "b": "amber"}
            names |= (
                {"near": "teal", "far": "rust"}
                if role == 1
                else {"end": "rust"}
                if role in (2, 3)
                else dict(zip("ABCD", ("teal", "rust", "purple", "amber"), strict=True))
            )
            points[role] = {
                key: center(rgb_data, marks[key], (22, 22), hue(c))
                for key, c in names.items()
            }

        def axis(role: int, key: str, col: int, a: int, b: int) -> Band:
            p = points[role]
            return axis_at(p[key][col], p["a"][col], p["b"][col], a, b, 2)

        depths = [axis(1, key, 0, 0, 6) for key in ("near", "far")]
        ends = [axis(role, "end", 0, -3, 4) for role in (2, 3)]
        eyes = {key: axis(4, key, 1, -2, 3) for key in "ABCD"}
        costs = {}
        for key, eye in eyes.items():
            a, b = (
                (point - eye) / depth for point, depth in zip(ends, depths, strict=True)
            )
            costs[key] = absolute(a - b) / (Band.around(1) + a * b)
        observations = {
            "depths": [b.values() for b in depths],
            "ends": [b.values() for b in ends],
            "eyes": {k: v.values() for k, v in eyes.items()},
            "tangent_gaps": {k: v.values() for k, v in costs.items()},
            "pixel_allowance": 2,
        }
        return observations, ranks(costs)

    return with_bounds(root, layout, world, read, UNIT)


def world_term(w: Record) -> str:
    a, b = [round(x * UNIT) for x in w["depths"]]
    y, z = [round(x * UNIT) for x in w["ends"]]
    eyes = ", ".join(str(round(x * UNIT)) for x in w["eyes"])
    return f"⟨{a}, {b}, {y}, {z}, [{eyes}]⟩"


def proofs(layout: Record, answers: dict[str, str], evidence: Record) -> list[str]:
    lines = ["open StripeSeam"]
    for name, w in layout["worlds"].items():
        term = f"{PREFIX}_{name}_world"
        lines.append(f"def {term} : Layout := {world_term(w)}")
        if name != "base":
            lines.append(
                theorem(
                    f"{PREFIX}_{name}_alternate",
                    f"decisionSet {PREFIX}_base_world ≠ decisionSet {term}",
                )
            )
    return lines + finite_verdict_lines(PREFIX, "margin", answers, evidence)


RECIPE = Recipe(
    QUERY,
    PREFIX,
    source,
    proofs,
    check_layout,
    labels,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
)

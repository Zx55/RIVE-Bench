"""Bind the two actual ends of the slit and extrapolate to the far socket rail."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.verification.evidence.optical.bounds import (
    Band,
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
from spatial_benchmark.verification.evidence.optical.bounds import (
    absolute,
    ranks,
)
from spatial_benchmark.verification.recipe import Recipe
from spatial_benchmark.dataset.cases.archives.archived_case_043_inspection_guide_line.layout import (
    QUERY,
)

PREFIX = "inspection_guide"
UNIT = 1000


def source(root: Path, layout: Record, world: Record) -> Record:
    marks = {c["sha256"]: c["findings"]["marks_px"] for c in world["captures"]}

    def read(
        path: Path, photos: list[Record], scene: Record
    ) -> tuple[Record, dict[str, Band]]:
        points = {}
        for image in photos:
            role = image["view"]
            data = rgb(path / image["path"])
            pts = marks[image["sha256"]]
            names = {"lo": "blue", "hi": "amber"}
            names |= (
                {"pin": "rust", "left": "teal", "right": "teal"}
                if role == 1
                else dict(zip("ABCD", ("teal", "rust", "purple", "amber"), strict=True))
            )
            points[role] = {
                k: center(data, pts[k], (20, 20), hue(c)) for k, c in names.items()
            }

        def measure(role: int, k: str, col: int) -> Band:
            p = points[role]
            lo, hi = (0, 6) if col == 0 else (-2, 2)
            return axis_at(p[k][col], p["lo"][col], p["hi"][col], lo, hi, 2)

        gx, gy = [
            (measure(1, "left", i) + measure(1, "right", i)) / Band.around(2)
            for i in (0, 1)
        ]
        px, py = (measure(1, "pin", i) for i in (0, 1))
        rail = measure(2, "A", 0)
        intercept = py + (gy - py) * (rail - px) / (gx - px)
        costs = {k: absolute(measure(2, k, 1) - intercept) for k in "ABCD"}
        return {
            "slit": [gx.values(), gy.values()],
            "intercept": intercept.values(),
            "pixel_allowance": 2,
        }, ranks(costs)

    return with_bounds(root, layout, world, read, UNIT)


def world_term(w: Record) -> str:
    a, b = (round(n * UNIT) for n in w["pin"])
    c, d = (round(n * UNIT) for n in w["guide"])
    rail = round(w["rail"] * UNIT)
    sockets = ", ".join(str(round(n * UNIT)) for n in w["sockets"])
    return f"⟨{a}, {b}, {c}, {d}, {rail}, [{sockets}]⟩"


def proofs(layout: Record, answers: dict[str, str], evidence: Record) -> list[str]:
    lines = ["open InspectionGuide"]
    for name, w in layout["worlds"].items():
        term = f"{PREFIX}_{name}_world"
        lines.append(f"def {term} : Survey := {world_term(w)}")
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

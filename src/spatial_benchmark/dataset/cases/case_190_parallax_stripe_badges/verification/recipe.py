"""Read the original perspective registration and two orthographic fixture surveys."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.verification.evidence.optical.bounds import Band, greatest, least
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

from ..layout import CASE_ID

UNIT = 1000


def source(root: Path, layout: Record, world: Record) -> Record:
    registrations = {c["sha256"]: c["findings"]["marks_px"] for c in world["captures"]}

    def read(
        root: Path, photos: list[Record], _layout: Record
    ) -> tuple[Record, dict[str, Band]]:
        recipes = (
            {"reg0": "blue", "reg1": "amber"}
            | dict(zip("ABCD", ("teal", "rust", "purple", "amber"), strict=True)),
            {"reg0": "blue", "reg1": "amber", "depth0": "teal", "depth1": "purple"},
            {
                "reg0": "blue",
                "reg1": "amber",
                "x0": "blue",
                "x1": "amber",
                "eye": "purple",
                "low": "teal",
                "high": "rust",
                "front": "blue",
                "back": "amber",
            },
        )
        points = []
        for photo, colors in zip(photos, recipes, strict=True):
            marks = registrations[photo["sha256"]]
            image = rgb(root / photo["path"])
            points.append(
                {
                    name: center(image, marks[name], (22, 22), hue(color))
                    for name, color in colors.items()
                }
            )

        def axis(role, key, dim, low, high, refs=("reg0", "reg1")):
            p = points[role - 1]
            return axis_at(p[key][dim], p[refs[0]][dim], p[refs[1]][dim], low, high, 3)

        from fractions import Fraction

        readings = [axis(1, c, 0, -2, Fraction(14, 5)) for c in "ABCD"]
        depths = [axis(2, "depth0", 0, 6, 13)] * 2 + [axis(2, "depth1", 0, 6, 13)] * 2
        eye = axis(3, "eye", 1, -2, 4) - Band.around(Fraction(22, 100))
        lower, upper = (axis(3, k, 1, -2, 4) for k in ("low", "high"))
        faces = [axis(3, k, 0, 0, 5, ("x0", "x1")) for k in ("front", "back")]
        distances = {}
        intercepts = {}
        for c, r, d in zip("ABCD", readings, depths, strict=True):
            # Compose on the survey depth plane; rays remain affine through both bounded faces.
            q = [eye + p * (r / Band.around(4) - eye / d) for p in faces]
            intercepts[c] = [v.values() for v in q]
            distances[c] = least(greatest(*q) - lower, upper - least(*q))
        evidence = {
            "first_plane_reads": [v.values() for v in readings],
            "depths": [v.values() for v in depths],
            "second_eye": eye.values(),
            "pane_faces": [v.values() for v in faces],
            "stripe_edges": [lower.values(), upper.values()],
            "intercepts": intercepts,
            "pixel_allowance": 3,
        }
        return evidence, distances

    return with_bounds(root, layout, world, read, UNIT)


def proofs(layout: Record, answers: dict[str, str], evidence: Record) -> list[str]:
    lines = ["open ParallaxStripe"]
    for variant, w in layout["worlds"].items():
        values = [w["station"], w["readings"], w["depths"], w["stripe"], w["faces"]]
        fields = ", ".join(map(str, values))
        lines.append(f"def {CASE_ID}_{variant}_world : Layout := ⟨{fields}⟩")
    lines.append(
        theorem(
            "stripe_installation_control",
            f"decisionSet {CASE_ID}_base_world ≠ decisionSet {CASE_ID}_twin_world",
        )
    )
    return lines + finite_verdict_lines(CASE_ID, "margin", answers, evidence)


RECIPE = Recipe(
    CASE_ID,
    CASE_ID,
    source,
    proofs,
    check_layout,
    labels,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
)

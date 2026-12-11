"""Bind independent fabric edge and rig depth measurements from public RGB."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.verification.evidence.optical.bounds import Band, least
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

UNIT = 10_000
PAINT = dict(zip("ABCD", ("teal", "rust", "purple", "amber"), strict=True))


def source(root: Path, layout: Record, world: Record) -> Record:
    captures = {c["sha256"]: c["findings"]["marks_px"] for c in world["captures"]}

    def read(
        root: Path, photos: list[Record], _layout: Record
    ) -> tuple[Record, dict[str, Band]]:
        rack_colors = {f"{c}{k}": color for c, color in PAINT.items() for k in (0, 1)}
        menus = (rack_colors, PAINT | {"eye": "purple"})
        points = []
        for photo, names in zip(photos, menus, strict=True):
            img = rgb(root / photo["path"])
            positions = captures[photo["sha256"]]
            points.append(
                {
                    name: center(img, positions[name], (18, 18), hue(color))
                    for name, color in (
                        names | {"reg0": "blue", "reg1": "amber"}
                    ).items()
                }
            )

        def dimension(k, role, lo, hi):
            p = points[role]
            return axis_at(p[k][0], p["reg0"][0], p["reg1"][0], lo, hi, 3)

        widths = {
            c: dimension(c + "1", 0, -3, 3) - dimension(c + "0", 0, -3, 3)
            for c in "ABCD"
        }
        eye = dimension("eye", 1, -5, 12)
        depths = {c: dimension(c, 1, -5, 12) - eye for c in "ABCD"}
        ratios = {c: widths[c] / depths[c] for c in "ABCD"}
        margins = {
            c: least(*(r - v for k, v in ratios.items() if k != c))
            for c, r in ratios.items()
        }
        obs = {
            "widths": {k: v.values() for k, v in widths.items()},
            "distances": {k: v.values() for k, v in depths.items()},
            "image_widths": {k: v.values() for k, v in ratios.items()},
            "eye": eye.values(),
            "pixel_allowance": 3,
        }
        return obs, margins

    return with_bounds(root, layout, world, read, UNIT)


def proofs(layout: Record, answers: dict[str, str], evidence: Record) -> list[str]:
    lines = ["open BannerWidth"]
    for variant, w in layout["worlds"].items():
        fields = ", ".join(str(w[k]) for k in ("eye", "widths", "depths", "lateral"))
        lines.append(f"def {CASE_ID}_{variant}_world : Layout := ⟨{fields}⟩")
        lines.append(
            theorem(
                f"spans_do_not_occlude_{variant}",
                f"separated {CASE_ID}_{variant}_world",
            )
        )
    lines.append(
        theorem(
            "banner_camera_control",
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

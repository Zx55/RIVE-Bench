"""Read both high viewpoints, triangulate the target, and bound the lower eye rays."""

from fractions import Fraction
from itertools import product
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

UNIT = 1000
CASES = dict(zip("ABCD", ("teal", "rust", "purple", "amber"), strict=True))


def orange(image):
    r, g, b = image.transpose(2, 0, 1)
    return (r > g + 58) & (g > b + 37)


def source(root: Path, layout: Record, world: Record) -> Record:
    registered = {c["sha256"]: c["findings"]["marks_px"] for c in world["captures"]}

    def read(
        root: Path, photos: list[Record], _layout: Record
    ) -> tuple[Record, dict[str, Band]]:
        pane = {"reg0": hue("blue"), "reg1": hue("amber"), "ring": orange}
        plan = {
            "x0": "blue",
            "x1": "amber",
            "y0": "blue",
            "y1": "amber",
            "lo": "teal",
            "hi": "rust",
            "front": "blue",
            "back": "amber",
            "left": "teal",
            "right": "amber",
        } | CASES
        keys = (pane, pane, {k: hue(c) for k, c in plan.items()})
        pixels = []
        for shot, roles in zip(photos, keys, strict=True):
            im = rgb(root / shot["path"])
            marks = registered[shot["sha256"]]
            pixels.append(
                {
                    k: center(
                        im, marks[k], (33, 31) if k == "ring" else (20, 20), color
                    )
                    for k, color in roles.items()
                }
            )
        q = []
        for p, limits in zip(pixels[:2], ((-3, 1), (Fraction(-1, 2), 4)), strict=True):
            q.append(axis_at(p["ring"][0], p["reg0"][0], p["reg1"][0], *limits, 3))
        p = pixels[-1]

        def y(k):
            return axis_at(p[k][1], p["y0"][1], p["y1"][1], -4, 5, 3)

        def x(k):
            return axis_at(p[k][0], p["x0"][0], p["x1"][0], 0, 4, 3)

        ey_l, ey_r = y("left"), y("right")
        faces = [x("front"), x("back")]
        jamb_lo, jamb_hi = y("lo"), y("hi")
        inverse = (ey_r - ey_l + q[0] - q[1]) / ((ey_r - ey_l) * Band.around(4))
        d = Band.around(1) / inverse
        ray_slopes = [
            (reading - ey) / Band.around(4)
            for reading, ey in zip(q, (ey_l, ey_r), strict=True)
        ]
        location = ey_l + d * ray_slopes[0]
        margins = {}
        intersections = {}
        for c in CASES:
            y0 = y(c) - Band.around(Fraction(23, 100))
            # Pinhole image projection at a common depth is affine in eye lateral position.
            # Its interpolation has a fixed denominator sign and is coordinatewise
            # monotone with other variables fixed, so extremal values occur at box vertices.
            uv = []
            for face in faces:
                vertices = []
                for lower, left, right, reading_l, reading_r, x_f in product(
                    *((b.lo, b.hi) for b in (y0, ey_l, ey_r, *q, face))
                ):
                    pane_read = reading_l + (lower - left) * (reading_r - reading_l) / (
                        right - left
                    )
                    vertices.append(lower + (pane_read - lower) * x_f / 4)
                uv.append(Band(min(vertices), max(vertices)))
            intersections[c] = [v.values() for v in uv]
            margins[c] = least(*(u - jamb_lo for u in uv), *(jamb_hi - u for u in uv))
        obs = {
            "left_right_reads": [v.values() for v in q],
            "upper_eye_lateral": [ey_l.values(), ey_r.values()],
            "target_depth": d.values(),
            "target_lateral": location.values(),
            "door_faces": [v.values() for v in faces],
            "door_jambs": [jamb_lo.values(), jamb_hi.values()],
            "intersections": intersections,
            "pixel_allowance": 3,
        }
        return obs, margins

    return with_bounds(root, layout, world, read, UNIT)


def proofs(layout: Record, answers: dict[str, str], evidence: Record) -> list[str]:
    lines = ["open StereoDoor"]
    for variant, w in layout["worlds"].items():
        packed = ", ".join(
            str(w[k])
            for k in (
                "high_y",
                "low_y",
                "glass_x",
                "portal_x",
                "portal_y",
                "lens_z",
                "ring_z",
                "ring",
            )
        )
        sym = f"{CASE_ID}_{variant}_world"
        lines.append(f"def {sym} : Layout := ⟨{packed}⟩")
        lines.append(
            theorem(f"matching_registered_stereo_{variant}", f"reconstruction {sym}")
        )
        lines.append(
            theorem(f"upper_rays_clear_lintel_{variant}", f"abovePortal {sym}")
        )
    lines.append(
        theorem(
            "independent_bearing_control",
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

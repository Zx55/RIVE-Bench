"""Verify the guarded full beam path from three independently registered originals."""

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

AXES = {"x0": "blue", "x1": "amber", "y0": "blue", "y1": "amber"}
UNIT = 1000


def source(root: Path, layout: Record, world: Record) -> Record:
    commitments = {
        row["sha256"]: row["findings"]["marks_px"] for row in world["captures"]
    }

    def read(
        root: Path, photos: list[Record], _layout: Record
    ) -> tuple[Record, dict[str, Band]]:
        colors = (
            dict(
                zip(
                    (f"pilot{i}" for i in range(4)),
                    ("teal", "rust", "purple", "teal"),
                    strict=True,
                )
            ),
            dict(zip("ABCD", ("teal", "rust", "purple", "amber"), strict=True)),
            {
                "near": "blue",
                "far": "amber",
                "lo": "teal",
                "hi": "rust",
                "strip0": "purple",
                "strip1": "teal",
            },
        )
        pixels = []
        for photo, role in zip(photos, colors, strict=True):
            data = rgb(root / photo["path"])
            markers = commitments[photo["sha256"]]
            pixels.append(
                {
                    key: center(data, markers[key], (19, 19), hue(value))
                    for key, value in (AXES | role).items()
                }
            )

        def read_axis(role, k, dim, lo, hi):
            axis = "xy"[dim]
            p = pixels[role]
            return axis_at(p[k][dim], p[axis + "0"][dim], p[axis + "1"][dim], lo, hi, 3)

        fire = [
            (read_axis(0, f"pilot{i}", 0, -2, 10), read_axis(0, f"pilot{i}", 1, -2, 7))
            for i in range(4)
        ]
        sockets = {c: read_axis(1, c, 1, -1, 5) for c in "ABCD"}
        a, b = (read_axis(2, k, 0, 7, 13) for k in ("near", "far"))
        x = (
            read_axis(2, "strip0", 0, 7, 13) + read_axis(2, "strip1", 0, 7, 13)
        ) / Band.around(2)
        lo, hi = (read_axis(2, k, 1, 3, 11) for k in ("lo", "hi"))
        green_lo, green_hi = (read_axis(2, k, 1, 3, 11) for k in ("strip0", "strip1"))

        def slope_from_square_pixels(i, j):
            a = pixels[0][f"pilot{i}"]
            b = pixels[0][f"pilot{j}"]
            return Band.around(a[1] - b[1], 6) / Band.around(b[0] - a[0], 6)

        incoming = slope_from_square_pixels(0, 1)
        outgoing = slope_from_square_pixels(2, 3)
        effective = incoming.meet(outgoing)
        if effective.lo > effective.hi:
            raise ValueError(
                "The observed incoming and outgoing pilot slopes do not agree for the parallel faces."
            )
        pixels_per_scale = pixels[0]["x1"][0] - pixels[0]["x0"][0]
        units_per_pixel = Band.around(12) / Band.around(pixels_per_scale, 6)
        p0, p2 = (pixels[0][f"pilot{i}"] for i in (0, 2))
        longitudinal = Band.around(p2[0] - p0[0], 6) * units_per_pixel
        transverse = Band.around(p0[1] - p2[1], 6) * units_per_pixel
        margins = {}
        intersections = {}
        for c, y in sockets.items():
            u = [
                y + transverse + effective * (depth - longitudinal)
                for depth in (a, b, x)
            ]
            intersections[c] = [v.values() for v in u]
            margins[c] = least(
                u[0] - lo,
                hi - u[0],
                u[1] - lo,
                hi - u[1],
                u[2] - green_lo,
                green_hi - u[2],
            )
        obs = {
            "pilot_points": [[s.values() for s in p] for p in fire],
            "launches": {c: b.values() for c, b in sockets.items()},
            "common_air_slope": effective.values(),
            "guard_depths": [a.values(), b.values()],
            "guard_limits": [lo.values(), hi.values()],
            "receiver_depth": x.values(),
            "green_limits": [green_lo.values(), green_hi.values()],
            "intersections": intersections,
            "pixel_allowance": 3,
        }
        return obs, margins

    return with_bounds(root, layout, world, read, UNIT)


def proofs(layout: Record, answer: dict[str, str], evidence: Record) -> list[str]:
    lines = ["open CellBeam"]
    key_order = (
        "air",
        "inside",
        "cell_depth",
        "sockets",
        "guard",
        "guard_depth",
        "strip",
        "strip_depth",
    )
    values = []
    for v, w in layout["worlds"].items():
        fields = ", ".join(str(w[k]) for k in key_order)
        sym = f"{CASE_ID}_{v}_world"
        lines.append(f"def {sym} : Layout := ⟨{fields}⟩")
        values.append(f"refractionIndexSquared {sym}")
    lines.append(
        theorem(
            "parallel_cell_distinct_refractions",
            f"1 < {values[0]} ∧ 1 < {values[1]} ∧ {values[0]} ≠ {values[1]}",
        )
    )
    lines.append(
        theorem(
            "parallel_cell_control",
            f"decisionSet {CASE_ID}_base_world ≠ decisionSet {CASE_ID}_twin_world",
        )
    )
    return lines + finite_verdict_lines(CASE_ID, "margin", answer, evidence)


RECIPE = Recipe(
    CASE_ID,
    CASE_ID,
    source,
    proofs,
    check_layout,
    labels,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
    multiple_select=True,
)

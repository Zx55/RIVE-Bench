"""Independent image-backed interval certificate."""

from fractions import Fraction as Q

import numpy as np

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
    least,
)
from spatial_benchmark.verification.recipe import Recipe
from spatial_benchmark.dataset.cases.archives.archived_case_015_elliptical_drum_frames.layout import (
    QUERY,
)

PREFIX = "elliptical_drum_frames"
UNIT = 1000000


COLORS = ("teal", "rust", "purple", "amber")
STATIONS = ("blue", "rust", "teal")
ONE = Band.around(1)
TWO = Band.around(2)


def silhouette(data: np.ndarray, hint: list[float], left: Q, right: Q) -> Band:
    x, y = map(round, hint)
    black = hue("dark")(data)
    widths = []
    for row in (y - 12, y, y + 12):
        lo, hi = x, x
        while lo > 0 and black[row, lo - 1]:
            lo -= 1
        while hi < black.shape[1] - 1 and black[row, hi + 1]:
            hi += 1
        if lo < 30 or hi > black.shape[1] - 30 or hi - lo < 100:
            raise ValueError("The opaque silhouette has no two bounded, visible sides.")
        widths.append(hi - lo + 1)
    pixels = Band(Q(min(widths) - 4), Q(max(widths) + 4))
    return (Band.around(Q(18, 5)) * pixels / Band.around(right - left, 4)).square()


def gram(
    kx: Band, ky: Band, kd: Band, x: Band, y: Band, diagonal: Band
) -> tuple[Band, Band, Band]:
    """Bound the Gram matrix despite independent photo and direction mark error."""
    term_x, term_y = kx.square(), ky.square()
    first, second = x * (ONE + term_x), y * (ONE + term_y)
    determinant = ONE - term_x * term_y
    x0, y0 = (
        (first - term_x * second) / determinant,
        (second - term_y * first) / determinant,
    )
    u = TWO * (kx - term_x * ky) / determinant
    v = TWO * (ky - term_y * kx) / determinant
    diagonal_sq = kd.square()
    xy = (diagonal * (ONE + diagonal_sq) - x0 - diagonal_sq * y0) / (
        TWO * kd - u - diagonal_sq * v
    )
    return x0 - u * xy, y0 - v * xy, xy


def reproject(
    value: Band, observed_slope: Band, new_slope: Band, xx: Band, yy: Band, xy: Band
) -> Band:
    """Use a measured support as an anchor, preserving cancellation near its direction."""
    m, k = observed_slope, new_slope
    difference = (k - m) * ((k + m) * (yy - xx) + TWO * (ONE - k * m) * xy)
    return value + difference / ((ONE + k.square()) * (ONE + m.square()))


def source(root: Path, layout: Record, world: Record) -> Record:
    matches = {cap["sha256"]: cap["findings"] for cap in world["captures"]}

    def read(
        path: Path, photos: list[Record], scene: Record
    ) -> tuple[Record, dict[str, Band]]:
        directions, widths, frames, keys = {}, {}, {}, {}
        for photo in photos:
            role = photo["view"]
            data = rgb(path / photo["path"])
            hints = matches[photo["sha256"]]["marks_px"]
            if role == 1:
                pivot = center(data, hints["pivot"], (16, 16), hue("amber"))
                for i, color in enumerate(STATIONS):
                    mark = center(data, hints[str(i)], (16, 16), hue(color))
                    d_x = Band.around(mark[0] - pivot[0], 4)
                    d_y = Band.around(pivot[1] - mark[1], 4)
                    directions[color] = d_x / d_y if i == 1 else d_y / d_x
            elif role in (2, 3, 4):
                color = STATIONS[role - 2]
                center(data, hints["badge"], (23, 12), hue(color))
                left = center(data, hints["lo"], (26, 11), hue("blue"))[0]
                right = center(data, hints["hi"], (26, 11), hue("amber"))[0]
                widths[color] = silhouette(data, hints["axis"], left, right)
            else:
                lo = center(data, hints["lo"], (10, 10), hue("blue"))
                hi = center(data, hints["hi"], (10, 10), hue("amber"))
                # The board photos are square-on with identical horizontal and vertical scale.
                for name, color in zip("ABCD", COLORS, strict=True):
                    if role == 5:
                        frames[name] = tuple(
                            (
                                axis_at(
                                    center(
                                        data,
                                        hints[f"{name}-{axis}1"],
                                        (12, 12),
                                        hue(color),
                                    )[i],
                                    lo[i],
                                    hi[i],
                                    -half,
                                    half,
                                    2,
                                )
                                - axis_at(
                                    center(
                                        data,
                                        hints[f"{name}-{axis}-1"],
                                        (12, 12),
                                        hue(color),
                                    )[i],
                                    lo[i],
                                    hi[i],
                                    -half,
                                    half,
                                    2,
                                )
                            )
                            / TWO
                            for i, axis, half in (
                                (0, "x", Q("6.8")),
                                (1, "y", Q("7.2")),
                            )
                        )
                    else:
                        a = center(data, hints[f"{name}-lo"], (10, 10), hue(color))
                        b = center(data, hints[f"{name}-hi"], (10, 10), hue(color))
                        keys[name] = Band.around(a[1] - b[1], 4) / Band.around(
                            b[0] - a[0], 4
                        )
        xx, yy, xy = gram(
            *(directions[k] for k in STATIONS), *(widths[k] for k in STATIONS)
        )
        margins, supports = {}, {}
        for key, (half_width, half_depth) in frames.items():
            k = keys[key]
            kx, ky, kd = (directions[c] for c in STATIONS)
            x, y, diagonal = (widths[c] for c in STATIONS)
            if k.lo > Q(1, 2):
                w = reproject(diagonal, kd, k, xx, yy, xy)
                d = xx + yy - w
            elif k.hi < Q(-1, 2):
                d = reproject(diagonal, kd, Band.around(0) - ONE / k, xx, yy, xy)
                w = xx + yy - d
            else:
                w = reproject(x, kx, k, xx, yy, xy)
                d = reproject(y, ky, Band.around(0) - k, yy, xx, xy)
            margins[key] = least(half_width.square() - w, half_depth.square() - d)
            supports[key] = [w.values(), d.values()]
        return {
            "profile_widths_squared": {k: v.values() for k, v in widths.items()},
            "fitted_ellipse_matrix": [v.values() for v in (xx, yy, xy)],
            "collar_supports_squared": supports,
            "silhouette_marker_pad_px": 2,
        }, margins

    return with_bounds(root, layout, world, read, UNIT)


def world_term(w: Record) -> str:
    entries = ", ".join(str(round(x * UNIT)) for x in w["measures"])
    collars = ", ".join(
        f"({round(a * 1000)}, {round(b * 1000)}, {s})"
        for (a, b), s in zip(w["frames"], w["axes"], strict=True)
    )
    return f"⟨{entries}, [{collars}]⟩"


def proofs(layout: Record, answers: dict[str, str], evidence: Record) -> list[str]:
    lines = ["open EllipticalDrumFrames"]
    for name, world in layout["worlds"].items():
        term = f"{PREFIX}_{name}_world"
        lines.append(f"def {term} : Survey := {world_term(world)}")
        if name != "base":
            lines.append(
                theorem(
                    f"{PREFIX}_control_{name}",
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
    multiple_select=True,
)

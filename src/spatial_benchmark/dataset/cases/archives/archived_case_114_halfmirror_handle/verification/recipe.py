"""Separate optical legs by the visible physical F stamp and read the floor registration."""

from pathlib import Path

import numpy as np

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.verification.evidence.optical.bounds import Band, absolute, ranks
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


def chirality(image, marks) -> tuple[int, float]:
    top = marks["glyph_top"][1]
    bottom = marks["glyph_bottom"][1]
    mid = marks["glyph"]
    height = max(20, round(bottom - top))
    rng = height
    x0, x1 = round(mid[0]) - rng, round(mid[0]) + rng
    y0, y1 = round(top - height * 0.085), round(bottom + height * 0.085)
    crop = image[y0 : y1 + 1, x0 : x1 + 1]
    r, g, b = crop.transpose(2, 0, 1)
    selected = (r + 16 > g) & (g > b + 38) & (g > 110)
    rows, cols = np.nonzero(selected)
    if len(rows) < 85:
        raise ValueError("The blue handle’s actual stamp is not readable.")
    first = np.median(cols[rows < np.quantile(rows, 0.17)])
    stem = np.median(cols[rows > np.quantile(rows, 0.73)])
    dx = float(first - stem)
    if abs(dx) < 8:
        raise ValueError(f"The visible stamp’s handedness is unresolved: offset {dx}.")
    return (1 if dx > 0 else -1), dx


def warm_metal(image):
    r, g, b = image.transpose(2, 0, 1)
    return (r > g + 32) & (g > b + 26) & (r > 145)


def source(root: Path, layout: Record, world: Record) -> Record:
    captures = {c["sha256"]: c["findings"]["marks_px"] for c in world["captures"]}

    def read(
        root: Path, photos: list[Record], _layout: Record
    ) -> tuple[Record, dict[str, Band]]:
        images = [rgb(root / photo["path"]) for photo in photos]
        marks = [captures[photo["sha256"]] for photo in photos]
        stamp, offset = chirality(images[0], marks[0])
        reference, ref_offset = chirality(images[1], marks[1])
        brass = center(images[0], marks[0]["brass"], (29, 29), warm_metal)
        plane = hue("purple")
        custom = {
            "near": hue("teal"),
            "far": hue("rust"),
            "A": hue("teal"),
            "B": hue("rust"),
            "C": plane,
            "D": hue("amber"),
            "x0": hue("blue"),
            "y0": hue("blue"),
            "x1": hue("amber"),
            "y1": hue("amber"),
            "pane": plane,
        }
        picks = {
            k: center(images[2], marks[2][k], (19, 19), condition)
            for k, condition in custom.items()
        }

        def coordinate(name, dim, high):
            axis = "xy"[dim]
            return axis_at(
                picks[name][dim],
                picks[f"{axis}0"][dim],
                picks[f"{axis}1"][dim],
                0,
                high,
                3,
            )

        pos = {
            k: (coordinate(k, 0, 9), coordinate(k, 1, 7))
            for k in ("near", "far", "A", "B", "C", "D")
        }
        pane = coordinate("pane", 0, 9)
        if (pos["near"][0] - pane).hi >= 0 or (pos["far"][0] - pane).lo <= 0:
            raise ValueError(
                "The two mount pegs must occupy distinct optical half-spaces."
            )
        mirror_opposite = pos["near"][0] + pos["far"][0] - pane - pane
        if (
            absolute(mirror_opposite).lo > 0
            or absolute(mirror_opposite).hi > Band.around(1).hi / 3
        ):
            raise ValueError(
                "The two mounts do not reproduce the observed overlap ray."
            )
        target = pos["near" if stamp != reference else "far"]
        distances = {
            c: (pos[c][0] - target[0]).square() + (pos[c][1] - target[1]).square()
            for c in "ABCD"
        }
        evidence = {
            "glyph_offset_pixels": offset,
            "reference_offset_pixels": ref_offset,
            "brass_region": [float(x) for x in brass],
            "reversed": stamp != reference,
            "mount_and_mat_intervals": {
                k: [v.values() for v in pair] for k, pair in pos.items()
            },
            "pane_x": pane.values(),
            "pixel_allowance": 3,
            "distance_squared": {k: b.values() for k, b in distances.items()},
        }
        return evidence, ranks(distances)

    return with_bounds(root, layout, world, read, UNIT)


def proofs(layout: Record, answers: dict[str, str], evidence: Record) -> list[str]:
    lines = ["open HalfMirrorHandle"]
    for variant, w in layout["worlds"].items():
        mats = [u for p in w["mats"] for u in p]
        fields = f"{str(w['reflected']).lower()}, {w['pane']}, {w['mounts']}, {w['rail']}, {mats}"
        name = f"{CASE_ID}_{variant}_world"
        lines += [
            f"def {name} : Layout := ⟨{fields}⟩",
            theorem(
                f"overlapping_optical_paths_{variant}", f"sameProjectedPoint {name}"
            ),
        ]
    lines.append(
        theorem(
            "halfmirror_control",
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

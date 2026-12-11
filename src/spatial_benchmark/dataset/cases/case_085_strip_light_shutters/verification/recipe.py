"""Recover the strip interval from real umbra and prove coverage or a gap."""

from fractions import Fraction as Q
from itertools import product
from pathlib import Path

import numpy as np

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
    greatest,
    least,
)
from spatial_benchmark.verification.recipe import Recipe
from spatial_benchmark.dataset.cases.case_085_strip_light_shutters.layout import QUERY

PAD = 2
UMBRA_PAD = 5
UNIT = 1000
PREFIX = "strip_shutters"


def transfer(plane: Band, edge: Band, depth: Band, to: Band) -> Band:
    if (depth - plane).lo <= 0:
        raise ValueError("Shutter must be between the source and the sampled plane.")
    values = [
        (x * e - a * y) / (x - a)
        for a, e, x, y in product(*[(b.lo, b.hi) for b in (plane, edge, depth, to)])
    ]
    return Band(min(values), max(values))


def cover(low: Band, high: Band, a: tuple[Band, Band], b: tuple[Band, Band]) -> Band:
    left_alone = least(low - a[0], a[1] - high)
    right_alone = least(low - b[0], b[1] - high)
    two = least(
        low - least(a[0], b[0]),
        greatest(a[1], b[1]) - high,
        least(a[1], b[1]) - greatest(a[0], b[0]),
    )
    return greatest(left_alone, right_alone, two)


def find_umbra(image: np.ndarray, row: float) -> tuple[int, int]:
    rows = image[round(row) - 4 : round(row) + 5, 45:-45, :].max(axis=2)
    profile = np.median(rows, axis=0)
    dark = np.flatnonzero(profile < 9)
    if len(dark) < 35:
        raise ValueError("No resolved native full-shadow band.")
    if len(dark) != dark[-1] - dark[0] + 1:
        raise ValueError("Fully dark receiver pixels do not form one contiguous band.")
    a, b = int(dark[0]), int(dark[-1])
    if not (
        a > 35
        and len(profile) - b > 35
        and profile[a - 21] > 20
        and profile[b + 21] > 20
    ):
        raise ValueError("Both light-to-umbra transitions must be visible.")
    return a + 45, b + 45


def source(root: Path, layout: Record, world: Record) -> Record:
    matches = {cap["sha256"]: cap["findings"] for cap in world["captures"]}

    def read(
        path: Path, photos: list[Record], scene: Record
    ) -> tuple[Record, dict[str, Band]]:
        positions = {}
        shadow = None
        for item in photos:
            role = item["view"]
            image = rgb(path / item["path"])
            hints = matches[item["sha256"]]["marks_px"]
            names = {"lo": "blue", "hi": "amber"}
            if role in (1, 3, 4):
                c = "rust" if role == 4 else "teal"
                names |= {"begin": c, "end": c}
            elif role == 5:
                names |= dict(
                    zip("ABCD", ("teal", "rust", "purple", "amber"), strict=True)
                )
            positions[role] = {
                k: center(image, hints[k], (17, 17), hue(c)) for k, c in names.items()
            }
            if role == 2:
                shadow = find_umbra(image, hints["readrow"][1])

        def metric(role: int, key: str, axis: int, low: int, high: int) -> Band:
            p = positions[role]
            return axis_at(p[key][axis], p["lo"][axis], p["hi"][axis], low, high, PAD)

        assert shadow is not None
        low_pixel, high_pixel = shadow[::-1]
        chart = positions[2]
        left, right = [
            axis_at(
                Q(x), chart["lo"][0], chart["hi"][0], -6, 6, PAD, target_extra=UMBRA_PAD
            )
            for x in (low_pixel, high_pixel)
        ]
        # Both camera sequences read the same square-tile landmarks. The
        # photos record the floor seam and both end fixtures.
        calibration_plane = metric(1, "begin", 0, 0, 7)
        receiver = Band.around(5)
        cal_bounds = [metric(1, key, 1, -2, 2) for key in ("begin", "end")]
        limits = tuple(
            transfer(calibration_plane, bound, receiver, y)
            for bound, y in zip(cal_bounds, (left, right), strict=True)
        )
        blockers = [
            (
                metric(role, "begin", 0, 0, 7),
                metric(role, "begin", 1, -2, 2),
                metric(role, "end", 1, -2, 2),
            )
            for role in (3, 4)
        ]
        margins = {}
        rays = {}
        for key in "ABCD":
            y = metric(5, key, 1, -2, 2)
            x = metric(5, key, 0, 0, 7)
            intervals = [
                (transfer(p, lo, x, y), transfer(p, hi, x, y)) for p, lo, hi in blockers
            ]
            margins[key] = cover(*limits, *intervals)
            rays[key] = [[b.values() for b in pair] for pair in intervals]
        return {
            "point_pad": PAD,
            "additional_shadow_pad": UMBRA_PAD,
            "native_umbra_px": list(shadow),
            "source_ends": [b.values() for b in limits],
            "blocker_projections": rays,
            "points_px": {
                str(i): {k: [float(x), float(y)] for k, (x, y) in p.items()}
                for i, p in positions.items()
            },
        }, margins

    return with_bounds(root, layout, world, read, UNIT)


def world_term(world: Record) -> str:
    pts = ", ".join(
        f"({round(a * UNIT)}, {round(b * UNIT)})" for a, b in world["markers"]
    )
    cuts = ", ".join(
        f"⟨{round(x * UNIT)}, {round(lo * UNIT)}, {round(hi * UNIT)}⟩"
        for x, (lo, hi) in world["shutters"]
    )
    low, high = (round(x * UNIT) for x in world["source"])
    return f"⟨{low}, {high}, [{cuts}], [{pts}]⟩"


def proofs(layout: Record, answers: dict[str, str], evidence: Record) -> list[str]:
    terms = ["open StripShutters"]
    for variant, world in layout["worlds"].items():
        term = f"{PREFIX}_{variant}_world"
        terms.append(f"def {term} : Fixture := {world_term(world)}")
        if variant != "base":
            terms.append(
                theorem(
                    f"{PREFIX}_control_{variant}",
                    f"decisionSet {PREFIX}_base_world ≠ decisionSet {term}",
                )
            )
    terms.append(
        theorem(
            f"{PREFIX}_interior_leak_c",
            f"edgeBlocked {PREFIX}_base_world 2 {PREFIX}_base_world.low ∧ "
            f"edgeBlocked {PREFIX}_base_world 2 {PREFIX}_base_world.high ∧ "
            f"¬ edgeBlocked {PREFIX}_base_world 2 1060",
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

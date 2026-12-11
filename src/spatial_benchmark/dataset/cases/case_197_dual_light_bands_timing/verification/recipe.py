"""Read both independent drive positions and verify nonzero common light windows."""

from dataclasses import replace
from fractions import Fraction
from itertools import product
from pathlib import Path

from spatial_benchmark.dataset.authoring.room_survey import create_room_recipe
from spatial_benchmark.verification.evidence.optical.bounds import Band, greatest, least
from spatial_benchmark.verification.evidence.optical.certificates import (
    finite_verdict_lines,
    theorem,
)

from ..layout import CASE_ID

GRID = create_room_recipe(
    prefix=CASE_ID,
    query=CASE_ID,
    read_count=3,
    lean=Path(__file__).resolve().parents[1] / "lean",
    multiple=True,
    controls={},
)
PIXEL_PREFIX = CASE_ID + "_pixels"
UNIT = 1000


def source(root, layout, world):
    data = GRID.source(root, layout, world)
    for reading in data.values():
        m = {
            k: Band(*(Fraction(str(v)) for v in t["grid_interval"]))
            for k, t in reading["measurement"].items()
        }
        two, four, zero = map(Band.around, (2, 4, 0))
        g = m["wall"] / m["gate"]
        left_center = (m["l0"] + m["l1"]) / two
        right_center = (m["r0"] + m["r1"]) / two
        u = g * (m["lNext"] - left_center) / two
        v = g * (right_center - m["rNext"]) / two
        if u.lo <= 0 or v.lo <= 0:
            raise ValueError(
                "The two image-proved signed directions disagree with their fitted drivers."
            )

        def crossing(lamp, endpoint, target):
            # Keep the same physical gate edges in the speed and initial footprint.
            # The crossing time is monotone or fixed in each argument when the
            # other arguments are fixed and the speed stays nonzero.
            values = []
            terms = (g, m[lamp + "0"], m[lamp + "1"], m[lamp + "Next"], target)
            for gain, left, right, after, wall_y in product(
                *((b.lo, b.hi) for b in terms)
            ):
                speed = (after - (left + right) / 2) / 2
                values.append((wall_y / gain - (left, right)[endpoint]) / speed)
            return Band(min(values), max(values))

        margins = {}
        windows = {}
        for c in "ABCD":
            lo, hi = m[c + "0"], m[c + "1"]
            first = greatest(zero, crossing("l", 1, hi), crossing("r", 0, lo))
            last = least(m["stop"] / four, crossing("l", 0, lo), crossing("r", 1, hi))
            windows[c] = [first.values(), last.values()]
            margins[c] = (last - first).outward(UNIT)
        if any(a <= 0 <= b for a, b in margins.values()):
            raise ValueError(
                f"The original uncertainty leaves a simultaneous interval unresolved: {margins}."
            )
        reading.update(
            answer="".join(c for c, a in margins.items() if a[0] > 0),
            option_bounds=margins,
            window_bounds=windows,
            motion_speeds=[u.values(), v.values()],
            scale=UNIT,
        )
    return data


def proofs(layout, answers, evidence):
    a = f"{CASE_ID}_base_world"
    lines = GRID.proofs(layout, answers, evidence)
    lines += [
        f"def {PIXEL_PREFIX}_{v}_world : List Int := {CASE_ID}_{v}_world"
        for v in answers
    ]
    lines.append(
        theorem(
            "center_only_changes_key",
            f"litCenters {a} = [1,0,1,1] ∧ verdicts {a} = [1,0,0,0]",
        )
    )
    return lines + finite_verdict_lines(PIXEL_PREFIX, "margin", answers, evidence)


RECIPE = replace(GRID, source=source, proofs=proofs)

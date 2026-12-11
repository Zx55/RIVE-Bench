"""Read visible vane positions relative to each fixture's center and 10-unit datum."""

from itertools import product
from math import atan2, ceil, floor, hypot, pi
from pathlib import Path

from spatial_benchmark.dataset.authoring.room_survey import create_room_recipe
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_176_striker_vane_first_hit.layout import (
    CASE_ID,
    CONTROLS,
)
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import RADIUS_PX


def polar_survey(_plates: list[Record], visual: Record) -> dict[str, int]:
    observed: dict[str, int] = {}
    for pair, view_id in (("AB", "2"), ("CD", "3")):
        visible_marks = visual[view_id]["markers"]
        for setup in pair:
            cx, cy = visible_marks[setup + "Center"][0]
            ux, uy = visible_marks[setup + "Ten"][0]
            for hue in ("amber", "blue"):
                for index in (1, 2):
                    key = f"{setup}{hue}{index}"
                    if key not in visible_marks:
                        observed[key + "a"] = observed[key + "r"] = 0
                        continue

                    px, py = visible_marks[key][0]
                    reads = []
                    for dx, dy, du, dv, da, db in product(
                        (-RADIUS_PX, RADIUS_PX), repeat=6
                    ):
                        x, y = cx + dx, cy + dy
                        zero = atan2(y - uy - dv, ux + du - x)
                        angle = (atan2(y - py - db, px + da - x) - zero) * 6 / pi
                        radius = (
                            10
                            * hypot(px + da - x, py + db - y)
                            / hypot(ux + du - x, uy + dv - y)
                        )
                        reads.append((angle % 12, radius))
                    phase_bins = {round(angle) % 12 for angle, _ in reads}
                    radial_floor = min(r for _, r in reads)
                    radial_ceiling = max(r for _, r in reads)
                    # The vane sockets lie at whole radial ticks along each spoke.
                    radii = set(range(ceil(radial_floor), floor(radial_ceiling) + 1))
                    if len(phase_bins) != 1 or len(radii) != 1:
                        raise ValueError(
                            f"Unresolved polar fixture {key}: {phase_bins}, "
                            f"{(radial_floor, radial_ceiling)}."
                        )
                    observed[key + "a"] = phase_bins.pop()
                    observed[key + "r"] = radii.pop()
    return observed


RECIPE = create_room_recipe(
    prefix=CASE_ID,
    query=CASE_ID,
    read_count=3,
    lean=Path(__file__).resolve().parents[1] / "lean",
    multiple=True,
    controls=CONTROLS,
    categorical=polar_survey,
)

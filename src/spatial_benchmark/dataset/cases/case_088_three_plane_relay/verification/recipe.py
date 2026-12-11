"""Independent image-backed interval certificate."""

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
from spatial_benchmark.dataset.cases.case_088_three_plane_relay.layout import QUERY

PREFIX = "three_plane_relay"
UNIT = 1000


CALIBRATION = {
    1: ((-1, 0), (1, 1)),
    2: ((0, -1), (5, 2)),
    3: ((3, 0), (6, 1)),
    4: ((0, 4), (4, 6)),
    5: ((1, 5), (4, 7)),
    6: ((3, 5), (6, 7)),
    7: ((1, 5), (4, 7)),
}
COLORS = {
    1: dict(zip("ABCD", ("teal", "rust", "purple", "amber"), strict=True)),
    2: {"center": "teal", "mount": "purple"},
    3: {"center": "rust", "mount": "purple"},
    4: {"span-lo": "rust", "span-hi": "rust"},
    5: {"center": "teal", "mount": "purple"},
    6: {"lower": "teal", "upper": "teal"},
    7: {"exit-x": "teal"},
}


def source(root: Path, layout: Record, world: Record) -> Record:
    matches = {cap["sha256"]: cap["findings"] for cap in world["captures"]}

    def read(
        path: Path, photos: list[Record], scene: Record
    ) -> tuple[Record, dict[str, Band]]:
        chart = {}
        for photo in photos:
            role = photo["view"]
            picture = rgb(path / photo["path"])
            hints = matches[photo["sha256"]]["marks_px"]
            names = COLORS[role] | {"lo": "blue", "hi": "amber"}
            pts = {
                k: center(picture, hints[k], (16, 16), hue(c)) for k, c in names.items()
            }
            a, b = CALIBRATION[role]
            chart[role] = {
                k: tuple(
                    axis_at(pt[ind], pts["lo"][ind], pts["hi"][ind], a[ind], b[ind], 2)
                    for ind in range(2)
                )
                for k, pt in pts.items()
                if k not in {"lo", "hi"}
            }

        def plane(role: int, plus: bool) -> Band:
            ax, ay = chart[role]["center"]
            bx, by = chart[role]["mount"]
            measured = (ax + ay).meet(bx + by) if plus else (ax - ay).meet(bx - by)
            if measured.lo > measured.hi:
                raise ValueError(
                    f"The two visible signed plane crossings disagree for role {role}."
                )
            return measured

        first, second, third = plane(2, False), plane(3, False), plane(5, True)
        short, long = chart[4]["span-lo"][0], chart[4]["span-hi"][0]
        y0, z0 = chart[6]["lower"]
        y1, z1 = chart[6]["upper"]
        exit_x, _ = chart[7]["exit-x"]
        margins = {}
        intercepts = {}
        for key, (yl, zl) in chart[1].items():
            xp, yp = first + yl, second + zl
            zp = third - xp
            margins[key] = least(
                xp,
                yp - yl,
                zp - zl,
                xp - exit_x,
                xp - short,
                long - xp,
                yp - y0,
                y1 - yp,
                zp - z0,
                z1 - zp,
            )
            intercepts[key] = [m.values() for m in (xp, yp, zp)]
        return {
            "plane_constants": [m.values() for m in (first, second, third)],
            "second_mirror_x_span": [short.values(), long.values()],
            "exit_y_z_bounds": [m.values() for m in (y0, y1, z0, z1)],
            "exit_x_bounds": exit_x.values(),
            "tracked_intercepts": intercepts,
            "marker_pad_px": 2,
        }, margins

    return with_bounds(root, layout, world, read, UNIT)


def world_term(world: Record) -> str:
    pins = ", ".join(
        f"({round(y * UNIT)}, {round(z * UNIT)})" for y, z in world["launch"]
    )
    dimensions = ", ".join(
        str(round(n * UNIT))
        for n in (
            *world["mirrors"],
            *world["middle_span"],
            *world["exit"],
            world["exit_x"],
        )
    )
    return f"⟨[{pins}], {dimensions}⟩"


def proofs(layout: Record, answers: dict[str, str], evidence: Record) -> list[str]:
    lines = ["open ThreePlaneRelay"]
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

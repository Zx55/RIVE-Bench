"""Compute removed volume moments and point-contact stability with exact intervals."""

from copy import deepcopy
from dataclasses import dataclass
from fractions import Fraction as Q
import json
from math import hypot
from pathlib import Path
from typing import Self

ROOT = Path(__file__).resolve().parent
DATA = json.loads((ROOT / "layout.json").read_text())
ORDER = "ABCD"


@dataclass(frozen=True)
class Band:
    lo: Q
    hi: Q

    def __add__(self: Self, other: Self) -> Self:
        return Band(self.lo + other.lo, self.hi + other.hi)

    def __sub__(self: Self, other: Self) -> Self:
        return Band(self.lo - other.hi, self.hi - other.lo)

    def __mul__(self: Self, other: Self) -> Self:
        values = [a * b for a in (self.lo, self.hi) for b in (other.lo, other.hi)]
        return Band(min(values), max(values))

    def __truediv__(self: Self, other: Self) -> Self:
        if other.lo <= 0:
            raise ValueError("Remaining mass must be uniformly positive.")
        return self * Band(1 / other.hi, 1 / other.lo)

    def paired(self: Self) -> list[float]:
        return [float(self.lo), float(self.hi)]


def band(a: float | int, pad: float = 0) -> Band:
    x = Q(str(a))
    r = Q(str(pad))
    return Band(x - r, x + r)


def layout(state: str) -> dict[str, object]:
    value = deepcopy(DATA)
    for key, row in DATA["controls"].get(state, {}).items():
        if key in ORDER:
            value["supports"][key] = row
        else:
            value[key] = row
    return value


def rect(data: list[float], pad: float) -> tuple[Band, Band, Band]:
    x, X, y, Y = (band(a, pad) for a in data)
    return (X - x) * (Y - y), (X + x) * band(0.5), (Y + y) * band(0.5)


def difference(
    outer: tuple[Band, Band, Band],
    inset: tuple[Band, Band, Band],
    z: Band,
    XY: tuple[Band, Band],
) -> tuple[Band, list[Band]]:
    outer_area, x, y = outer
    inset_area, u, v = inset
    return (outer_area - inset_area) * z, [
        (outer_area * (center - a) - inset_area * (center - b)) * z
        for center, a, b in zip(XY, (x, y), (u, v), strict=True)
    ]


def center(world: dict[str, object], guarded: bool = False) -> tuple[list[Band], Band]:
    xy = 0.017 if guarded else 0
    zz = 0.025 if guarded else 0
    dz = 0.031 if guarded else 0
    W, D, H = [band(v, p) for v, p in zip(world["body"], [xy, xy, zz], strict=True)]
    bc = (W * band(0.5), D * band(0.5))
    jade, m1 = difference(
        rect(world["jade_outer"], xy),
        rect(world["jade_inset"], xy),
        band(world["depth_jade"], dz),
        bc,
    )
    amber, m2 = difference(
        rect(world["amber_pocket"], xy),
        (band(0), band(0), band(0)),
        band(world["depth_amber"], dz),
        bc,
    )
    net = W * D * H - jade - amber
    height = (
        H * band(0.5)
        - (
            jade * (H - band(world["depth_jade"], dz)) * band(0.5)
            + amber * (H - band(world["depth_amber"], dz)) * band(0.5)
        )
        / net
    )
    x, y = [p + (a + b) / net for p, a, b in zip(bc, m1, m2, strict=True)]
    return [x, y, height], net


def plumb(world: dict[str, object], guarded: bool = False) -> tuple[list[Band], Band]:
    (x, y, z), mass = center(world, guarded)
    slope = band(world["mount_plumb"], 0.025 if guarded else 0)
    return [x - slope * z, y], mass


def determinant(a: list[Band], b: list[Band], c: list[Band]) -> Band:
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def stability(
    selected: list[Band],
    supports: dict[str, list[list[float]]],
    guarded: bool,
) -> tuple[str, dict[str, object]]:
    result = {}
    accepted = ""
    p = 0.021 if guarded else 0
    for key, verts in supports.items():
        points = [[band(x, p) for x in q] for q in verts]
        if determinant(*points).lo <= 0:
            raise ValueError(
                "The three ball tops must be separated and counterclockwise."
            )
        d = [
            determinant(a, b, selected)
            for a, b in zip(points, points[1:] + points[:1], strict=True)
        ]
        pass_ = all(p.lo > 0 for p in d)
        fail = any(p.hi < 0 for p in d)
        if pass_ == fail:
            raise ValueError(
                f"{key} not decided by these positive margins {[p.paired() for p in d]}."
            )
        if pass_:
            accepted += key
        lengths = [
            hypot(abs(b[0] - a[0]) + 2 * p, abs(b[1] - a[1]) + 2 * p)
            for a, b in zip(verts, verts[1:] + verts[:1], strict=True)
        ]
        positives = [
            float(w.lo) / edge_length for w, edge_length in zip(d, lengths, strict=True)
        ]
        negatives = [
            -float(w.hi) / edge_length
            for w, edge_length in zip(d, lengths, strict=True)
        ]
        margin = min(positives) if pass_ else max(negatives)
        result[key] = {
            "stable": pass_,
            "edge_determinants": [v.paired() for v in d],
            "conservative_edge_margin_mm": 100 * margin,
        }
    if not accepted:
        raise ValueError("At least one stand must pass the multiple-select premise.")
    return accepted, result


def audit(state: str) -> dict[str, object]:
    world = layout(state)
    nominal, _ = plumb(world)
    robust, mass = plumb(world, True)
    answer, options = stability(robust, world["supports"], True)
    if answer != stability(nominal, world["supports"], False)[0]:
        raise ValueError("The robust answer changed the exact scene.")
    return {
        "answer": answer,
        "centroid": [float(t.lo) for t in center(world)[0]],
        "gravity_intercept": [float(t.lo) for t in nominal],
        "centroid_intervals": [t.paired() for t in robust],
        "remaining_volume_chart": mass.paired(),
        "options": options,
    }


def shortcut() -> dict[str, str]:
    base = layout("base")
    flat = base | {"depth_jade": 4, "depth_amber": 4}
    rectangle = base | {"jade_inset": [3.3, 3.3, 5.5, 5.5]}
    swap = base | {"depth_jade": base["depth_amber"], "depth_amber": base["depth_jade"]}
    solid = base | {"depth_jade": 0, "depth_amber": 0}
    return {
        k: stability(plumb(w)[0], w["supports"], False)[0]
        for k, w in {
            "perpendicular_to_mount": base | {"mount_plumb": 0},
            "flat_footprint": flat,
            "treat_L_as_rectangle": rectangle,
            "exchanged_probe_depths": swap,
            "unmodified_outer_block_center": solid,
        }.items()
    }


if __name__ == "__main__":
    checks = {key: audit(key) for key in ("base", *DATA["controls"])}
    (ROOT / "metric-audit.json").write_text(
        json.dumps({"states": checks, "shortcut_verdicts": shortcut()}, indent=2) + "\n"
    )
    for key, res in checks.items():
        print(
            key,
            res["answer"],
            res["centroid_intervals"],
            [
                (k, round(v["conservative_edge_margin_mm"], 2))
                for k, v in res["options"].items()
            ],
        )
    print(shortcut())

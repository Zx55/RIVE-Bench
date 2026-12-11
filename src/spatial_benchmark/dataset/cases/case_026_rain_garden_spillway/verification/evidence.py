"""Read signed grades, starting coordinates and four jamb pairs from native RGB."""

from dataclasses import dataclass
from fractions import Fraction
from math import ceil, floor
from pathlib import Path
from typing import Self

import numpy as np
from PIL import Image

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_026_rain_garden_spillway.layout import (
    CURB,
    EXPECTED,
    MILLIMETRES_PER_TILE,
    SIZE,
    SOURCE,
    WIDTH,
    WORLDS,
)
from spatial_benchmark.dataset.cases.case_026_rain_garden_spillway.witnesses import (
    ANCHOR_NAMES,
    COLORS,
)
from spatial_benchmark.dataset.packets.originals import original_images

Q = Fraction
Point = tuple[Q, Q]
RELEASE_PIXEL_RADIUS = 5
CONTROL_PIXEL_RADIUS = 3
# Letters are manually read from the native placards in Image 4 from right to left.
LETTERS = {
    "base": "DACB",
    "omit-1": "DACB",
    "omit-2": "DACB",
    "omit-3": "DACB",
    "omit-4": "CADB",
}


@dataclass(frozen=True)
class Band:
    lo: Q
    hi: Q

    @classmethod
    def point(cls: type[Self], nominal: Q, error: int = 0) -> Self:
        return cls(nominal - error, nominal + error)

    def __add__(self: Self, other: Self) -> Self:
        return type(self)(self.lo + other.lo, self.hi + other.hi)

    def __neg__(self: Self) -> Self:
        return type(self)(-self.hi, -self.lo)

    def __sub__(self: Self, other: Self) -> Self:
        return self + -other

    def __mul__(self: Self, other: Self) -> Self:
        products = [a * b for a in (self.lo, self.hi) for b in (other.lo, other.hi)]
        return type(self)(min(products), max(products))

    def __truediv__(self: Self, other: Self) -> Self:
        assert other.lo > 0, other
        reciprocal = type(self)(1 / other.hi, 1 / other.lo)
        return self * reciprocal

    def scaled(self: Self, factor: int) -> Self:
        return self * type(self).point(Q(factor))

    def values(self: Self) -> list[float]:
        return [float(self.lo), float(self.hi)]

    def milliform(self: Self) -> list[int]:
        return [floor(1000 * self.lo), ceil(1000 * self.hi)]

    def contains(self: Self, value: Q) -> bool:
        return self.lo <= value <= self.hi


def mask(rgb: np.ndarray, color: tuple[int, int, int]) -> np.ndarray:
    return np.all(np.abs(rgb - color) <= 2, axis=2)


def center(selected: np.ndarray) -> Point:
    y, x = np.nonzero(selected)
    assert len(x) >= 20, "A color witness is too small in the original."
    return Q(int(x.sum()), len(x)), Q(int(y.sum()), len(y))


def occupied_columns(selected: np.ndarray) -> list[np.ndarray]:
    hits = np.flatnonzero(selected.any(axis=0))
    cuts = np.nonzero(np.diff(hits) > 1)[0] + 1
    return list(np.split(hits, cuts))


def point_pairs(rgb: np.ndarray, color: tuple[int, int, int]) -> tuple[Point, Point]:
    selected = mask(rgb, color)
    groups = occupied_columns(selected)
    assert len(groups) == 2
    first, last = groups
    return (
        center(selected & np.isin(np.arange(rgb.shape[1]), first)),
        center(selected & np.isin(np.arange(rgb.shape[1]), last)),
    )


def grade(
    rgb: np.ndarray, counterclockwise_cue: tuple[int, int, int], error: int
) -> tuple[Band, Record]:
    targets = point_pairs(rgb, COLORS["bolt"])
    levels = point_pairs(rgb, COLORS["level"])
    color_center = center(mask(rgb, counterclockwise_cue))
    direction = 1 if color_center[0] > (targets[0][0] + targets[1][0]) / 2 else -1

    def slope(points: tuple[Point, Point]) -> Band:
        dx = Band.point(points[1][0], error) - Band.point(points[0][0], error)
        dy = Band.point(points[1][1], error) - Band.point(points[0][1], error)
        return dy / dx

    measured = slope(targets)
    witness = slope(levels)
    fall = (measured - witness) / (Band.point(Q(1)) + measured * witness)
    return fall.scaled(direction), {
        "slope_fittings_px": [[float(a), float(b)] for a, b in targets],
        "level_fittings_px": [[float(a), float(b)] for a, b in levels],
        "colored_end_center_px": list(map(float, color_center)),
        "signed_direction": direction,
        "image_level_slope": witness.values(),
    }


@dataclass(frozen=True)
class Chart:
    origin: Point
    pitch: Band
    error: int

    @classmethod
    def read(cls: type[Self], rgb: np.ndarray, error: int) -> tuple[Self, Record]:
        # The four inlays are visually identified at the first and seventh
        # grout crossings of their two adjacent rows, counting from dark trim.
        purple, slate, olive, clay = (
            center(mask(rgb, COLORS[name])) for name in ANCHOR_NAMES
        )
        for lower, higher in ((purple, olive), (slate, clay)):
            assert abs(lower[0] - higher[0]) <= error * 2
            assert lower[1] > higher[1]
        for left, right in ((purple, slate), (olive, clay)):
            assert abs(left[1] - right[1]) <= error * 2
            assert right[0] > left[0]

        pitch_lower = (
            Band.point(slate[0], error) - Band.point(purple[0], error)
        ) / Band.point(Q(6))
        pitch_higher = (
            Band.point(clay[0], error) - Band.point(olive[0], error)
        ) / Band.point(Q(6))
        y_pitch = Band.point(purple[1], error) - Band.point(olive[1], error)
        pitch = Band(
            max(pitch_lower.lo, pitch_higher.lo, y_pitch.lo),
            min(pitch_lower.hi, pitch_higher.hi, y_pitch.hi),
        )
        assert 0 < pitch.lo <= pitch.hi

        return cls(purple, pitch, error), {
            "inlay_centers_px": [
                list(map(float, mark)) for mark in (purple, slate, olive, clay)
            ],
            "pixel_tile_pitch": pitch.values(),
        }

    def x(self: Self, value: Q) -> Band:
        scaled = Band.point(value, self.error) - Band.point(self.origin[0], self.error)
        return Band.point(Q(1)) + scaled / self.pitch

    def y(self: Self, value: Q) -> Band:
        scaled = Band.point(self.origin[1], self.error) - Band.point(value, self.error)
        return Band.point(Q(3)) + scaled / self.pitch


def read_start(rgb: np.ndarray, error: int) -> tuple[Band, Band, Record]:
    chart, evidence = Chart.read(rgb, error)
    pin = center(mask(rgb, COLORS["pin"]))
    evidence["brass_center_px"] = list(map(float, pin))
    return chart.x(pin[0]), chart.y(pin[1]), evidence


def read_curb(
    rgb: np.ndarray, labels: str, error: int
) -> tuple[Band, Band, dict[str, tuple[Band, Band]], Record]:
    # Common inlays and the right-side orange strip put this photo back in the
    # same axes as Image 3. Rotate pixels losslessly for the native read.
    if center(mask(rgb, COLORS["plum"]))[0] < center(mask(rgb, COLORS["slate"]))[0]:
        raise ValueError(
            "The reversed curb plan does not show the matching ordered inlays."
        )
    rgb = rgb[::-1, ::-1]
    chart, evidence = Chart.read(rgb, error)
    lip = mask(rgb, COLORS["blue"])
    lip_y = Q(int(np.flatnonzero(lip.sum(axis=1) > rgb.shape[1] / 10)[-1]))
    curb = chart.y(lip_y)
    orange_x = Q(int(np.min(np.nonzero(mask(rgb, COLORS["orange"]))[1])))
    orange_edge = chart.x(orange_x)
    test_row = int(lip_y - chart.pitch.lo // 5)
    slots = occupied_columns(mask(rgb[test_row : test_row + 1], COLORS["mouth"]))
    assert len(slots) == len(labels) == 4

    bounds = {}
    for letter, columns in zip(labels, slots, strict=True):
        assert len(columns) > 80 * rgb.shape[1] / SIZE[0]
        bounds[letter] = (
            chart.x(Q(int(columns[0]))),
            chart.x(Q(int(columns[-1]))),
        )
    evidence["lip_edge_row_px"] = float(lip_y)
    evidence["orange_inner_edge_px"] = float(orange_x)
    evidence["opening_probe_row_px"] = test_row
    evidence["mouth_columns_px"] = {
        name: [int(cols[0]), int(cols[-1])]
        for name, cols in zip(labels, slots, strict=True)
    }
    return curb, orange_edge, bounds, evidence


def conclude(
    hit: Band, mouths: dict[str, tuple[Band, Band]]
) -> tuple[str, dict[str, Record]]:
    winners = []
    decisions = {}
    for letter, (lo, hi) in mouths.items():
        inside = min(hit.lo - lo.hi, hi.lo - hit.hi)
        away = max(lo.lo - hit.hi, hit.lo - hi.hi)
        if inside > 0:
            winners.append(letter)
            margin = inside
        elif away > 0:
            margin = -away
        else:
            raise ValueError(f"Unresolved mouth {letter} at {hit.values()}.")

        decisions[letter] = {
            "open_x_lo": lo.values(),
            "open_x_hi": hi.values(),
            "signed_margin_mm": float(margin * MILLIMETRES_PER_TILE),
        }

    assert len(winners) == 1
    return winners[0], decisions


def read_case(name: str, photos: list[np.ndarray], error: int) -> Record:
    sx, ex = grade(photos[0], COLORS["orange"], error)
    sy, ey = grade(photos[1], COLORS["blue"], error)
    x, y, start_marks = read_start(photos[2], error)
    curb, orange_edge, mouth, curb_marks = read_curb(photos[3], LETTERS[name], error)

    assert sx.lo > 0 and sy.lo > 0
    assert x.lo > 0 and y.lo > 0
    assert (curb - y).lo > 0
    hit = x + (sx / sy) * (curb - y)
    assert hit.hi < orange_edge.lo
    answer, controls = conclude(hit, mouth)

    bx, by, sx0, sy0 = x.milliform(), y.milliform(), sx.milliform(), sy.milliform()
    cy = curb.milliform()
    coarse_hit = [
        bx[0] + floor(Q((cy[0] - by[1]) * sx0[0], sy0[1])),
        bx[1] + ceil(Q((cy[1] - by[0]) * sx0[1], sy0[0])),
    ]
    result = {
        "answer": answer,
        "downhill_x": sx.values(),
        "downhill_y": sy.values(),
        "start_x": x.values(),
        "start_y": y.values(),
        "first_curb_y": curb.values(),
        "orange_edge_x": orange_edge.values(),
        "first_encounter_x": hit.values(),
        "remaining_from_orange_end_mm": float(
            (orange_edge.lo - hit.hi) * MILLIMETRES_PER_TILE
        ),
        "options": controls,
        "bounds_milliform": {
            "fall_x": sx.milliform(),
            "fall_y": sy.milliform(),
            "start_x": x.milliform(),
            "start_y": y.milliform(),
            "curb": curb.milliform(),
            "width": orange_edge.milliform(),
            "encounter": coarse_hit,
            "mouths": {
                key: [a.milliform(), b.milliform()] for key, (a, b) in mouth.items()
            },
        },
        "evidence": [ex, ey, start_marks, curb_marks],
    }
    if name == "base":
        assert sy.lo > sx.hi
        result["largest_axis_only_answer"] = conclude(x, mouth)[0]

    # Exact authored geometry is used only after the raw-source decisions.
    world = WORLDS[name]
    assert sx.contains(world.fall_x)
    assert sy.contains(world.fall_y)
    assert x.contains(world.start[0]) and y.contains(world.start[1])
    assert curb.contains(CURB) and orange_edge.contains(WIDTH)
    assert hit.contains(world.encounter())
    for item in world.mouths:
        assert mouth[item.letter][0].contains(item.edges[0])
        assert mouth[item.letter][1].contains(item.edges[1])
    return result


def decoded(path: Path, digest: str) -> np.ndarray:
    if sha(path.read_bytes()) != digest:
        raise ValueError("Source PNG differs from its Blender camera receipt.")
    with Image.open(path) as img:
        if img.size != SIZE:
            raise ValueError("Unexpected camera raster dimensions.")
        return np.array(img.convert("RGB"), dtype=np.int16)


def source(root: Path, geometry: Record, world: Record) -> Record:
    captures = {(row["variant"], row["view"]): row for row in world["captures"]}
    selected = original_images(root)
    readings = {}
    controls = {}
    base: list[np.ndarray] = []
    base_control_evidence: list[Record] = []
    for index, (state, expected) in enumerate(zip(WORLDS, EXPECTED, strict=True)):
        if index < 2:
            variant = "base" if index == 0 else "twin"
            ordered = selected[variant]
            if [item["view"] for item in ordered] != list(SOURCE):
                raise ValueError("The selected originals changed camera order.")
            paths = [root / entry["path"] for entry in ordered]
            digests = [captures[variant, role]["sha256"] for role in SOURCE]
        else:
            rows = [captures["base", index * 10 + role] for role in SOURCE]
            paths = [root / row["path"] for row in rows]
            digests = [row["sha256"] for row in rows]

        photos = [
            decoded(path, digest) for path, digest in zip(paths, digests, strict=True)
        ]
        pixel_radius = RELEASE_PIXEL_RADIUS if index == 0 else CONTROL_PIXEL_RADIUS
        observed = read_case(state, photos, pixel_radius)
        if (
            observed["answer"] != expected
            or expected != geometry["worlds"][state]["answer"]
        ):
            raise ValueError("Raw source and frozen exact geometry disagree.")
        readings[state] = observed | {"sha256": digests, "pixel_radius": pixel_radius}

        if index == 0:
            base = photos
            base_control_evidence = read_case(state, photos, CONTROL_PIXEL_RADIUS)[
                "evidence"
            ]
            continue
        diffs = []
        for role, (a, b) in enumerate(zip(base, photos, strict=True), 1):
            diff = np.max(np.abs(a - b), axis=2)
            pixels = int((diff != 0).sum())
            strong = int((diff > 8).sum())
            if role == index:
                if strong < 2000:
                    raise ValueError(f"Undetectable image change in {state}: {strong}.")
            elif strong > 16 or pixels > 32:
                raise ValueError(
                    f"A retained view differs at {state}/{role}: {pixels}, {strong}."
                )
            if (
                role != index
                and observed["evidence"][role - 1] != base_control_evidence[role - 1]
            ):
                raise ValueError(
                    f"A retained raw measurement differs at {state}/{role}."
                )
            diffs.append(
                {
                    "different_pixels": pixels,
                    "above_eight_levels": strong,
                    "peak": int(diff.max()),
                }
            )
        controls[state] = diffs

    return {
        "pixel_radius": RELEASE_PIXEL_RADIUS,
        "matched_control_pixel_radius": CONTROL_PIXEL_RADIUS,
        "native_matched_controls": controls,
        "readings": readings,
        "scope": (
            "Native orthographic photo measurements. Fits assume equal horizontal and vertical scale, "
            "independently level staffs, a single planar apron up to its four boundaries, "
            "and distinct jamb/label association in the reversed curb image."
        ),
    }

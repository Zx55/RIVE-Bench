"""Recover a common target from marked parallel RGB projections and trace the lips."""

from collections.abc import Iterable
from dataclasses import dataclass
from fractions import Fraction
from itertools import product
from math import ceil, floor, isqrt
from typing import Self, TypeAlias

from spatial_benchmark.dataset.authoring.spec import Record

COORDS: TypeAlias = list[int]
Annotations: TypeAlias = dict[str, Record]


@dataclass(frozen=True)
class Band:
    low: Fraction
    high: Fraction

    def __add__(self: Self, other: "Band") -> "Band":
        return Band(self.low + other.low, self.high + other.high)

    def __sub__(self: Self, other: "Band") -> "Band":
        return Band(self.low - other.high, self.high - other.low)

    def __mul__(self: Self, other: "Band") -> "Band":
        return Band.hull(a * b for a, b in product(self.extrema, other.extrema))

    def __truediv__(self: Self, other: "Band") -> "Band":
        if other.low <= 0 <= other.high:
            raise ValueError("Degenerate survey datum under this error allowance.")
        return Band.hull(a / b for a, b in product(self.extrema, other.extrema))

    @property
    def extrema(self: Self) -> tuple[Fraction, Fraction]:
        return self.low, self.high

    @staticmethod
    def point(value: int) -> "Band":
        return Band(Fraction(value), Fraction(value))

    @staticmethod
    def hull(values: Iterable[Fraction]) -> "Band":
        points = tuple(values)
        return Band(min(points), max(points))

    def square(self: Self) -> "Band":
        endpoints = self.low**2, self.high**2
        return Band(
            Fraction(0) if self.low <= 0 <= self.high else min(endpoints),
            max(endpoints),
        )

    def sqrt(self: Self) -> "Band":
        scale = 10**9
        low = isqrt((self.low.numerator * scale**2) // self.low.denominator)
        high = isqrt((self.high.numerator * scale**2) // self.high.denominator) + 1
        return Band(Fraction(low, scale), Fraction(high, scale))

    def intersect(self: Self, other: "Band") -> "Band":
        result = Band(max(self.low, other.low), min(self.high, other.high))
        if result.low > result.high:
            raise ValueError("Two independent image checks are inconsistent.")
        return result

    def json(self: Self) -> list[float]:
        return [round(float(x), 8) for x in self.extrema]


Point: TypeAlias = tuple[Band, Band]


def blend(left: Band, right: Band, t: Band) -> Band:
    return Band.hull(
        (1 - v) * a + v * b
        for a, b, v in product(left.extrema, right.extrema, t.extrema)
    )


def dot(a: Point, b: Point) -> Band:
    return a[0] * b[0] + a[1] * b[1]


def band(value: int, radius: int) -> Band:
    return Band(Fraction(value - radius), Fraction(value + radius))


class View:
    def __init__(
        self: Self, marks: dict[str, COORDS], radius: int, seam_extra: int
    ) -> None:
        self.marks = marks
        self.radius = radius
        self.seam_extra = seam_extra

    def pixel(self: Self, name: str) -> Point:
        x, y = self.marks[name]
        allowance = self.radius + (self.seam_extra if name.startswith("near.") else 0)
        return band(x, allowance), band(y, allowance)

    def calibrate(self: Self, point: Point) -> Point:
        a, b = self.pixel("datum.left"), self.pixel("datum.right")
        s = Band.point(8) / (b[0] - a[0])
        midpoint = Band.point(2)
        x0 = (a[0] + b[0]) / midpoint
        y0 = (a[1] + b[1]) / midpoint
        x, y = point
        return (x - x0) * s, (y0 - y) * s

    def register(self: Self, key: str) -> Point:
        return self.calibrate(self.pixel(key))

    def distance_scale(self: Self) -> Band:
        return Band.point(8) / (
            self.pixel("datum.right")[0] - self.pixel("datum.left")[0]
        )

    def tangent_fraction(self: Self) -> Band:
        left, right = self.pixel("frame.left")[0], self.pixel("frame.right")[0]
        target = self.pixel("target")[0]
        if not left.high < target.low < target.high < right.low:
            raise ValueError("The observed bead must stay between both survey marks.")
        return Band.hull(
            (u - a) / (b - a)
            for a, b, u in product(left.extrema, right.extrema, target.extrema)
        )


def reconstruct(views: list[View]) -> tuple[Band, Band, Band]:
    rows = []
    info = views[2]
    for label, panel in enumerate(views[:2], 1):
        a = info.pixel(f"frame.{label}.left")
        b = info.pixel(f"frame.{label}.right")
        d = (b[0] - a[0], b[1] - a[1])
        proportion = panel.tangent_fraction()
        p = (blend(a[0], b[0], proportion), blend(a[1], b[1], proportion))

        length = (d[0].square() + d[1].square()).sqrt() * info.distance_scale()
        photo_width = panel.pixel("frame.right")[0] - panel.pixel("frame.left")[0]
        height = (
            (panel.pixel("deck")[1] - panel.pixel("target")[1]) * length / photo_width
        )
        rows.append((d, p, height))

    (a, b), point1, h1 = rows[0]
    (c, d), point2, h2 = rows[1]

    def mid(iv: Band) -> Band:
        average = (iv.low + iv.high) / 2
        return Band(average, average)

    aa, bb, cc, dd = mid(a), mid(b), mid(c), mid(d)
    r = dot((aa, bb), (mid(point1[0]), mid(point1[1])))
    q = dot((cc, dd), (mid(point2[0]), mid(point2[1])))
    pivot = aa * dd - bb * cc
    x0, y0 = (r * dd - bb * q) / pivot, (aa * q - r * cc) / pivot
    u = dot((a, b), (point1[0] - x0, point1[1] - y0))
    v = dot((c, d), (point2[0] - x0, point2[1] - y0))
    det = a * d - b * c
    pixel_x, pixel_y = x0 + (u * d - b * v) / det, y0 + (a * v - u * c) / det
    x, y = info.calibrate((pixel_x, pixel_y))
    return x, y, h1.intersect(h2)


def classify(views: list[View], target: tuple[Band, Band, Band]) -> dict[str, dict]:
    plan, station_front, front, rear = views[3:]
    tx, ty, tz = target
    result = {}
    for station in "ABCD":
        sx, sy = plan.register(f"station.{station}")
        ex, sz = station_front.register(f"station.{station}")
        sx = sx.intersect(ex)
        tests = {}
        for kind, mouth in (("front", front), ("rear", rear)):
            for side in ("near", "far"):
                my = plan.register(f"face.{kind}.{side}")[1]
                if not sy.high < my.low < my.high < ty.low:
                    raise ValueError(
                        "Source bounds do not maintain station–mouth–target order."
                    )
                t = Band.hull(
                    (m - s) / (v - s)
                    for m, s, v in product(my.extrema, sy.extrema, ty.extrema)
                )
                x, z = blend(sx, tx, t), blend(sz, tz, t)
                ll, ur = (
                    mouth.register(f"{side}.lower_left"),
                    mouth.register(f"{side}.upper_right"),
                )
                limits = (x - ll[0], ur[0] - x, z - ll[1], ur[1] - z)
                for boundary, margin in zip(
                    ("left", "right", "bottom", "top"), limits, strict=True
                ):
                    tests[f"{kind}.{side}.{boundary}"] = margin
        upper = min(value.high for value in tests.values())
        lower = min(value.low for value in tests.values())
        nearest = min(
            tests, key=lambda key: tests[key].high if upper < 0 else tests[key].low
        )
        pass_lips = lower > 0
        robust = upper < 0 or pass_lips
        result[station] = {
            "accepted": pass_lips,
            "robust": robust,
            "nearest_face": nearest,
            "guaranteed_signed_margin_mm": round(
                float((lower if pass_lips else upper) * 1_000), 4
            ),
            "all_margins_m": {key: value.json() for key, value in tests.items()},
            "outward_margin_mm": [
                [floor(1000 * item.low), ceil(1000 * item.high)]
                for item in tests.values()
            ],
        }
    return result


def source_readout(
    annotations: Annotations, radius: int, seam_extra: int = 0
) -> Record:
    views = [
        View(annotations[str(k)]["marks"], radius, seam_extra) for k in range(1, 8)
    ]
    target = reconstruct(views)
    options = classify(views, target)
    return {
        "radius_px": radius,
        "near_trim_extra_px": seam_extra,
        "target_x_y_from_rail_ties_z_from_rail_level_m": [
            axis.json() for axis in target
        ],
        "answer": "".join(key for key, val in options.items() if val["accepted"])
        if all(val["robust"] for val in options.values())
        else "unresolved",
        "options": options,
    }

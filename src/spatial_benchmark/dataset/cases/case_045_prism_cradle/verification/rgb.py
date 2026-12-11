"""Read native RGB landmarks and bound their positions in each keyed frame."""

from dataclasses import dataclass
from fractions import Fraction as Q
from functools import cached_property
from itertools import combinations, product
from math import ceil, floor, hypot
from pathlib import Path
from typing import Self

import numpy as np
from PIL import Image

from spatial_benchmark.dataset.cases.case_045_prism_cradle.layout import (
    CORE,
    FIDUCIALS,
    PEG_PAIR,
    PHASES,
    PORTS,
    Record,
)

Point = tuple[float, float]
Band = tuple[Q, Q]
PointBand = tuple[Band, Band]
SCALE = 10
ANCHORS = ("red", "ivory", "black", "brass")


def span(lo: Q, hi: Q) -> Band:
    return (lo, hi)


def exact_span(value: float) -> Band:
    q = Q(str(value))
    return (q, q)


def uncertainty(value: float, radius: float) -> Band:
    q, r = Q(str(value)), Q(str(radius))
    return (q - r, q + r)


def add(a: Band, b: Band) -> Band:
    return (a[0] + b[0], a[1] + b[1])


def sub(a: Band, b: Band) -> Band:
    return (a[0] - b[1], a[1] - b[0])


def mul(a: Band, b: Band) -> Band:
    ends = [x * y for x, y in product(a, b)]
    return (min(ends), max(ends))


def div(a: Band, b: Band) -> Band:
    if b[0] <= 0 <= b[1]:
        raise ValueError("Unbounded chart inverse for the annotated pixel range.")
    return mul(a, (1 / b[1], 1 / b[0]))


def magnitude(value: Band) -> tuple[float, float]:
    low, high = map(float, value)
    return (
        0.0 if low <= 0 <= high else min(abs(low), abs(high)),
        max(abs(low), abs(high)),
    )


def widen(band: Band, margin_mm: float) -> Band:
    radius = Q(str(margin_mm))
    return (band[0] - radius, band[1] + radius)


def raster_mask(patch: np.ndarray, feature: str, mask: np.ndarray) -> np.ndarray:
    red, green, blue = patch.transpose(2, 0, 1)
    lum = (red + green + blue) / 3
    if feature == "red":
        return (red > 1.65 * green) & (red > 133) & (green > blue + 6)
    if feature == "black":
        return (lum < 99) & (abs(green - blue) < 23)
    if feature in ("brass", "brass_pair", "foot"):
        return (red > 137) & (green > 0.71 * red) & (green > 1.28 * blue)
    if feature == "ivory":
        return (red > 168) & (green > 170) & (blue > 146) & (abs(red - blue) < 66)
    if feature == "stripe":
        return (red > 113) & (green > 100) & (green > blue + 21) & (red < 1.28 * green)
    if feature == "spot":
        return (red > 195) & (red > green + 33) & (red > blue + 33)
    if feature in ("axis_ring", "cross"):
        return lum < np.median(lum[mask]) - (15 if feature == "axis_ring" else 18)
    if feature == "service_port":
        return (lum < 82) & (abs(green - blue) < 21)
    raise ValueError(f"Unknown RGB feature: {feature}")


def centroid(
    pixels: np.ndarray, expected: Point, radius: float, feature: str, limit: float
) -> Point:
    x, y = expected
    bounds = (
        max(0, floor(x - radius)),
        max(0, floor(y - radius)),
        min(pixels.shape[1], ceil(x + radius)),
        min(pixels.shape[0], ceil(y + radius)),
    )
    a, b, c, d = bounds
    yy, xx = np.mgrid[b:d, a:c]
    distance = np.hypot(xx + 0.5 - x, yy + 0.5 - y)
    aperture = distance <= radius
    mask = raster_mask(pixels[b:d, a:c], feature, aperture) & aperture
    if np.count_nonzero(mask) < 7:
        raise ValueError(f"Missing {feature} pixels at {expected}.")
    where = float(xx[mask].mean() + 0.5), float(yy[mask].mean() + 0.5)
    if hypot(where[0] - x, where[1] - y) > limit:
        raise ValueError(
            f"{feature} centroid {where} misses visibly reviewed region {expected}."
        )
    return tuple(round(value, 4) for value in where)


@dataclass(frozen=True)
class AffineChart:
    anchors: dict[str, Point]
    radius: int

    @cached_property
    def inverse_vertices(self: Self) -> list[list[tuple[Q, Q, Q, Q, Q, Q]]]:
        # Alternating determinants are multi-affine in uncertain pixel
        # ordinates. With a stable denominator sign, each inverse reading
        # is fractional-linear in each ordinate and hits its extrema at
        # vertices. A valid four-mark chart belongs to every triple chart.
        return [
            self._triple_vertices(anchor_set) for anchor_set in combinations(ANCHORS, 3)
        ]

    def _triple_vertices(
        self: Self, anchor_set: tuple[str, ...]
    ) -> list[tuple[Q, Q, Q, Q, Q, Q]]:
        bands = [
            uncertainty(axis, self.radius)
            for key in anchor_set
            for axis in self.anchors[key]
        ]
        (ox, oy), (ux, uy), (vx, vy) = [
            tuple(Q(str(axis)) for axis in FIDUCIALS[key]) for key in anchor_set
        ]
        result = []
        signs = set()
        for au, av, bu, bv, cu, cv in product(*bands):
            px, py = bu - au, bv - av
            qx, qy = cu - au, cv - av
            det = px * qy - py * qx
            if det == 0:
                raise ValueError(
                    "Calibration becomes singular inside the anchor bands."
                )
            signs.add(det > 0)
            a = ((ux - ox) * qy - (vx - ox) * py) / det
            b = ((vx - ox) * px - (ux - ox) * qx) / det
            c = ((uy - oy) * qy - (vy - oy) * py) / det
            d = ((vy - oy) * px - (uy - oy) * qx) / det
            result.append((a, b, ox - a * au - b * av, c, d, oy - c * au - d * av))
        if len(signs) != 1:
            raise ValueError("Calibration handedness changes within the anchor bands.")
        return result

    def map_box(self: Self, xy: PointBand, delta: bool) -> PointBand:
        bounds = []
        for matrix_vertices in self.inverse_vertices:
            x_vals, y_vals = [], []
            for u, v in product(*xy):
                for a, b, offx, c, d, offy in matrix_vertices:
                    x_vals.append(a * u + b * v + (0 if delta else offx))
                    y_vals.append(c * u + d * v + (0 if delta else offy))
            bounds.append(((min(x_vals), max(x_vals)), (min(y_vals), max(y_vals))))
        result = tuple(
            (max(row[i][0] for row in bounds), min(row[i][1] for row in bounds))
            for i in range(2)
        )
        if any(lo > hi for lo, hi in result):
            raise ValueError("The four photographed survey marks have no common chart.")
        return result

    def in_chart(self: Self, target: Point, extra: float = 0.0) -> PointBand:
        box = tuple(uncertainty(axis, self.radius + extra) for axis in target)
        return self.map_box(box, False)

    def vector_in_chart(
        self: Self, first: Point, last: Point, extra: float = 0.0
    ) -> PointBand:
        box = tuple(
            sub(
                uncertainty(b, self.radius + extra), uncertainty(a, self.radius + extra)
            )
            for a, b in zip(first, last, strict=True)
        )
        return self.map_box(box, True)


def chart(
    pixels: np.ndarray, findings: Record, ppm: float, tolerance: int
) -> AffineChart:
    detected = {
        key: centroid(pixels, point, 5.3 * ppm, key, 2.8)
        for key, point in findings.items()
    }
    result = AffineChart(detected, tolerance)
    for key, position in (("brass", FIDUCIALS["brass"]), ("brass_pair", PEG_PAIR)):
        if not finite_match(result.in_chart(detected[key], 1.0), position):
            raise ValueError(
                "Photographed double brass pin disagrees with the handed calibration."
            )
    return result


def finite_match(bands: PointBand, point: Point) -> bool:
    return all(
        a <= Q(str(value)) <= b for (a, b), value in zip(bands, point, strict=True)
    )


def rounded(bands: PointBand) -> list[list[int]]:
    return [[floor(lo * SCALE), ceil(hi * SCALE)] for lo, hi in bands]


def number_band(raw: tuple[float, float]) -> Band:
    return Q(str(raw[0])), Q(str(raw[1]))


def trace_width(a: Band, b: Band) -> tuple[float, float]:
    x, y = magnitude(a), magnitude(b)
    return hypot(x[0], y[0]), hypot(x[1], y[1])


def orientation(
    points: list[Point],
    plane: list[Point],
    actual: list[Point],
    chart_: AffineChart,
    source: PointBand,
) -> tuple[list[int], list[tuple[float, float]], Record]:
    flat_points = [
        tuple(
            round(m + p - h, 4) for m, p, h in zip(center, shadow, upper, strict=True)
        )
        for center, shadow, upper in zip(points, plane, actual, strict=True)
    ]
    midpoint = tuple(sum(p[i] for p in flat_points) / len(flat_points) for i in (0, 1))
    stripe_offset = tuple(
        sub(a, b) for a, b in zip(chart_.in_chart(midpoint, 2.0), source, strict=True)
    )
    signs = []
    for a, b in stripe_offset:
        if a <= 0 <= b:
            raise ValueError(
                "The near edge of a striped wedge is ambiguous over the RGB band."
            )
        signs.append(1 if a > 0 else -1)

    # Both stripe endpoints are on one machined edge and lie at the same height.
    # A normal to that edge gives the signed direction. Absolute dot-to-peg
    # ordinates are separate from the edge direction estimate.
    tangent = chart_.vector_in_chart(flat_points[0], flat_points[-1], 1.0)
    span_lo, span_hi = trace_width(*tangent)
    if span_lo < 15:
        raise ValueError("The end stripes do not metrically establish a wedge axis.")
    magnitudes = [
        (magnitude(other)[0] / span_hi, min(1.0, magnitude(other)[1] / span_lo))
        for other in reversed(tangent)
    ]
    return (
        signs,
        magnitudes,
        {
            "stripe_centroids_px": points,
            "level_corrected_px": flat_points,
            "edge_tangent_mm_bounds": [[float(v) for v in band] for band in tangent],
        },
    )


def optical_read(
    bank_img: np.ndarray,
    card_img: np.ndarray,
    bank: Record,
    card: Record,
    tolerance: int,
) -> Record:
    bank_px, card_px = bank["bank_pixel_witness"], card["receiver_pixel_witness"]
    bank_ppm, card_ppm = [
        row["size_px"][0] / row["camera_view_volume"]["ortho_width_mm"]
        for row in (bank, card)
    ]
    bank_chart = chart(bank_img, bank_px["mark_xyz"], bank_ppm, tolerance)
    card_chart = chart(card_img, card_px["mark_xyz"], card_ppm, tolerance)
    port_centers = {
        name: centroid(
            card_img, card_px["bench_datums"][name], 8.1 * card_ppm, "axis_ring", 2.7
        )
        for name in PORTS
    }
    port_bands = {
        name: card_chart.in_chart(raw, 0.8) for name, raw in port_centers.items()
    }
    main = centroid(card_img, card_px["spot_main_xyz"], 5.8 * card_ppm, "spot", 2.5)
    ref = centroid(card_img, card_px["spot_reference_xyz"], 5.8 * card_ppm, "spot", 2.5)
    reference_cross = centroid(
        card_img,
        card_px["bench_datums"]["reference_cross"],
        6.0 * card_ppm,
        "cross",
        2.3,
    )
    deviation_length = trace_width(
        *card_chart.vector_in_chart(reference_cross, ref, 0.6)
    )
    if not 35 < deviation_length[0] < deviation_length[1] < 79:
        raise ValueError(f"Reference displacement ambiguous: {deviation_length}.")

    allowed, deviation, readings = [], {}, {}
    observed = card_chart.in_chart(main, 0.8)
    for name in PORTS:
        expected = bank_px["stripe_xyz"][name]
        points = [
            centroid(bank_img, point, 3.1 * bank_ppm, "stripe", 2.8)
            for point in expected
        ]
        direction, axes, observation = orientation(
            points,
            bank_px["stripe_plane_xyz"][name],
            expected,
            bank_chart,
            port_bands[name],
        )
        components = []
        for sign, interval in zip(direction, axes, strict=True):
            a, b = mul(number_band(interval), number_band(deviation_length))
            pair = (a, b) if sign > 0 else (-b, -a)
            components.append(widen(pair, 0.35))
        delta = tuple(components)
        deviation[name] = rounded(delta)
        predicted = tuple(
            add(a, b) for a, b in zip(port_bands[name], delta, strict=True)
        )
        overlap = all(
            max(a, c) <= min(b, d)
            for (a, b), (c, d) in zip(predicted, observed, strict=True)
        )
        if overlap:
            allowed.append(name)
        readings[name] = observation | {
            "sign_direction": direction,
            "projected_spot": rounded(predicted),
        }

    return {
        "bank_key_centroids_px": bank_chart.anchors,
        "card_key_centroids_px": card_chart.anchors,
        "no_shift_port_centroids_px": port_centers,
        "main_spot_centroid_px": main,
        "reference_cross_centroid_px": reference_cross,
        "reference_spot_centroid_px": ref,
        "reference_shift_mm": [round(a, 4) for a in deviation_length],
        "input": {name: rounded(v) for name, v in port_bands.items()},
        "deviation": deviation,
        "observed": rounded(observed),
        "per_wedge": readings,
        "allowed_ports": allowed,
    }


def triangle_determinant(first: Point, second: Point, third: Point) -> float:
    ax, ay = first
    bx, by = second
    cx, cy = third
    return (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)


def exact_triangle(triangle: list[Point]) -> list[Point]:
    order = (
        triangle
        if triangle_determinant(*triangle) > 0
        else [triangle[0], triangle[2], triangle[1]]
    )
    if triangle_determinant(*order) <= 0:
        raise ValueError("Degenerate support triangle.")
    return order


def cradle_read(pixels: np.ndarray, row: Record, tolerance: int) -> Record:
    result = {}
    ppm = row["size_px"][0] / row["camera_view_volume"]["ortho_width_mm"]
    for letter, fixture in row["cradle_pixel_witness"].items():
        chart_ = chart(pixels, fixture["mark_xyz"], ppm, tolerance)
        ports = {
            name: centroid(pixels, xy, 6.0 * ppm, "service_port", 2.1)
            for name, xy in fixture["port_xyz"].items()
        }
        feet = [
            centroid(pixels, xy, 12.6 * ppm, "foot", 2.2) for xy in fixture["foot_xyz"]
        ]
        world_ccw = exact_triangle(
            [
                tuple(float(sum(band) / 2) for band in chart_.in_chart(point))
                for point in feet
            ]
        )
        CCW = triangle_determinant(*feet) < 0
        feet = feet if CCW else [feet[0], feet[2], feet[1]]
        if len(world_ccw) != 3:
            raise ValueError("Three distinct bronze foot centers are required.")
        result[letter] = {
            "key_centroids_px": chart_.anchors,
            "port_centroids_px": ports,
            "foot_centroids_px": feet,
            "port": {
                name: rounded(chart_.in_chart(point, 0.7))
                for name, point in ports.items()
            },
            "feet": [rounded(chart_.in_chart(point, 0.8)) for point in feet],
        }
    return result


def read_packet(
    paths: dict[int, Path], findings: dict[int, Record], tolerance: int
) -> Record:
    if sorted(paths) != list(CORE):
        raise ValueError("Use all seven genuine core originals in the declared order.")
    pictures = {
        role: np.asarray(Image.open(path).convert("RGB"), dtype=np.int16)
        for role, path in paths.items()
    }
    optical = {
        phase: optical_read(
            pictures[bank], pictures[card], findings[bank], findings[card], tolerance
        )
        for phase, bank, card in zip(PHASES, (1, 3), (2, 4), strict=True)
    }
    ports = [
        p
        for p in PORTS
        if all(p in optical[phase]["allowed_ports"] for phase in PHASES)
    ]
    if len(ports) != 1:
        raise ValueError(f"The two photographed optical bands admit {ports}.")
    return {
        "pixel_uncertainty": tolerance,
        "length_unit": "0.1 mm",
        "optics": optical,
        "active": ports[0],
        "cradles": cradle_read(pictures[5], findings[5], tolerance)
        | cradle_read(pictures[6], findings[6], tolerance),
        "clearance": clearance_read(pictures[8], findings[8], tolerance),
    }


def clearance_read(pixels: np.ndarray, witness: Record, tolerance: int) -> Record:
    actual = {
        key: centroid(pixels, point, 10, "red", 4)
        for key, point in witness["clearance_pixels"].items()
    }
    x = {key: uncertainty(p[0], tolerance) for key, p in actual.items()}
    unit = div(exact_span(200), sub(x["scale_b"], x["scale_a"]))
    shift = sub(x["chosen"], x["slide_zero"])
    collar = mul(sub(x["collar_right"], x["collar_left"]), exact_span(0.5))
    options = {}
    for letter in "ABCD":
        left, right = (x[f"{letter}_{side}"] for side in ("left", "right"))
        bore = mul(sub(right, left), exact_span(0.5))
        stock_offset = sub(mul(add(left, right), exact_span(0.5)), x[f"{letter}_zero"])
        full = mul(add(stock_offset, shift), unit)
        radius = mul(bore, unit)
        extent = mul(collar, unit)
        options[letter] = {
            "offset": [floor(full[0] * SCALE), ceil(full[1] * SCALE)],
            "collar": [floor(extent[0] * SCALE), ceil(extent[1] * SCALE)],
            "bore": [floor(radius[0] * SCALE), ceil(radius[1] * SCALE)],
        }
    return {"centroids": actual, "options": options}

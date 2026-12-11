"""Bound a reflected similarity and the resulting four distance comparisons."""

from fractions import Fraction
from itertools import combinations, permutations, product
from math import ceil, floor, sqrt
from typing import TypeAlias

from spatial_benchmark.dataset.authoring.spec import Record

Point: TypeAlias = tuple[Fraction, Fraction]
Band: TypeAlias = tuple[Fraction, Fraction]
Box: TypeAlias = tuple[Band, Band]
Edge: TypeAlias = tuple[int, int]


def add(a: Band, b: Band) -> Band:
    return a[0] + b[0], a[1] + b[1]


def subtract(a: Band, b: Band) -> Band:
    return a[0] - b[1], a[1] - b[0]


def multiply(a: Band, b: Band) -> Band:
    products = tuple(x * y for x, y in product(a, b))
    return min(products), max(products)


def divide(a: Band, b: Band) -> Band:
    if b[0] <= 0 <= b[1]:
        raise ValueError("The RGB boxes admit degenerate footprint registration.")
    return multiply(a, (1 / b[1], 1 / b[0]))


def square(a: Band) -> Band:
    ends = a[0] ** 2, a[1] ** 2
    return Fraction(0) if a[0] <= 0 <= a[1] else min(ends), max(ends)


def box(point: Point, radius: int) -> Box:
    return (point[0] - radius, point[0] + radius), (
        point[1] - radius,
        point[1] + radius,
    )


def delta(a: Box, b: Box) -> Box:
    return subtract(a[0], b[0]), subtract(a[1], b[1])


def squared_distance(a: Box, b: Box) -> Band:
    x, y = delta(a, b)
    return add(square(x), square(y))


def cross(a: Box, b: Box) -> Band:
    return subtract(multiply(a[0], b[1]), multiply(a[1], b[0]))


def rank_edges(centers: list[Box]) -> tuple[list[Edge], dict[Edge, Band]]:
    intervals = {
        (i, j): squared_distance(centers[i], centers[j])
        for i, j in combinations(range(3), 2)
    }
    ordered = sorted(intervals, key=lambda edge: intervals[edge][0])
    for left, right in zip(ordered, ordered[1:]):
        if intervals[left][1] >= intervals[right][0]:
            raise ValueError("The RGB center uncertainty does not resolve edge rank.")
    return ordered, intervals


def register(
    source_triangle: list[Box], table_triangle: list[Box]
) -> tuple[tuple[int, int, int], Record]:
    src_edges, src_distance = rank_edges(source_triangle)
    dst_edges, dst_distance = rank_edges(table_triangle)
    # A similarity preserves edge rank and normalized lengths, including after reflection.
    for sr, dr in zip(src_edges[:-1], dst_edges[:-1], strict=True):
        src_ratio = divide(src_distance[sr], src_distance[src_edges[-1]])
        dst_ratio = divide(dst_distance[dr], dst_distance[dst_edges[-1]])
        if not max(src_ratio[0], dst_ratio[0]) <= min(src_ratio[1], dst_ratio[1]):
            raise ValueError("The two observed triangles cannot be the same footprint.")

    rejected = []
    surviving = []
    for perm in permutations(range(3)):
        for rank, ((i, j), expected) in enumerate(
            zip(src_edges, dst_edges, strict=True)
        ):
            observed = min(perm[i], perm[j]), max(perm[i], perm[j])
            if observed != expected:
                rejected.append(
                    {
                        "permutation": list(perm),
                        "rank_violated": rank + 1,
                        "required_table_edge": list(expected),
                        "actual_table_edge": list(observed),
                    }
                )
                break
        else:
            surviving.append(perm)
    if len(surviving) != 1:
        raise ValueError("The footprint correspondence is ambiguous.")

    return surviving[0], {
        "accepted_mapping": list(surviving[0]),
        "rejected_mappings": rejected,
        "underside_edge_squared_px": [
            interval(src_distance[edge]) for edge in src_edges
        ],
        "table_edge_squared_px": [interval(dst_distance[edge]) for edge in dst_edges],
        "underside_edges_in_ascending_order": [list(edge) for edge in src_edges],
        "table_edges_in_ascending_order": [list(edge) for edge in dst_edges],
    }


def solve_pair(src: list[Box], dst: list[Box], clasp: Box, i: int, j: int) -> Box:
    axis = delta(src[j], src[i])
    q = delta(clasp, src[i])
    table_axis = delta(dst[j], dst[i])
    denom = add(square(axis[0]), square(axis[1]))
    axial = divide(add(multiply(q[0], axis[0]), multiply(q[1], axis[1])), denom)
    lateral = divide(cross(axis, q), denom)
    # Opposite chart handedness reverses the component normal to the baseline.
    tx, ty = table_axis
    return (
        add(dst[i][0], add(multiply(axial, tx), multiply(lateral, ty))),
        add(dst[i][1], subtract(multiply(axial, ty), multiply(lateral, tx))),
    )


def intersecting_pose(src: list[Box], dst: list[Box], clasp: Box) -> tuple[Box, Record]:
    a, b, c = src
    x, y, z = dst
    d_src = cross(delta(b, a), delta(c, a))
    d_dst = cross(delta(y, x), delta(z, x))
    if multiply(d_src, d_dst)[1] >= 0:
        raise ValueError("The observed chart does not certify opposite handedness.")

    all_bounds = [
        solve_pair(src, dst, clasp, i, j) for i, j in combinations(range(3), 2)
    ]
    x_band = minmax_intersection([band[0] for band in all_bounds])
    y_band = minmax_intersection([band[1] for band in all_bounds])
    return (x_band, y_band), {
        "underside_oriented_area_doubled_px": interval(d_src),
        "table_oriented_area_doubled_px": interval(d_dst),
        "clasp_table_box_from_each_baseline_px": [
            [interval(part) for part in bounds] for bounds in all_bounds
        ],
    }


def minmax_intersection(bands: list[Band]) -> Band:
    low, high = max(band[0] for band in bands), min(band[1] for band in bands)
    if high < low:
        raise ValueError("The independent footprint baselines contradict one another.")
    return low, high


def interval(band: Band) -> list[float]:
    return [float(value) for value in band]


def outward(band: Band) -> list[int]:
    return [floor(1000 * band[0]), ceil(1000 * band[1])]


def transfer(
    table: list[Point],
    underside: list[Point],
    ring: Point,
    pots: dict[str, Point],
    diameters: tuple[list[Fraction], list[Fraction]],
    pad: int,
) -> Record:
    marks = [box(center, pad) for center in table]
    feet = [box(center, pad) for center in underside]
    candidates = {key: box(center, pad) for key, center in pots.items()}

    map_feet, mapping = register(feet, marks)
    paired_marks = [marks[i] for i in map_feet]
    target, orientation = intersecting_pose(feet, paired_marks, box(ring, pad))
    mark_sizes, foot_sizes = diameters
    radial_scale = [
        divide(
            (mark_sizes[j] - 3, mark_sizes[j] + 3),
            (foot_sizes[i] - 3, foot_sizes[i] + 3),
        )
        for i, j in enumerate(map_feet)
    ]
    shared_shape = square(minmax_intersection(radial_scale))
    _, source = rank_edges(feet)
    _, dest = rank_edges(marks)
    geometric_scales = []
    for i, j in combinations(range(3), 2):
        target_edge = min(map_feet[i], map_feet[j]), max(map_feet[i], map_feet[j])
        geometric_scales.append(divide(dest[target_edge], source[i, j]))
    shared = minmax_intersection([shared_shape, *geometric_scales])

    distances = {
        key: squared_distance(target, region) for key, region in candidates.items()
    }
    winner = min(distances, key=lambda name: distances[name][1])
    bands_px = {
        key: [sqrt(float(low)), sqrt(float(high))]
        for key, (low, high) in distances.items()
    }
    margin = (
        min(values[0] for key, values in bands_px.items() if key != winner)
        - bands_px[winner][1]
    )
    if margin <= 0:
        raise ValueError(
            "The nearest pot is ambiguous within the original-image uncertainty."
        )

    return {
        "answer": winner,
        "ranked_footprint": mapping,
        "chart_transfer": orientation,
        "squared_scale_from_diameters_and_edges": interval(shared),
        "target_region_px": [interval(column) for column in target],
        "target_box_in_1000ths_px": [outward(column) for column in target],
        "pot_boxes_in_1000ths_px": {
            key: [outward(column) for column in region]
            for key, region in candidates.items()
        },
        "distance_bands_px": bands_px,
        "min_winner_gap_px": margin,
        "center_uncertainty_px": pad,
    }

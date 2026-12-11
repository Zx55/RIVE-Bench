"""Read registered plate, hinge, bar and tip measurements from RGB pixels."""

from fractions import Fraction as Q
from itertools import product
from math import ceil, floor, hypot
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import find_objects, label

from spatial_benchmark.dataset.cases.case_041_contact_die.geometry import (
    IDENTITY,
    TURN,
    compose,
)

# Colorimetry identifies visible instrumentation, independent of the camera
# receipt and the hidden die state. Four matching corner pins surround each face.
RGB = {
    "amber": (248, 144, 40),
    "teal": (31, 211, 191),
    "cream": (226, 212, 175),
    "brass": (240, 181, 41),
    "joint": (194, 216, 203),
    "probe": (134, 192, 227),
    "xp": (181, 149, 225),
    "xn": (196, 181, 239),
    "yn": (139, 218, 234),
    "yp": (115, 184, 239),
    "roof": (214, 144, 139),
    "east": (209, 126, 196),
}
SCALE = 1000  # integer micrometers in the proof
FACE_HALF = Q(272, 10)  # 54.4 mm between visible registration marks
BED_KEY = (
    (Q(54, 100), -Q(41, 100)),
    (-Q(41, 100), Q(54, 100)),
    (-Q(53, 100), -Q(53, 100)),
)
FACE_CHARTS = {
    "yn": (1, -1, (0, 1, 2, 3)),
    "yp": (1, 1, (2, 3, 0, 1)),
    "xn": (0, -1, (2, 3, 0, 1)),
    "xp": (0, 1, (0, 1, 2, 3)),
    "east": (0, 1, (0, 1, 2, 3)),
    "roof": (2, 1, (0, 1, 2, 3)),
}
OPTIONS = "ABCD"


def image(path: Path) -> np.ndarray:
    with Image.open(path) as frame:
        return np.asarray(frame.convert("RGB"), dtype=np.int16)


def mask(pixels: np.ndarray, color: str) -> np.ndarray:
    return np.max(np.abs(pixels - RGB[color]), axis=2) <= 2


def components(pixels: np.ndarray, color: str, minimum: int) -> list[dict]:
    connected, _ = label(mask(pixels, color))
    found = []
    for key, (rows, cols) in enumerate(find_objects(connected), 1):
        y, x = np.where(connected[rows, cols] == key)
        if x.size >= minimum:
            p = (
                Q(cols.start) + Q(int(x.sum()), int(x.size)) + Q(1, 2),
                Q(rows.start) + Q(int(y.sum()), int(x.size)) + Q(1, 2),
            )
            found.append(
                {
                    "p": p,
                    "extent": (cols.stop - cols.start, rows.stop - rows.start),
                    "count": int(x.size),
                }
            )
    return found


def diff(a, b):
    return (a[0] - b[0], a[1] - b[1])


def cross(a, b):
    return a[0] * b[1] - a[1] * b[0]


def to_chart(corners, point, half=FACE_HALF):
    origin, up, right = corners
    a, b, p = diff(right, origin), diff(up, origin), diff(point, origin)
    area = cross(a, b)
    return (2 * half * cross(p, b) / area - half, 2 * half * cross(a, p) / area - half)


def to_bed(keys, pt):
    p, q, r = keys
    u, v = diff(p, r), diff(q, r)
    shift = diff(pt, r)
    a = cross(shift, v) / cross(u, v)
    b = cross(u, shift) / cross(u, v)
    k1, k2, k0 = BED_KEY
    return tuple(k0[i] + a * (k1[i] - k0[i]) + b * (k2[i] - k0[i]) for i in (0, 1))


def pixel_on_bed(keys, pt):
    first, second, third = BED_KEY
    u, v = diff(first, third), diff(second, third)
    shift = diff(pt, third)
    a = cross(shift, v) / cross(u, v)
    b = cross(u, shift) / cross(u, v)
    return tuple(
        keys[2][i] + a * (keys[0][i] - keys[2][i]) + b * (keys[1][i] - keys[2][i])
        for i in (0, 1)
    )


def outward(seq):
    data = list(seq)
    return [floor(SCALE * min(data)), ceil(SCALE * max(data))]


def digits(pair):
    return [round(float(x), 4) for x in pair]


def bands(register, measurement, px, calibrated_half=FACE_HALF):
    vertices = []
    sign = None
    # The numerator and denominator are affine in each single measured
    # coordinate. The denominator has a single sign over the box. This gives
    # exact extrema at endpoint vertices, including independent pin error.
    for shifts in product((-px, px), repeat=8):
        pts = tuple(
            tuple(value + shifts[2 * i + j] for j, value in enumerate(p))
            for i, p in enumerate((*register, measurement))
        )
        a, b, c, p = pts
        direction = cross(diff(c, a), diff(b, a)) > 0
        if sign is None:
            sign = direction
        if sign != direction:
            raise ValueError("Chart frame handedness is unsettled.")
        vertices.append(to_chart((a, b, c), p, calibrated_half))
    return [outward(q) for q in zip(*vertices, strict=True)]


def radius_band(corners, extent, px):
    """Interval of actual disk radius from tangent-plane projected disk support."""
    origin, up, right = corners
    lengths = []
    for axis, span in enumerate(extent):
        u = float(right[axis] - origin[axis])
        v = float(up[axis] - origin[axis])
        lo = hypot(max(abs(u) - 2 * px, 0), max(abs(v) - 2 * px, 0)) / (
            2 * float(FACE_HALF)
        )
        hi = hypot(abs(u) + 2 * px, abs(v) + 2 * px) / (2 * float(FACE_HALF))
        if lo > 0:
            lengths.append(((span / 2 - px - 1) / hi, (span / 2 + px + 1) / lo))
    return [
        max(1, floor(SCALE * max(x for x, _ in lengths))),
        ceil(SCALE * min(y for _, y in lengths)),
    ]


def chart_corners(pixels, name):
    dots = components(pixels, name, 20)
    if len(dots) != 4:
        raise ValueError(
            f"Expected four identified '{name}' corner pins, got {len(dots)}."
        )
    if name == "roof":
        # Top plane, southwest is the lowest-x pin. The northwest pin is
        # highest in the photo and the southeast pin lowest.
        points = sorted((node["p"] for node in dots), key=lambda p: p[0])
        return (
            points[0],
            min(points, key=lambda p: p[1]),
            max(points, key=lambda p: p[1]),
            points[-1],
        )
    left, right = (
        sorted(dots, key=lambda rec: rec["p"][0])[:2],
        sorted(dots, key=lambda rec: rec["p"][0])[2:],
    )
    ordered = [
        part["p"]
        for group in (left, right)
        for part in sorted(group, key=lambda n: -n["p"][1])
    ]
    return tuple(ordered[i] for i in FACE_CHARTS[name][2])


def chart(pixels, name, color, px):
    corner = chart_corners(pixels, name)
    # The upper left east-comb pin is partially behind its registration
    # bracket. Keep it independent and fit the three unobstructed pins.
    if name == "east":
        o, _, r, d = corner
        u = tuple(o[i] + d[i] - r[i] for i in (0, 1))
        if max(abs(u[i] - corner[1][i]) for i in (0, 1)) > 2 * px:
            raise ValueError(
                "East comb check pin falls outside affine camera registration."
            )
        fit = (r, d, o)
    else:
        fit = corner[:3]
        p = to_chart(fit, corner[3])
        if max(abs(float(q - FACE_HALF)) for q in p) > 0.36:
            raise ValueError(f"{name} fourth corner fails the affine check.")
    fixed, sign, _ = FACE_CHARTS[name]
    candidates = []
    for rec in components(pixels, color, 50):
        rel = to_chart(fit, rec["p"])
        if not all(abs(x) < 26 for x in rel):
            continue
        fitted = bands(fit, rec["p"], px)
        if name == "east":
            fitted[0] = negate(fitted[0])
            rel = (-rel[0], rel[1])
        rad = radius_band(fit, rec["extent"], px)
        if rad[0] > rad[1]:
            raise ValueError("The two disk silhouettes have incompatible radius bands.")
        point = fitted[:]
        point.insert(fixed, [sign * 30000, sign * 30000])
        candidates.append(
            {
                "coord": point,
                "radius": rad,
                "nominal": digits(rel),
                "pixel": digits(rec["p"]),
                "extent_px": list(rec["extent"]),
                "axis": fixed,
                "sign": sign,
            }
        )
    return {"pins_px": list(map(digits, corner)), "members": candidates}


def negate(b):
    return [-b[1], -b[0]]


def bed_anchors(pixels, count):
    clusters = {sw: components(pixels, sw, 80) for sw in ("amber", "teal", "cream")}
    if not all(len(n) == count for n in clusters.values()):
        raise ValueError("The keyed survey references are incomplete.")
    return [
        tuple(sorted(clusters[sw], key=lambda n: -n["p"][1])[k]["p"] for sw in clusters)
        for k in range(count)
    ]


def directional_box(pixels, keys, rect, test):
    def patch(p, q):
        corners = [pixel_on_bed(keys, (x, y)) for x, y in product(p, q)]
        span = list(zip(*corners, strict=True))
        x, y = [slice(max(0, floor(min(row))), ceil(max(row))) for row in span]
        return pixels[y, x]

    region = patch(*rect)
    return float(np.mean(test(region)))


def joined_graph(pixels, px):
    start, dock = bed_anchors(pixels, 2)
    dl = to_bed(start, dock[2])
    if not all(abs(float(dl[i] - BED_KEY[2][i] - 3)) < 0.035 for i in (0, 1)):
        raise ValueError(
            "Dock datums do not agree with the three-step calibrated grid."
        )
    joints = []
    cues = []
    joint_mask = mask(pixels, "joint")
    # Sample only the middle of each possible grid seam. A half-width of
    # 1/8 pitch covers pin heads and edge anti-aliasing without reaching a
    # neighbor. All 24 checks retain the full measurement record.
    for x, y in product(range(4), repeat=2):
        for dx, dy in ((1, 0), (0, 1)):
            if x + dx >= 4 or y + dy >= 4:
                continue
            u, v = x + Q(dx, 2), y + Q(dy, 2)
            area = 72
            center = pixel_on_bed(start, (u, v))
            score = []
            for offset in (-px, 0, px):
                a, b = round(center[0]) + offset, round(center[1]) + offset
                section = joint_mask[b - 36 : b + 36, a - 36 : a + 36]
                score.append(float(np.sum(section)) / area)
            joined = min(score) > 2
            if not joined and max(score) > 0.5:
                raise ValueError("A hinge is ambiguous at widened pixel tolerance.")
            edge = [4 * y + x, 4 * (y + dy) + x + dx]
            if joined:
                joints.append(edge)
            cues.append(
                {
                    "edge": edge,
                    "pixel": digits(center),
                    "joint_counts_per_span": list(map(lambda x: round(x, 3), score)),
                    "joined": joined,
                }
            )
    if len(joints) != 12:
        raise ValueError("Two six-edge channels are required.")
    return {
        "edges": joints,
        "joint_pixels": cues,
        "start": list(map(digits, start)),
        "dock": list(map(digits, dock)),
    }


def gate(pixels, px):
    (keys,) = bed_anchors(pixels, 1)

    # In the keyed chart every outlet is tested just beyond its hinge.
    # The in-service machined bar is warm steel against a slate/green bed.
    # Both available outlet regions are tested symmetrically.
    def warm(section):
        r, g, b = np.moveaxis(section, -1, 0)
        return (r > 180) & (r - g > 18) & (g - b > 15) & (b > 120)

    cores = [
        ((Q(59, 100), Q(66, 100)), (-Q(29, 100), Q(29, 100))),
        ((-Q(29, 100), Q(29, 100)), (Q(59, 100), Q(66, 100))),
    ]
    hues = [directional_box(pixels, keys, rect, warm) for rect in cores]
    index = max(range(2), key=hues.__getitem__)
    if hues[index] < 0.8 or hues[1 - index] > 0.1:
        raise ValueError("The mounted crossbar orientation remains unresolved.")
    cross_axis = index
    # A line through the center of the bar gives its normal-direction footprint
    # directly in the same registered photograph. Include the annotation error.
    coords = []
    for k in range(45, 81):
        pt = [Q(0), Q(0)]
        pt[cross_axis] = Q(k, 100)
        a, b = map(round, pixel_on_bed(keys, tuple(pt)))
        if np.mean(warm(pixels[b - 1 : b + 2, a - 1 : a + 2])) > 0.65:
            coords.append(k)
    if not coords or coords != list(range(min(coords), max(coords) + 1)):
        raise ValueError(
            "The crossbar's normal footprint is not a single visible band."
        )
    # Includes image fit uncertainty, sampling grid, and 60 mm pitch.
    margin = ceil(60 * 1000 * px / 600) + 800
    footprint = [min(coords) * 600 - margin, max(coords) * 600 + margin]
    blocked_outer_solid = [min(coords) * 600 + margin, max(coords) * 600 - margin]
    if min(footprint) <= 30000 or blocked_outer_solid[0] >= blocked_outer_solid[1]:
        raise ValueError("The gate footprint does not prove clearance and blocking.")
    return {
        "blocked_cell": 1 if index == 0 else 4,
        "keys": list(map(digits, keys)),
        "warm_fraction": list(map(lambda x: round(x, 4), hues)),
        "footprint_um": footprint,
        "confirmed_solid_um": blocked_outer_solid,
        "mounted_crossbar_solid_raised": True,
    }


def open_route(edges, block):
    route = []
    previous = cell = 0
    frame = IDENTITY
    while cell != 15:
        destinations = [b if a == cell else a for a, b in edges if cell in (a, b)]
        allowed = [
            n for n in destinations if n != previous and (cell != 0 or n != block)
        ]
        if len(allowed) != 1 or len(route) >= 15:
            raise ValueError("Open graph has a fork, cycle, or a dead end.")
        (successor,) = allowed
        word = {1: "E", 4: "N"}[successor - cell]
        frame = compose(TURN[word], frame)
        route.append(successor)
        previous, cell = cell, successor
    return route, frame


def read_keeper(pixels: np.ndarray, px: int) -> dict:
    (anchors,) = bed_anchors(pixels, 1)
    (active,) = components(pixels, "probe", 80)
    (x, y) = active["p"]
    readings = []
    for shifts in product((-px, px), repeat=8):
        corrected = [
            tuple(v + shifts[2 * i + j] for j, v in enumerate(p))
            for i, p in enumerate((*anchors, (x, y)))
        ]
        readings.append(to_bed(corrected[:3], corrected[3])[0])
    span = [min(readings), max(readings)]
    if span[0] <= 0 <= span[1]:
        raise ValueError("The installed keyed shoulder straddles the zero datum.")
    return {"half_turn": span[1] < 0, "signed_origin_band": digits(span)}


def read_packet(paths: dict[int, Path], px: int) -> dict:
    pixels = {role: image(p) for role, p in paths.items()}
    # The visible signed key confirms that each of the oppositely photographed
    # start-seat views is on the intended side. The visual review separately
    # confirms TOP/EAST panel and letter associations at their callouts.
    for role, should_see in ((1, ("amber", "cream")), (2, ("teal", "cream"))):
        if not all(components(pixels[role], sw, 100) for sw in should_see):
            raise ValueError("Start-seat datum identity is not established.")
    start = {
        n: chart(pixels[role], n, "brass", px)
        for role, names in ((1, ("yn", "xp")), (2, ("xn", "yp")))
        for n in names
    }
    dock = {n: chart(pixels[5], n, "probe", px) for n in ("roof", "east")}
    if any(len(rec["members"]) != 2 for rec in dock.values()):
        raise ValueError("Expected two visible labeled plunger heads per dock face.")
    probes = {}
    for name, letters in (("roof", "AB"), ("east", "DC")):
        for k, rec in zip(
            letters,
            sorted(dock[name]["members"], key=lambda b: b["nominal"][0]),
            strict=True,
        ):
            probes[k] = rec
    keeper = read_keeper(pixels[7], px)
    if keeper["half_turn"]:
        for key in "CD":
            row = probes[key]
            x, y, z = row["coord"]
            probes[key] = row | {"coord": [x, negate(y), negate(z)]}
    bed = joined_graph(pixels[3], px)
    stop = gate(pixels[4], px)
    route, frame = open_route(bed["edges"], stop["blocked_cell"])
    return {
        "start": start,
        "dock": dock,
        "probes": probes,
        "bed": bed,
        "selector": stop,
        "comb_keeper": keeper,
        "trace": route,
        "frame": [list(row) for row in frame],
    }

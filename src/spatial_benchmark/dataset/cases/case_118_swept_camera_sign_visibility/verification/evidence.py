"""Read independent image bounds and certify swept rectangles through both mask faces."""

from itertools import product

from spatial_benchmark.dataset.authoring.service_scene import point
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import signed_interval
from spatial_benchmark.dataset.cases.case_118_swept_camera_sign_visibility.layout import (
    BOX,
    LETTERS,
    S,
    answer,
)

PIXELS = 3
Band = tuple[float, float]


def bounds(
    shot: Record, anchor: str, key: str, limits: tuple[int, int], axis: int
) -> Band:
    start, end = limits
    stem = "axisX" if axis == 0 else "axisZ"
    p, a, b = (point(shot, k)[axis] for k in (key, anchor + "origin", anchor + stem))
    lo, hi = signed_interval(p, a, b, end - start, PIXELS)
    return start + lo, start + hi


def integer(band: Band) -> int:
    lo, hi = band
    value = round((lo + hi) / 2)
    if not value - 0.5 < lo <= hi < value + 0.5:
        raise ValueError(f"Unresolved camera survey tick: {band}.")
    return value


def envelope(values: list[float]) -> Band:
    return min(values), max(values)


def depth_band(view: Record) -> Band:
    p, a, b = (point(view, k) for k in ("maskDatum", "trackDatum", "signDatum"))
    axis = max((0, 1), key=lambda i: abs(a[i] - b[i]))
    return signed_interval(p[axis], a[axis], b[axis], 12, PIXELS)


def lifts(view: Record) -> Band:
    p, a, b = (point(view, k)[1] for k in ("liftLatch", "lift0", "lift4"))
    return signed_interval(p, a, b, 4, PIXELS)


def survey(evidence: Record) -> dict[str, Band]:
    depth, slides, mask, sign, lift = (evidence[str(x)] for x in range(1, 6))
    data = {"depth": depth_band(depth), "sign_depth": (12.0, 12.0), "lift": lifts(lift)}
    for c in LETTERS:
        heights = []
        for suffix in "01":
            k = c + suffix
            data[k] = bounds(slides, "rail", k, (-12, 17), 0)
            heights.append(bounds(slides, "rail", k, (3, 8), 1))
        data[c + "z"] = (max(b[0] for b in heights), min(b[1] for b in heights))
    for p in ("active", "post", "sign"):
        for k in BOX:
            name = p + k
            axis = 0 if k[0] == "X" else 1
            check = sign if p == "sign" else mask
            scope = "sign" if p == "sign" else "mask"
            lim = (((-3, 3), (1, 10)) if p == "sign" else ((-7, 9), (1, 11)))[axis]
            data[name] = bounds(check, scope, name, lim, axis)
    return data


def decode(evidence: Record) -> dict[str, int]:
    return {k: integer(v) for k, v in survey(evidence).items()}


def extremum(depth: Band, target_depth: Band, a: Band, t: Band) -> Band:
    return envelope(
        [
            src + y / d * (dest - src)
            for y, d, src, dest in product(depth, target_depth, a, t)
        ]
    )


def footprints(
    source: dict[str, Band], letter: str, depth: Band
) -> tuple[Band, Band, Band, Band]:
    sign_depth = source["sign_depth"]
    target = (sign_depth[0] - 0.12 / S / 2, sign_depth[1])
    z = envelope([a + b for a, b in product(source[letter + "z"], source["lift"])])
    return (
        extremum(depth, target, source[letter + "0"], source["signX0"]),
        extremum(depth, target, source[letter + "1"], source["signX1"]),
        extremum(depth, target, z, source["signZ0"]),
        extremum(depth, target, z, source["signZ1"]),
    )


def separation(
    shadow: tuple[Band, Band, Band, Band], mask: tuple[Band, Band, Band, Band]
) -> float:
    xl, xh, zl, zh = shadow
    al, ah, bl, bh = mask
    return max(al[0] - xh[1], xl[0] - ah[1], bl[0] - zh[1], zl[0] - bh[1])


def intersection(
    shadow: tuple[Band, Band, Band, Band], mask: tuple[Band, Band, Band, Band]
) -> float:
    xl, xh, zl, zh = shadow
    al, ah, bl, bh = mask
    return min(xh[0] - al[1], ah[0] - xl[1], zh[0] - bl[1], bh[0] - zl[1])


def audit(evidence: Record) -> Record:
    src = survey(evidence)
    expected = answer({k: integer(v) for k, v in src.items()})
    order = src["depth"]
    margin = 0.12 / S / 2
    faces = (order[0] - margin, order[1] + margin)
    rows = {}
    for c in LETTERS:
        full = footprints(src, c, faces)
        inside = footprints(src, c, order)
        relat = {}
        for k in ("active", "post"):
            box = tuple(src[k + q] for q in BOX)
            relat[k] = {
                "minimum_thick_separation": separation(full, box),
                "minimum_plane_overlap": intersection(inside, box),
            }
        if c in expected:
            if min(r["minimum_thick_separation"] for r in relat.values()) <= 0:
                raise ValueError(f"Possible appearance of occlusion for {c}: {relat}.")
        elif max(r["minimum_plane_overlap"] for r in relat.values()) <= 0:
            raise ValueError(f"No robust hidden sign point for {c}: {relat}.")
        rows[c] = relat
    return {
        "survey_bands": {k: list(b) for k, b in src.items()},
        "option_margins": rows,
    }

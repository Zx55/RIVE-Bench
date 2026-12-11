"""Recover the two installations and bound the entire curved sight fan."""

from itertools import product
from math import atan2, hypot, pi, radians, tau
from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import observations, point
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    check_geometry,
    signed_interval,
)
from spatial_benchmark.verification.lean.bounded_options import option_certificates
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe

from ..plan import (
    BOUNDS_X,
    BOUNDS_Y,
    FIELDS,
    OPTIONS,
    QUERY,
    WING_FRAME,
    Eye,
    Interval,
    angle_box,
    envelope,
    fan_at_face,
    project,
    spatial_box,
    units,
)

PREFIX = "keyed_kiosk"
PIXELS = 1.5


def image_axis(
    image: Record,
    key: str,
    known: tuple[str, str],
    span: Interval,
    axis: int,
) -> Interval:
    p, a, b = (point(image, f)[axis] for f in (key, *known))
    distance = round(1000 * (span[1] - span[0]))
    lo, hi = signed_interval(p, a, b, distance, PIXELS)
    return span[0] + lo / 1000, span[0] + hi / 1000


def registered_xy(
    image: Record,
    prefix: str,
    key: str,
    frame: tuple[Interval, Interval],
    xy: tuple[int, int],
) -> Eye:
    return (
        image_axis(image, key, (prefix + "O", prefix + "X"), frame[0], xy[0]),
        image_axis(image, key, (prefix + "O", prefix + "Y"), frame[1], xy[1]),
    )


def angle(image: Record, name: str) -> Interval:
    p, a, b = (point(image, k) for k in ("localCenter", "localKey", name))

    def reading(raw: tuple[float, ...]) -> float:
        x, y, a, b, c, d = raw
        delta = atan2(y - d, c - x) - atan2(y - b, a - x)
        return (delta + pi) % tau - pi

    bounds = [(x - PIXELS, x + PIXELS) for x in (*p, *a, *b)]
    lo, hi = envelope([reading(row) for row in product(*bounds)])
    if hi - lo > radians(2):
        raise ValueError("The uninstalled arc's edge is not bound to its key.")
    # The source tests the full paint mark, allowing angular overhang at the ends.
    tolerance = radians(1.2)
    return lo - tolerance, hi + tolerance


def sleeve_radius(image: Record) -> Interval:
    center, rim, first, last = [
        point(image, name)
        for name in ("localCenter", "localRim", "localSize0", "localSize1")
    ]
    screen_radius = hypot(center[0] - rim[0], center[1] - rim[1])
    baseline = abs(last[0] - first[0])
    radius_error = 2 * PIXELS * (2**0.5)
    # Include the entire thin badge/bevel on the sleeve and the outer paint edge.
    lo = 5 * (screen_radius - radius_error) / (baseline + 2 * PIXELS) - 0.018
    hi = 5 * (screen_radius + radius_error) / (baseline - 2 * PIXELS) + 0.059
    return lo, hi


def fitted_heading(image: Record) -> float:
    x, y, k = (point(image, name)[0] for name in ("xSeat", "ySeat", "activeKey"))
    nearest, other = sorted((abs(k - x), abs(k - y)))
    if nearest + 4 * PIXELS >= other or abs(x - y) < 48:
        raise ValueError("The engaged collar does not resolve one physical seat.")
    return 0 if abs(k - x) < abs(k - y) else pi / 2


def difference(a: Interval, b: Interval) -> Interval:
    return a[0] - b[1], a[1] - b[0]


def whole_fan_bounds(
    view: Record,
    ends: tuple[Interval, Interval],
    radius: Interval,
    axis: Eye,
    x_faces: tuple[Interval, Interval],
) -> dict[str, Interval]:
    outer = (ends[0][0], ends[1][1])
    inner = (ends[0][1], ends[1][0])
    max_x = (
        min(spatial_box((r, r), inner)[0][1] for r in radius),
        spatial_box(radius, outer)[0][1],
    )
    values = {}
    for key in OPTIONS:
        detected = registered_xy(view, "survey", key, (BOUNDS_X, BOUNDS_Y), (0, 1))
        eye = tuple(difference(u, v) for u, v in zip(detected, axis, strict=True))
        front = angle_box(eye, radius, ends)
        reach = (max(eye[0][0], max_x[0]), max(eye[0][1], max_x[1]))
        short = difference(x_faces[0], reach)
        if short[0] > 0:
            lo = hi = (0.0, 0.0)
        elif short[1] < 0 and front[0] > 0:
            first, last = [
                [fan_at_face(eye, spatial_box(radius, probe), face) for face in x_faces]
                for probe in ends
            ]
            lo = (min(s[0] for s in first), min(s[1] for s in first))
            hi = (max(s[0] for s in last), max(s[1] for s in last))
        elif short[1] < 0:
            # A back-facing part already invalidates the whole stripe. Retain a
            # valid enclosure for any mathematical line in the fishtail fan.
            lo = hi = project(eye, radius, outer, x_faces)
        else:
            raise ValueError(
                "Cannot certify which side of the screen the sight fan occupies."
            )
        values.update(
            {
                key + f: t
                for f, t in zip(
                    ("front", "short", "fanLo", "fanHi"),
                    (front, short, lo, hi),
                    strict=True,
                )
            }
        )
        if key == "A":
            middle = tuple((a + b) / 2 for a, b in zip(*ends, strict=True))
            end_low, end_high, mid = [
                project(eye, radius, p, x_faces) for p in (*ends, middle)
            ]
            values.update(
                endLoMaxA=end_low,
                endHiMinA=end_high,
                midLoA=mid,
                midHiA=mid,
            )
    return values


def read(root: Path, geometry: Record, world: Record) -> Record:
    result = {}
    for variant, images in observations(root, geometry, world, 4).items():
        local, collar, survey, wing = (images[str(i)] for i in (1, 2, 4, 5))
        heading = fitted_heading(collar)
        ends = tuple(
            tuple(phase + heading for phase in angle(local, key))
            for key in ("arcLower", "arcUpper")
        )
        radius = sleeve_radius(local)
        axis = registered_xy(
            survey, "survey", "surveyCenter", (BOUNDS_X, BOUNDS_Y), (0, 1)
        )
        faces = tuple(
            tuple(
                difference(v, a)
                for v, a in zip(
                    registered_xy(wing, "wing", key, WING_FRAME, (1, 0)),
                    axis,
                    strict=True,
                )
            )
            for key in ("wingLower", "wingUpper")
        )
        top, level, bottom = (
            point(wing, k)[1] for k in ("wingTopBand", "wingSightLevel", "wingBaseBand")
        )
        vertical_margin = min(level - top, bottom - level) - 2 * PIXELS
        if not 0 < vertical_margin:
            raise ValueError("The pictured wing does not intercept the painted height.")
        fx = (faces[0][0], faces[1][0])
        wy = {"wingLo": faces[0][1], "wingHi": faces[1][1]}
        full = wy | whole_fan_bounds(survey, ends, radius, axis, fx)
        result[variant] = {
            "bounds": {
                field: list(units(interval)) for field, interval in full.items()
            },
            "images": images,
            "fitted_seat": "quarter_turn" if heading else "front",
            "tolerance_px": PIXELS,
            "vertical_margin_px": vertical_margin,
            "body_radius_m": list(radius),
            "registered_wing_faces_m": [list(v) for v in fx],
            "registered_wing_transverse_m": [list(v) for v in wy.values()],
            "registered_arc_radians": [list(v) for v in ends],
        }
    return result


def proofs(geometry: Record, answers: dict[str, str], source: Record) -> list[str]:
    output = ["open KeyedKiosk"]
    for variant, key in answers.items():
        output.extend(
            option_certificates(
                f"{PREFIX}_{variant}",
                FIELDS,
                geometry["worlds"][variant]["witness"],
                {f: tuple(v) for f, v in source[variant]["bounds"].items()},
                key,
            )
        )
    admits = f"{PREFIX}_base_admits"
    for predicate, label in (
        ("endsClearAtA", "a_endpoints_clear"),
        ("middleBlockedAtA", "a_middle_blocked"),
    ):
        output.append(
            theorem(
                f"{PREFIX}_base_{label}",
                f"∀ state, {admits} state → {predicate} state",
                f"by\n  intro state bounds\n  simp [{admits}, {predicate}] at *\n  omega",
            )
        )
    return output


RECIPE = Recipe(
    query=QUERY,
    prefix=PREFIX,
    source=read,
    proofs=proofs,
    check_geometry=check_geometry,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
    multiple_select=True,
)
